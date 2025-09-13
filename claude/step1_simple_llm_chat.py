#!/usr/bin/env python3
"""
Step 1: Simple LLM Chat - Basic conversation with token awareness.

Usage:
    from step1_simple_llm_chat import TokenAwareClient
    client = TokenAwareClient()
    client.chat("What is Python?")
    client.count_tokens()  # See token usage
"""

import json
import os
from typing import Any, Dict, List, Optional

import anthropic
from rich import print
from rich.console import Console
from rich.syntax import Syntax


class TokenAwareClient:
    """Claude client with visible token economics.

    This class demonstrates the fundamental building block of any AI agent:
    sending/receiving messages to/from an LLM and accumulating conversation
    history.
    """

    def __init__(
        self, api_key: Optional[str] = None, system_prompt: Optional[str] = None
    ):
        # Standard Claude client initialization
        self.client = anthropic.Anthropic(
            api_key=api_key or os.getenv("ANTHROPIC_API_KEY")
        )

        self.console = Console()

        # System prompt defines the LLM's behavior - kept minimal for demo
        self.system_prompt = system_prompt or "You are a helpful coding assistant."

        # Using latest Sonnet model for best performance
        self.model = "claude-sonnet-4-20250514"

        # THE KEY: Conversation history accumulates here
        # This is ends up in the LLMs context window.
        self.messages: List[Dict[str, str]] = []

    def _show_raw_api_call(
        self,
        method_name: str,
        request_data: Dict[str, Any],
        response_data: Dict[str, Any],
    ) -> None:
        """Show raw API request/response.

        Educational feature: Makes API calls transparent so you can see
        exactly what's being sent to Claude and what comes back.
        """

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

    def count_tokens(self, include_history: bool = True) -> int:
        """Count tokens for current context.

        Critical for understanding context limits - shows how much
        of your context window is being consumed.
        """
        messages = self.messages if include_history else []

        request_data = {
            "model": self.model,
            "system": self.system_prompt,
            "messages": messages
            if messages
            else [{"role": "user", "content": "hello"}],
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

    def chat(self, message: str) -> None:
        """Send a message with full conversation history.

        Key pattern: Every message includes ALL previous messages.
        This is how the LLM maintains context across turns.
        """
        # Add user message to history
        self.messages.append({"role": "user", "content": message})

        # API request includes entire conversation history
        request_data = {
            "model": self.model,
            "max_tokens": 1024,  # Output limit, not context limit
            "system": self.system_prompt,
            "messages": self.messages,  # ALL messages sent every time
        }

        with self.console.status("[cyan]Thinking...", spinner="dots"):
            response = self.client.messages.create(**request_data)

        response_text = response.content[0].text

        # Convert the entire response to a dictionary
        # The Anthropic response object has a model_dump() method that serializes everything
        response_data = response.model_dump()

        self._show_raw_api_call("client.messages.create", request_data, response_data)

        # CRITICAL: Add assistant's response to history
        # This accumulation is what causes context to grow
        self.messages.append({"role": "assistant", "content": response_text})

        # Print response using Rich Syntax for better formatting
        response_syntax = Syntax(
            response_text, "markdown", theme="monokai", line_numbers=False
        )
        self.console.print("\n[bold yellow]← ASSISTANT RESPONSE[/bold yellow]")
        self.console.print(response_syntax)

        return None

    def chat_without_history(self, message: str) -> Dict[str, Any]:
        """Send a message without conversation history.

        Contrast with chat(): This doesn't accumulate context,
        showing the difference between stateful and stateless calls.
        """
        # Only send this one message, no history
        single_message = [{"role": "user", "content": message}]

        request_data = {
            "model": self.model,
            "max_tokens": 1024,
            "system": self.system_prompt,
            "messages": single_message,
        }

        with self.console.status("[cyan]Thinking...", spinner="dots"):
            response = self.client.messages.create(**request_data)

        response_text = response.content[0].text

        # Convert the entire response to a dictionary
        # The Anthropic response object has a model_dump() method that serializes everything
        response_data = response.model_dump()

        self._show_raw_api_call("client.messages.create", request_data, response_data)

        return {
            "text": response_text,
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        }

    def reset(self):
        """Reset conversation history.

        Essential for managing context - when you hit limits,
        you need strategies like this (or more sophisticated pruning).
        """
        self.messages = []
        print("Conversation reset.")
