# Claude AI Coding Agent Tutorial

A complete AI coding agent in ~300 lines of Python, built in three progressive steps.

## The Core Equation

```
Agent = LLM + Tools + Loop
```

This tutorial is a barebones, from scratch, AI agent implementation, making the mechanics visible and understandable.

## Quick Start

```bash
# Set your API key
export ANTHROPIC_API_KEY="your-key"

# Interactive exploration (recommended for learning)
uv run ipython

# Or jump straight to the complete agent
uv run python claude/step3_conversation_loop.py
```

## Step 1: Simple LLM Chat

**File**: `step1_simple_llm_chat.py`

Start here to understand the foundation - basic conversation with an LLM.

### What You'll Learn
- How API calls work (raw request/response visible)
- Token counting and economics
- Context accumulation problem
- Difference between stateful and stateless calls

### Interactive Session
```python
# Import the basic client
>>> from claude.step1_simple_llm_chat import TokenAwareClient
>>> client = TokenAwareClient()

# Have a conversation
>>> client.chat("What is Python?")
# [Shows raw API call, waits for review, then shows response]

# Check token usage - watch it grow!
>>> client.count_tokens()

# Continue chatting - context accumulates
>>> client.chat("Can you give me an example?")

# Compare with stateless call (no history)
>>> result = client.chat_without_history("What is Python?")
>>> print(f"Tokens used: {result['input_tokens']}")

# Reset when context gets too large
>>> client.reset()
```

**Every message includes ALL previous messages. This gives the LLM "memory" but causes context to grow rapidly.**

## Step 2: Add Tools

**File**: `step2_tool_system.py`

Tools transform an LLM from a chatbot into an agent that can interact with the world.

### What You'll Learn
- Tool definition in Claude's JSON schema format
- Tool execution loop pattern
- How LLMs decide when to use tools
- Real Python functions called by AI decisions

### Interactive Session
```python
# Import the tool-aware client
>>> from claude.step2_tool_system import ToolAwareClient
>>> client = ToolAwareClient()

# Ask about files - triggers tool use
>>> client.chat("What Python files are in the current directory?")
# [Shows tool execution: list_files]

# Multi-step task
>>> client.chat("Create a simple hello.py script")
# [Shows tool execution: write_file]

>>> client.chat("Now read it back to confirm")
# [Shows tool execution: read_file]

# Watch context grow with tool use
>>> client.show_context()
```

### The Tool Loop

**Key Decision Point**: Watch for `stop_reason` in API responses!

```python
while response.stop_reason == "tool_use":
    # LLM wants to use a tool
    execute_tool()
    # Send result back to LLM
    # LLM decides next action (might be another tool!)
```

#### What to Look For in API Responses

When you run the demos, pay attention to Claude's `stop_reason` field:

- **`stop_reason: "tool_use"`** - Claude needs the "agent" to execute a tool on its behalf to continue
  - The response will contain a `tool_use` block specifying which tool and parameters
  - The agent must execute this tool and send results back
  - Claude is NOT done - it needs tool results to proceed

- **`stop_reason: "end_turn"`** - Claude is satisfied and ready to respond
  - The response contains the final answer for the user
  - No more tools needed for this request
  - The agent can display the response and wait for next user input

Example API response when Claude wants a tool:
```json
{
  "stop_reason": "tool_use",
  "content": [
    {
      "type": "tool_use",
      "name": "read_file",
      "input": {"path": "README.md"}
    }
  ]
}
```

Example when Claude is done:
```json
{
  "stop_reason": "end_turn",
  "content": [
    {
      "type": "text",
      "text": "I've successfully created the file..."
    }
  ]
}
```

This loop is what makes it an agent - it can take multiple actions to complete a task.

## Step 3: Conversation Loop

**File**: `step3_conversation_loop.py`

The final piece - an interactive loop that maintains state across multiple user interactions.

### What You'll Learn
- How conversation loops create interactive agents
- State management across interactions
- Context growth in real usage
- Why reset/pruning strategies matter

### Running the Agent
```bash
# Start the interactive agent
uv run python claude/step3_conversation_loop.py

# Available commands:
# - exit: quit the agent
# - reset: clear conversation history
# - context: show current token usage
```

### Example Session
Try asking the agent to:
1. "Create a Python script that calculates fibonacci numbers"
2. "Now add error handling to it"
3. "Can you also add type hints?"

Watch how context grows with each interaction!

## Key Patterns

### Context Management Challenge
Every production agent faces the same problem:
- **Cursor**: Aggressive pruning, viewport-based reading
- **Aider**: Git diff focus, architect/executor separation
- **Copilot**: Small windows, frequent resets
- **This demo**: Shows the raw problem, no optimization

### Tool Execution
Claude requires explicit control:
```python
1. LLM decides to use tool
2. We execute the Python function
3. Send result back to LLM
4. LLM decides next action (loop!)
```

### Why This Matters
Understanding these mechanics helps you:
- Debug agent behavior
- Optimize context usage
- Build custom agents
- Understand limitations

## Files in This Directory

- `step1_simple_llm_chat.py` - Basic LLM conversation with token awareness
- `step2_tool_system.py` - Adds file operation tools
- `step3_conversation_loop.py` - Complete interactive agent
- `README.md` - This file

## Next Steps

1. Run through each step interactively in IPython
2. Watch the raw API calls to understand the mechanics
3. Experiment with different prompts and observe context growth
4. Consider how you'd handle context limits in production

Remember: Behind every AI coding assistant (Cursor, Aider, Copilot) are coding agent(s) implemented using a more sophisticated version of this basic pattern!
