#!/usr/bin/env python3
"""
Step 3: Conversation Loop - Complete interactive agent.

Combines LLM + tools + conversation loop for multi-step problem solving.
Run: uv run python gemini/step3_conversation_loop.py

This is it - a complete AI coding agent in ~100 lines.
The formula: LLM + Tools + Loop = Agent
"""

# We build on step2 - reuse the tool-aware client
from step2_tool_system import ToolAwareClient


def run_conversation():
    """Interactive conversation loop with tool-aware LLM.

    This is the LOOP in 'LLM + Tools + Loop = Agent'.
    It maintains state across interactions, making the agent useful
    for multi-step tasks.
    """
    print("AI CODING ASSISTANT (Gemini)")
    print("Commands: exit, reset, context")
    print("Tools: read_file, write_file, list_files")
    print()

    # Initialize our tool-aware LLM from step2
    client = ToolAwareClient()

    # THE CONVERSATION LOOP - This is what makes it interactive
    while True:
        # Get user input
        try:
            user_input = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\nGoodbye!")
            break

        # Handle special commands
        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break

        if user_input.lower() == "reset":
            # Critical for context management - start fresh
            client.reset()
            continue

        if user_input.lower() == "context":
            # Show how much context we're using
            client.show_context()
            continue

        if not user_input:
            continue

        print()
        # Send to LLM - might trigger tool use
        client.chat(user_input)

        # Always show context after each interaction
        # Watch it grow! This is the key challenge in production
        client.show_context()


if __name__ == "__main__":
    run_conversation()
