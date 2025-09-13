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

from google.genai import Client
from google.genai import types
from rich import print
from rich.console import Console
from rich.syntax import Syntax


class TokenAwareClient:
    """Gemini client with visible token economics.

    This class demonstrates the fundamental building block of any AI agent:
    sending messages to an LLM and accumulating conversation history.

    Gemini differences from Claude:
    - Uses string content instead of structured messages
    - Token counting built into responses
    - Automatic context caching available
    """

    def __init__(
        self, api_key: Optional[str] = None, system_prompt: Optional[str] = None
    ):
        # Standard Gemini client initialization
        self.client = Client(api_key=api_key or os.getenv("GOOGLE_AI_API_KEY"))

        self.console = Console()

        # System prompt defines the LLM's behavior - kept minimal for demo
        self.system_prompt = system_prompt or "You are a helpful coding assistant."

        # Using Gemini 2.0 Flash for best performance
        self.model = "gemini-2.0-flash-001"

        # THE KEY: Conversation history accumulates here
        # This is what gives the agent "memory" across interactions
        self.messages: List[Dict[str, str]] = []

    def _show_raw_api_call(
        self,
        method_name: str,
        request_data: Dict[str, Any],
        response_data: Dict[str, Any],
    ) -> None:
        """Show raw API request/response.

        Educational feature: Makes API calls transparent so you can see
        exactly what's being sent to Gemini and what comes back.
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

    def _format_for_gemini(self) -> str:
        """Convert our message history to Gemini's string format.

        Gemini uses simple strings instead of Claude's structured messages.
        We format with role markers for clarity.
        """
        formatted = []

        # Add system prompt first
        if self.system_prompt:
            formatted.append(f"System: {self.system_prompt}")

        # Add conversation history with role markers
        for msg in self.messages:
            role = "Human" if msg["role"] == "user" else "Assistant"
            formatted.append(f"{role}: {msg['content']}")

        return "\n\n".join(formatted)

    def count_tokens(self, include_history: bool = True) -> int:
        """Count tokens for current context.

        Critical for understanding context limits - shows how much
        of your context window is being consumed.

        Gemini advantage: No separate API call needed, but we make one
        for educational transparency.
        """
        if include_history and self.messages:
            content = self._format_for_gemini()
        else:
            content = self.system_prompt or "hello"

        request_data = {
            "model": self.model,
            "contents": content,
        }

        with self.console.status("[cyan]Counting tokens...", spinner="dots"):
            result = self.client.models.count_tokens(model=self.model, contents=content)

        response_data = {
            "total_tokens": result.total_tokens,
            "cached_content_token_count": result.cached_content_token_count,
            "type": type(result).__name__,
        }

        self._show_raw_api_call(
            "client.models.count_tokens", request_data, response_data
        )

        return result.total_tokens

    def chat(self, message: str) -> None:
        """Send a message with full conversation history.

        Key pattern: Every message includes ALL previous messages.
        This is how the LLM maintains context across turns.
        """
        # Add user message to history
        self.messages.append({"role": "user", "content": message})

        # Format entire conversation for Gemini
        content = self._format_for_gemini()

        # API request includes entire conversation history
        request_data = {
            "model": self.model,
            "contents": content,
            "config": {
                "max_output_tokens": 1024,
                "temperature": 0.7,
            },
        }

        with self.console.status("[cyan]Thinking...", spinner="dots"):
            response = self.client.models.generate_content(
                model=self.model,
                contents=content,
                config=types.GenerateContentConfig(
                    max_output_tokens=1024,
                    temperature=0.7,
                ),
            )

        response_text = response.text

        # Convert the entire response to a dictionary
        # The Gemini response object has a model_dump() method like Claude's
        response_data = response.model_dump()

        self._show_raw_api_call(
            "client.models.generate_content", request_data, response_data
        )

        # CRITICAL: Add assistant's response to history
        # This accumulation is what causes context to grow
        self.messages.append({"role": "assistant", "content": response_text})

        print(response_text)

        return None

    def chat_without_history(self, message: str) -> Dict[str, Any]:
        """Send a message without conversation history.

        Contrast with chat(): This doesn't accumulate context,
        showing the difference between stateful and stateless calls.
        """
        # Only send this one message with system prompt
        content = f"{self.system_prompt}\n\nHuman: {message}"

        request_data = {
            "model": self.model,
            "contents": content,
            "config": {
                "max_output_tokens": 1024,
                "temperature": 0.7,
            },
        }

        with self.console.status("[cyan]Thinking...", spinner="dots"):
            response = self.client.models.generate_content(
                model=self.model,
                contents=content,
                config=types.GenerateContentConfig(
                    max_output_tokens=1024,
                    temperature=0.7,
                ),
            )

        response_text = response.text

        # Convert the entire response to a dictionary
        # The Gemini response object has a model_dump() method like Claude's
        response_data = response.model_dump()

        self._show_raw_api_call(
            "client.models.generate_content", request_data, response_data
        )

        # Extract usage metadata from response
        usage = response.usage_metadata if hasattr(response, "usage_metadata") else None

        return {
            "text": response_text,
            "input_tokens": usage.prompt_token_count if usage else 0,
            "output_tokens": usage.candidates_token_count if usage else 0,
        }

    def reset(self):
        """Reset conversation history.

        Essential for managing context - when you hit limits,
        you need strategies like this (or more sophisticated pruning).
        """
        self.messages = []
        print("Conversation reset.")
