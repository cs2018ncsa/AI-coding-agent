# How AI Coding Agents Work

## A Brief and Grossly Simplified History of LLMs

### Hype-cycle 1: LLMs and ChatGPT

Out of the box, Large Language Models are "just" next token predictors. You put text/tokens in. You get text/tokens out.

They can't:

- Read, write or modify files on your filesystem
- Execute commands
- Access the internet
- Know about events after their training cutoff date
- Remember previous conversations (without explicit context)

### Hype-cycle 2: Retrieval-Augmented Generation (RAG)

RAG enables better context with a retrieval system that adds (hopefully) relevant data to the prompt for integration into the LLM's context window.

RAG doesn't fundamentally change LLM capabilities. It just makes better use of them. It's **still a passive process.**

### Hype-cycle 3: Function calling / Tool Use

Tools and tool use allow LLMs to go from passive responders into **active agents -> "Agentic AI"**. Instead of being limited to whatever context they're given, LLMs are trained for tool use to accomplish tasks.

**Example**: In order to fulfill a user request, an LLM determines it needs to have the contents of a file located on the user's filesystem added to its context window. Because the LLM is capable of tool use, it evaluates the set of tool descriptions provided to it via an API and identifies a tool capable of reading a file. From the tool's specification, the LLM is able to make a structured request that the tool be executed and the results be included in the subsequent API call. These results become part of the session's context window.

## Anatomy of a Coding Agent

A coding agent is a control system / loop / harness - whatever you want to call it - that coordinates the interaction between the user, the LLM and the set of tools made available to the LLM. That's it!

## The Agent Process Flow

### Main loop
1. User submits text
2. Text is appended to conversation history and sent back to LLM (context window)
3. The LLM evaluates the context window and determines the next action:
   - LLM is able to respond to the latest input without the need for any tools → goto step 2
   - LLM determines tool use is required to accomplish some task relevant to the user's input. -> Goto tool use loop

### Tool use loop
1. LLM requests tool execution by agent
2. Agent executes the requested tool
3. Tool results are added to the conversation history by the agent and sent back to the LLM (context window)
4. If the LLM determines more tool use is necessary return to step 1 of tool use loop
5. Return to main loop (conversation continues)

## The Core Equation

```
Agent = LLM + Tools + Loop
```

This simple equation captures the essence of every coding agent. The implementations in this repository demonstrate this pattern in ~300 lines of Python, making the mechanics visible and understandable.

## Agentic AI

The pattern you see here - **User input + LLM + Tools + Loop** - is universal across all "agentic" AI systems.

The same general pattern is behind agents across every domain:
- **Research Agents**: Tools for search, paper retrieval, data analysis
- **Customer Service Agents**: Tools for account access, transaction processing, knowledge bases
- **DevOps Agents**: Tools for system monitoring, command execution, deployment management
- **Data Analysis Agents**: Tools for database queries, calculations, visualization generation

What changes is the tool set, not the underlying architecture.

**The Coding Agent's capabilities are determined by:**

1. Context manipulation by the agent
2. The LLM's tool-use training process
3. The LLM's understanding of the available tools
4. The quality of the tool set

Different LLMs exhibit distinct tool use behaviors - some are more conservative, others more aggressive in tool selection, and they vary in their ability to chain tools effectively or handle tool failures gracefully. Tool design remains critical, but the LLM's training process is equally important for determining real-world agent performance.

## We left a **LOT** out

Real-world coding agents are a LOT more than a few hundred lines of Python and some API calls. Production systems must handle:

- **Context Management**: Sophisticated pruning, caching, and windowing strategies
- **Error Recovery**: Graceful handling of tool failures, API errors, and edge cases
- **Security**: Sandboxing, permission systems, and safety checks
- **Performance**: Parallelization, streaming, and optimization
- **User Experience**: Progress indicators, interruption handling, and undo/redo
- **State Persistence**: Session management and conversation recovery
- **Cost Optimization**: Token usage monitoring and intelligent context reduction

## More Advanced Topics

- **Models are not agents are not IDEs**: Understanding the separation of concerns
- **Where does differentiation between agents happen?**: Tool quality, context management, UX
- **Do you lean into model improvement or scaffolding?**: How does the scaffolding keep up with model improvements?
- **Sub-agents (as tools)**: Hierarchical agent architectures
- **Internal vs External tools**: Security and capability boundaries
- **Too many tools/MCP servers**: Models can get confused on best tool to use
- **MCP (Model Context Protocol)**: Standardizing tool interfaces
- **ACP (Agent Communication Protocol)**: Standardizing agent interfaces
- **Prompt engineering → Context engineering**: Prompt engineering is a subset of context engineering.

## Context Window: The Primary Constraint

The most critical limitation in production AI agents is the context window. Every message in a conversation includes ALL previous messages, giving the LLM "memory" but causing context to grow rapidly. This leads to:

- **Token limits**: Hard caps on conversation length
- **Cost escalation**: More tokens = higher API costs
- **Performance degradation**: Longer contexts = slower responses
- **Quality issues**: Too much context can confuse the model. Context rot.

This repository deliberately shows the raw problem without optimization, so you can understand why these strategies are necessary.

## Next Steps

Now that you understand the concepts, explore the implementations:

1. **Start with the code**: Look at the step-by-step implementations in `claude/` or `gemini/`
2. **Run the interactive tutorials**: Use IPython to see API calls in real-time
3. **Experiment with context limits**: Watch how quickly tokens accumulate
4. **Compare approaches**: See how Claude and Gemini handle tools differently

Remember: Behind every AI coding assistant (Cursor, Aider, Copilot) are coding agents implemented using more sophisticated versions of this basic pattern!
