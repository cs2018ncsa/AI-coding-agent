#!/usr/bin/env python3
"""
Step 2: Tools - Transform LLM into an agent with file operations.

Usage:
    from step2.step2_tool_system import ToolAwareClient
    client = ToolAwareClient()
    client.chat("What's in the README.md file?")
    client.chat("Create a hello.py file")
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import anthropic
from rich.console import Console
from rich.syntax import Syntax


class ToolAwareClient:
    """Claude client with tool calling capabilities.

    This extends step1 by adding tools - functions the LLM can call.
    Tools transform an LLM from a chatbot into an agent that can
    interact with the world.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.client = anthropic.Anthropic(
            api_key=api_key or os.getenv("ANTHROPIC_API_KEY")
        )

        self.console = Console()
        self.model = "claude-sonnet-4-20250514"

        self.system_prompt = (
            "You are a helpful coding assistant with access to file system tools."
        )

        # Same conversation history pattern as step1
        self.messages: List[Dict[str, Any]] = []

        # NEW: Tool definitions in Claude's JSON schema format
        self.tools = self._define_tools()

        # Map tool names to actual Python functions
        self.tool_functions = {
            "read_file": self._read_file,
            "write_file": self._write_file,
            "list_files": self._list_files,
        }

    def _define_tools(self) -> List[Dict[str, Any]]:
        """Define tools in Anthropic's format.

        Claude requires JSON schemas to describe each tool. This is different
        from other APIs that use Python functions directly (Gemini).

        ===================================================================================
        ** Just dumb python funcs here but can be anything! Other agents, API request, etc.
        ===================================================================================
        """
        return [
            {
                "name": "read_file",
                "description": "Read the contents of a file",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Path to the file to read",
                        }
                    },
                    "required": ["path"],
                },
            },
            {
                "name": "write_file",
                "description": "Write content to a file (creates if doesn't exist)",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Path to the file to write",
                        },
                        "content": {
                            "type": "string",
                            "description": "Content to write to the file",
                        },
                    },
                    "required": ["path", "content"],
                },
            },
            {
                "name": "list_files",
                "description": "List files in a directory, with optional recursive search",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Directory path (defaults to current directory)",
                        },
                        "pattern": {
                            "type": "string",
                            "description": "Optional glob pattern to filter files (e.g., '*.py')",
                        },
                        "recursive": {
                            "type": "boolean",
                            "description": "Search recursively through subdirectories (default: false)",
                        },
                    },
                    "required": [],
                },
            },
        ]

    def _read_file(self, path: str) -> str:
        """Read file contents.

        Real implementation of the tool. Notice error handling -
        tools should fail gracefully with clear messages.
        """
        try:
            file_path = Path(path)
            if not file_path.exists():
                return f"Error: File {path} does not exist"

            content = file_path.read_text()

            return content
        except Exception as e:
            return f"Error reading file: {str(e)}"

    def _write_file(self, path: str, content: str) -> str:
        """Write file contents."""
        try:
            file_path = Path(path)

            file_path.parent.mkdir(parents=True, exist_ok=True)

            file_path.write_text(content)
            return f"Successfully wrote {len(content)} characters to {path}"
        except Exception as e:
            return f"Error writing file: {str(e)}"

    def _list_files(
        self, path: str = ".", pattern: str = "*", recursive: bool = False
    ) -> str:
        """List files in directory, optionally recursively."""
        try:
            dir_path = Path(path)
            if not dir_path.exists():
                return f"Error: Directory {path} does not exist"

            if not dir_path.is_dir():
                return f"Error: {path} is not a directory"

            # Use rglob for recursive search, glob for non-recursive
            if recursive:
                files = list(dir_path.rglob(pattern))
            else:
                files = list(dir_path.glob(pattern))

            files = sorted(files)[:50]  # Increase limit for recursive searches

            if not files:
                search_type = "recursively" if recursive else ""
                return f"No files matching pattern '{pattern}' {search_type} in {path}"

            search_desc = "recursively " if recursive else ""
            result = f"Files {search_desc}in {path}:\n"

            for f in files:
                # For recursive searches, show relative path from search root
                if recursive:
                    rel_path = f.relative_to(dir_path)
                    if f.is_file():
                        result += f"  {rel_path}\n"
                    elif f.is_dir():
                        result += f"  {rel_path}/\n"
                else:
                    # Non-recursive, just show name
                    if f.is_file():
                        result += f"  {f.name}\n"
                    elif f.is_dir():
                        result += f"  {f.name}/\n"

            if len(files) == 50:
                result += "  [... more files not shown]"

            return result
        except Exception as e:
            return f"Error listing files: {str(e)}"

    def _show_raw_api_call(
        self,
        method_name: str,
        request_data: Dict[str, Any],
        response_data: Any,
    ) -> None:
        """Show raw API request/response."""

        self.console.print("\n" + "─" * 80)
        self.console.print("[bold cyan]→ API CALL[/bold cyan]")

        request_args = json.dumps(request_data, indent=2)
        python_call = f"{method_name}({request_args})"
        syntax = Syntax(python_call, "python", theme="monokai", line_numbers=True)
        self.console.print(syntax)

        self.console.print("\n[bold green]← API RESPONSE[/bold green]")
        response_json = json.dumps(response_data, indent=2)
        syntax = Syntax(response_json, "json", theme="monokai", line_numbers=False)
        self.console.print(syntax)
        self.console.print("─" * 80)

        input("\n[Review API call above, then press Enter...]")

    def _execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> str:
        """Execute a tool when the LLM requests it.

        This is where the magic happens - the LLM decides to use a tool,
        and we execute real Python code based on its decision.
        """
        if tool_name in self.tool_functions:
            self.console.print(f"\n[yellow]Executing tool: {tool_name}[/yellow]")
            self.console.print(f"   Input: {tool_input}")

            # Call the actual Python function
            result = self.tool_functions[tool_name](**tool_input)

            # Truncate for display (full result goes back to LLM)
            display_result = result[:200] + "..." if len(result) > 200 else result
            self.console.print(f"   Output: {display_result}")

            return result
        else:
            return f"Error: Unknown tool {tool_name}"

    def chat(self, message: str) -> None:
        """Send a message that may trigger tool use.

        KEY PATTERN: The tool execution loop. The LLM might need multiple
        tools to answer one question (e.g., list files, then read one).
        """
        self.messages.append({"role": "user", "content": message})

        response = None

        # CRITICAL LOOP: Keep going while LLM wants to use tools
        # This is what makes it an agent - it can take multiple actions
        while response is None or response.stop_reason == "tool_use":
            request_data = {
                "model": self.model,
                "max_tokens": 1024,
                "system": self.system_prompt,
                "messages": self.messages,
                "tools": self.tools,  # NEW: Include tool definitions
            }

            with self.console.status("[cyan]Thinking...", spinner="dots"):
                response = self.client.messages.create(**request_data)

            if response.stop_reason == "tool_use":
                # LLM decided to use a tool - extract which one
                tool_use = None
                for content in response.content:
                    if content.type == "tool_use":
                        tool_use = content
                        break

                if not tool_use:
                    raise ValueError("Expected tool_use block but none found")

                # Convert response to dictionary for display
                response_data = response.model_dump()
                self._show_raw_api_call(
                    "client.messages.create", request_data, response_data
                )

                # Execute the tool in our Python environment
                tool_result = self._execute_tool(tool_use.name, tool_use.input)

                # CRITICAL: Add tool use to conversation history
                # This maintains the full context of what happened
                self.messages.append(
                    {
                        "role": "assistant",
                        "content": [
                            {
                                "type": "tool_use",
                                "id": tool_use.id,
                                "name": tool_use.name,
                                "input": tool_use.input,
                            }
                        ],
                    }
                )

                # Add tool result - LLM will see this and decide next action
                self.messages.append(
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": tool_use.id,
                                "content": tool_result,
                            }
                        ],
                    }
                )
                # Loop continues - LLM might use another tool

            else:
                response_text = response.content[0].text

                # Convert response to dictionary for display
                response_data = response.model_dump()
                self._show_raw_api_call(
                    "client.messages.create", request_data, response_data
                )

                self.messages.append({"role": "assistant", "content": response_text})

                self.console.print(f"\n[green]{response_text}[/green]")

    def show_context(self):
        """Estimate and show current context usage.

        Important for understanding when you're approaching limits.
        Real agents need sophisticated strategies when context fills up.
        """
        messages_count = len(self.messages)

        # Rough estimation: ~4 characters per token (varies by content)
        tokens = len(self.system_prompt) // 4
        for msg in self.messages:
            if isinstance(msg.get("content"), str):
                tokens += len(msg["content"]) // 4
            else:
                tokens += len(str(msg.get("content", ""))) // 4
        # Tool definitions also consume tokens
        tokens += len(str(self.tools)) // 4

        print("\n--- CONTEXT STATUS ---")
        print(f"Messages: {messages_count}")
        print(f"Estimated tokens: ~{tokens:,}")
        print(f"Model: {self.model}")
        print("----------------------")

        if tokens > 30000:
            print(
                "\n[bold yellow]Warning:[/bold yellow] Context is getting large. Consider resetting."
            )

    def count_tokens(self, messages: Optional[List[Dict[str, Any]]] = None) -> int:
        """Count tokens for current or provided messages.

        Uses Claude's dedicated token counting API endpoint.
        This is more accurate than estimation and shows real costs.
        """
        if messages is None:
            messages = self.messages

        request_data = {
            "model": self.model,
            "system": self.system_prompt,
            "messages": messages
            if messages
            else [{"role": "user", "content": "hello"}],
            "tools": self.tools,  # Include tools in token count
        }

        with self.console.status("[cyan]Counting tokens...", spinner="dots"):
            result = self.client.messages.count_tokens(**request_data)

        response_data = {
            "input_tokens": result.input_tokens,
            "type": type(result).__name__,
            "raw_response": str(result),
        }

        self._show_raw_api_call(
            "client.messages.count_tokens", request_data, response_data
        )

        return result.input_tokens

    def reset(self):
        """Reset conversation history."""
        self.messages = []
        print("Conversation reset.")
