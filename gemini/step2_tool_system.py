#!/usr/bin/env python3
"""
Step 2: Tools - Transform LLM into an agent with file operations.

Usage:
    from step2_tool_system import ToolAwareClient
    client = ToolAwareClient()
    client.chat("What's in the README.md file?")
    client.chat("Create a hello.py file")
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from google.genai import Client
from google.genai import types
from rich.console import Console
from rich.syntax import Syntax


class ToolAwareClient:
    """Gemini client with tool calling capabilities.

    This extends step1 by adding tools - functions the LLM can call.
    Tools transform an LLM from a chatbot into an agent that can
    interact with the world.

    Gemini difference: Can do automatic function calling (easier)
    or manual control (more educational). We use manual for teaching.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.client = Client(api_key=api_key or os.getenv("GOOGLE_AI_API_KEY"))

        self.console = Console()
        self.model = "gemini-2.0-flash-001"

        self.system_prompt = (
            "You are a helpful coding assistant with access to file system tools."
        )

        # Store conversation as structured Content objects for tool support
        self.contents: List[types.Content] = []

        # NEW: Tool definitions in Gemini's format
        # We use manual function declarations for educational transparency
        self.tools = self._define_tools()

        # Map tool names to actual Python functions
        self.tool_functions = {
            "read_file": self._read_file,
            "write_file": self._write_file,
            "list_files": self._list_files,
        }

    def _define_tools(self) -> List[types.Tool]:
        """Define tools in Gemini's format.

        Gemini can use Python functions directly (automatic) or
        FunctionDeclarations (manual). We use manual for education.
        """

        # Define each function as a FunctionDeclaration
        read_file_func = types.FunctionDeclaration(
            name="read_file",
            description="Read the contents of a file",
            parameters=types.Schema(
                type="OBJECT",
                properties={
                    "path": types.Schema(
                        type="STRING",
                        description="Path to the file to read",
                    )
                },
                required=["path"],
            ),
        )

        write_file_func = types.FunctionDeclaration(
            name="write_file",
            description="Write content to a file (creates if doesn't exist)",
            parameters=types.Schema(
                type="OBJECT",
                properties={
                    "path": types.Schema(
                        type="STRING",
                        description="Path to the file to write",
                    ),
                    "content": types.Schema(
                        type="STRING",
                        description="Content to write to the file",
                    ),
                },
                required=["path", "content"],
            ),
        )

        list_files_func = types.FunctionDeclaration(
            name="list_files",
            description="List files in a directory, with optional recursive search",
            parameters=types.Schema(
                type="OBJECT",
                properties={
                    "path": types.Schema(
                        type="STRING",
                        description="Directory path (defaults to current directory)",
                    ),
                    "pattern": types.Schema(
                        type="STRING",
                        description="Optional glob pattern to filter files (e.g., '*.py')",
                    ),
                    "recursive": types.Schema(
                        type="BOOLEAN",
                        description="Search recursively through subdirectories (default: False)",
                    ),
                },
                required=[],
            ),
        )

        # Wrap in Tool objects
        return [
            types.Tool(function_declarations=[read_file_func]),
            types.Tool(function_declarations=[write_file_func]),
            types.Tool(function_declarations=[list_files_func]),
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
        # Convert Pydantic model to dict and display as JSON
        response_dict = response_data.model_dump()
        response_json = json.dumps(response_dict, indent=2, default=str)
        syntax = Syntax(response_json, "json", theme="monokai", line_numbers=False)
        self.console.print(syntax)
        self.console.print("─" * 80)

        input("\n[Review API call above, then press Enter...]")

    def _build_contents(self) -> List[types.Content]:
        """Build structured contents list for Gemini API.

        Includes system prompt as first user message if no messages yet.
        """
        contents = []

        # Add system prompt as first message if needed
        if not self.contents and self.system_prompt:
            contents.append(
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=f"System: {self.system_prompt}")],
                )
            )

        # Add all previous conversation
        contents.extend(self.contents)

        return contents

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

        Gemini difference: We manually disable automatic function calling
        to make the tool execution loop visible for education.
        """
        # Add user message as structured content
        self.contents.append(
            types.Content(role="user", parts=[types.Part.from_text(text=message)])
        )

        # Build contents list including system prompt if needed
        contents = self._build_contents()

        response = None

        # CRITICAL LOOP: Keep going while LLM wants to use tools
        # This is what makes it an agent - it can take multiple actions
        while True:
            request_data = {
                "model": self.model,
                "contents": [c.model_dump() for c in contents],  # For display
                "config": {
                    "max_output_tokens": 1024,
                    "tools": "included",  # Tools are passed in config
                    "automatic_function_calling": {"disable": True},  # Manual control
                },
            }

            with self.console.status("[cyan]Thinking...", spinner="dots"):
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        max_output_tokens=1024,
                        tools=self.tools,
                        automatic_function_calling=types.AutomaticFunctionCallingConfig(
                            disable=True  # Disable automatic for educational transparency
                        ),
                    ),
                )

            # Check if LLM wants to use tools
            if response.function_calls:
                # LLM decided to use a tool - extract which one
                function_call = response.function_calls[0]

                self._show_raw_api_call(
                    "client.models.generate_content", request_data, response
                )

                # Execute the tool in our Python environment
                tool_result = self._execute_tool(function_call.name, function_call.args)
                
                # Pause for user to review, just like Claude implementation
                input("\n[Press Enter to continue with tool response...]")

                # CRITICAL: Add the model's function call to history
                # This is the model's intent to use a tool
                self.contents.append(response.candidates[0].content)

                # Add tool result as a tool response
                self.contents.append(
                    types.Content(
                        role="tool",
                        parts=[
                            types.Part.from_function_response(
                                name=function_call.name,
                                response={"result": tool_result},
                            )
                        ],
                    )
                )

                # Update contents for next iteration
                contents = self.contents

                # Loop continues - LLM might use another tool or respond to user
                continue
            else:
                # No more tools needed - LLM has final response
                response_text = response.text

                self._show_raw_api_call(
                    "client.models.generate_content", request_data, response
                )

                # Add assistant's final response to history
                self.contents.append(response.candidates[0].content)
                self.console.print(f"\n[green]{response_text}[/green]")
                break

    def show_context(self):
        """Estimate and show current context usage.

        Important for understanding when you're approaching limits.
        Real agents need sophisticated strategies when context fills up.
        """
        messages_count = len(self.contents)

        # Rough estimation: ~4 characters per token (varies by content)
        # Convert contents to string for estimation
        content_str = ""
        for content in self.contents:
            for part in content.parts:
                if hasattr(part, "text") and part.text:
                    content_str += part.text + "\n"

        tokens = len(content_str) // 4

        # Tool definitions also consume tokens (estimate)
        # Each tool is roughly 100-200 tokens
        tokens += len(self.tools) * 150

        print("\n--- CONTEXT STATUS ---")
        print(f"Messages: {messages_count}")
        print(f"Estimated tokens: ~{tokens:,}")
        print(f"Model: {self.model}")
        print("----------------------")

        if tokens > 30000:
            print(
                "\n[bold yellow]Warning:[/bold yellow] Context is getting large. Consider resetting."
            )

    def reset(self):
        """Reset conversation history."""
        self.contents = []
        print("Conversation reset.")
