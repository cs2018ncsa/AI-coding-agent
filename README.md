# AI Coding Agent - Educational Implementation

A minimal, transparent implementation of an AI coding agent in ~300 lines of Python. This repository demonstrates the core mechanics behind tools like Cursor, Aider, and GitHub Copilot, focusing on the fundamental constraint of production AI agents: context window management.

## What This Is

An educational implementation showing that an AI agent is simply:

```
Agent = LLM + Tools + Loop
```

The code makes visible what production agents hide: API calls, token counting, tool execution, and the rapid growth of context that limits all LLM-based systems.

## Quick Start

### Prerequisites

You must provide your own API key for the LLM provider you want to use:

- **Claude (Anthropic)**: Set `ANTHROPIC_API_KEY` environment variable
- **Gemini (Google)**: Set `GOOGLE_AI_API_KEY` environment variable

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/ai-coding-agent.git
cd ai-coding-agent

# Install dependencies with uv
uv sync
```

### Usage

#### Run the Complete Agent

```bash
# Claude implementation (recommended - well-tested)
uv run python claude/step3_conversation_loop.py

# Gemini implementation (experimental)
uv run python gemini/step3_conversation_loop.py
```

#### Interactive Tutorial (Recommended)

Step through the implementation to understand each component:

```bash
# Start IPython
uv run ipython

# Step 1: Basic LLM chat with token visibility
>>> from claude.step1_simple_llm_chat import TokenAwareClient
>>> client = TokenAwareClient()
>>> client.chat("What is Python?")
>>> client.count_tokens()  # See how context grows

# Step 2: Add tools (file operations)
>>> from claude.step2_tool_system import ToolAwareClient
>>> client = ToolAwareClient()
>>> client.chat("List Python files in current directory")
>>> client.chat("Create a hello.py file")

# Step 3: Run complete agent
>>> exit()
uv run python claude/step3_conversation_loop.py
```

## Repository Structure

```
ai-coding-agent/
├── claude/                          # Anthropic Claude implementation
│   ├── step1_simple_llm_chat.py    # Basic chat mechanics
│   ├── step2_tool_system.py        # Tool system integration
│   ├── step3_conversation_loop.py  # Complete agent loop
│   └── README.md                    # Claude-specific tutorial
│
├── gemini/                          # Google Gemini implementation
│   ├── step1_simple_llm_chat.py    # Basic chat mechanics
│   ├── step2_tool_system.py        # Tool system integration
│   ├── step3_conversation_loop.py  # Complete agent loop
│   └── README.md                    # Gemini-specific tutorial
│
├── tests/                           # Test suite
├── CLAUDE.md                        # Instructions for Claude Code
├── HOW_AGENTS_WORK.md              # Educational content about AI agents
├── pyproject.toml                   # Dependencies
├── uv.lock                          # Locked dependencies
└── README.md                        # This file
```

## Key Features

- **Progressive Learning**: Three steps from basic chat to full agent
- **API Transparency**: See exact API calls and responses
- **Token Visibility**: Watch context costs accumulate in real-time
- **Tool Execution**: Manual control loop (not hidden by frameworks)
- **Dual Implementation**: Compare Claude and Gemini approaches

## What You'll Learn

1. **Step 1**: How LLMs maintain "memory" through conversation history
2. **Step 2**: How tools transform LLMs from chatbots to agents
3. **Step 3**: How the conversation loop creates an interactive assistant

Each implementation is self-contained and thoroughly commented, designed for learning rather than production use.

## Documentation

- **[HOW_AGENTS_WORK.md](HOW_AGENTS_WORK.md)**: Deep dive into AI agent concepts, architecture, and constraints
- **[claude/README.md](claude/README.md)**: Detailed Claude implementation tutorial
- **[gemini/README.md](gemini/README.md)**: Detailed Gemini implementation tutorial

## Development

```bash
# Format code
uv run ruff format

# Check code quality
uv run ruff check

# Run tests
uv run pytest tests/
```

## Why This Exists

Production AI coding assistants are complex systems with sophisticated optimizations. This repository strips away that complexity to show the fundamental mechanics that power every AI agent, making it clear that behind the magic is a simple pattern: an LLM making decisions, tools providing capabilities, and a loop maintaining state.

## License

MIT