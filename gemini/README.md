# Gemini AI Coding Agent Tutorial

A complete AI coding agent in ~300 lines of Python, built in three progressive steps.

## The Core Equation

```
Agent = LLM + Tools + Loop
```

This tutorial shows exactly how to build an AI agent from scratch using Google's Gemini API, making the mechanics visible and understandable.

## Quick Start

```bash
# Set your API key
export GOOGLE_AI_API_KEY="your-key"

# Interactive exploration (recommended for learning)
uv run ipython

# Or jump straight to the complete agent
uv run python gemini/step3_conversation_loop.py
```

## Step 1: Simple LLM Chat

**File**: `step1_simple_llm_chat.py`

Start here to understand the foundation - basic conversation with an LLM.

### What You'll Learn
- How Gemini API calls work (simpler than Claude!)
- Token counting built into responses
- Context accumulation problem
- String-based content format (vs structured messages)

### Interactive Session
```python
# Import the basic client
>>> from gemini.step1_simple_llm_chat import TokenAwareClient
>>> client = TokenAwareClient()

# Have a conversation
>>> client.chat("What is Python?")
# [Shows raw API call, waits for review, then shows response]

# Check token usage
>>> client.count_tokens()

# Continue chatting - context accumulates
>>> client.chat("Can you give me an example?")

# Compare with stateless call (no history)
>>> result = client.chat_without_history("What is Python?")
>>> print(f"Tokens used: {result['input_tokens']}")

# Reset when context gets too large
>>> client.reset()
```

### Key Differences from Claude
- Content is a simple string, not structured messages
- Token counting is built into responses (no separate API)
- Automatic context caching available (bonus feature!)

## Step 2: Add Tools

**File**: `step2_tool_system.py`

Tools transform an LLM from a chatbot into an agent that can interact with the world.

### What You'll Learn
- Tool definition using FunctionDeclarations
- Manual tool execution control (educational mode)
- How Gemini can do automatic OR manual function calling
- Real Python functions called by AI decisions

### Interactive Session
```python
# Import the tool-aware client
>>> from gemini.step2_tool_system import ToolAwareClient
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

**Key Decision Point**: Watch for `function_calls` in API responses!

```python
while True:
    # LLM analyzes and might want a tool
    response = generate_content(with_tools)
    
    if response.function_calls:
        # Execute the tool
        result = execute_tool()
        # Add result to context
        # Loop continues!
    else:
        # Done - show response
        break
```

#### What to Look For in API Responses

When you run the demos, pay attention to Gemini's response structure:

- **`response.function_calls` exists** - Gemini needs the "agent" to execute a tool to continue
  - The response will contain `function_calls` with the function name and arguments
  - The agent must execute this tool and send results back
  - Gemini is NOT done - it needs tool results to proceed

- **`response.text` exists (no function_calls)** - Gemini is satisfied and ready to respond
  - The response contains the final answer for the user
  - No more tools needed for this request
  - The agent can display the response and wait for next user input

Example API response when Gemini wants a tool:
```json
{
  "candidates": [{
    "content": {
      "parts": [{
        "function_call": {
          "name": "read_file",
          "args": {"path": "README.md"}
        }
      }]
    }
  }]
}
```

Example when Gemini is done:
```json
{
  "candidates": [{
    "content": {
      "parts": [{
        "text": "I've successfully created the file..."
      }]
    }
  }],
  "usage_metadata": {
    "prompt_token_count": 123,
    "candidates_token_count": 45
  }
}
```

This loop is what makes it an agent - it can take multiple actions to complete a task.

### Gemini's Unique Feature
Gemini can do automatic function calling (just pass Python functions directly!), but we disable it for educational transparency to show the mechanics.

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
uv run python gemini/step3_conversation_loop.py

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

### Gemini API Advantages
- **Simpler format**: String content vs structured messages
- **Built-in token counting**: No separate API call needed
- **Automatic functions**: Can pass Python functions directly (we disable for education)
- **Context caching**: Automatic optimization for repeated content

### Tool Execution Modes

#### Automatic (Easier, Less Transparent)
```python
# Just pass the Python function!
def read_file(path: str) -> str:
    return Path(path).read_text()

config = types.GenerateContentConfig(
    tools=[read_file],  # Direct function
)
# Gemini calls it automatically
```

#### Manual (Educational, More Control)
```python
# Define schema explicitly
function = types.FunctionDeclaration(...)
tool = types.Tool(function_declarations=[function])

config = types.GenerateContentConfig(
    tools=[tool],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(
        disable=True  # We control execution
    )
)
```

We use manual mode to show the mechanics clearly.

## Files in This Directory

- `step1_simple_llm_chat.py` - Basic LLM conversation with token awareness
- `step2_tool_system.py` - Adds file operation tools
- `step3_conversation_loop.py` - Complete interactive agent
- `README.md` - This file

## Next Steps

1. Run through each step interactively in IPython
2. Watch the raw API calls to understand the mechanics
3. Experiment with automatic vs manual function calling
4. Compare with the Claude implementation to see API differences

Remember: Every AI coding assistant (Cursor, Aider, Copilot) is just a sophisticated version of this basic pattern!