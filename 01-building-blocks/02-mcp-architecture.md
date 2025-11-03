# MCP Architecture

## 🎯 Learning Objectives
By the end of this lesson, you'll understand:
- The client-server architecture of MCP
- Different transport layers (stdio, HTTP, SSE)
- MCP capabilities: Tools, Resources, and Prompts
- How Pydantic AI fits into the architecture

---

## 🏗️ Client-Server Architecture

MCP follows a **client-server model**:

```
┌──────────────────────────────────────────────────┐
│                  CLIENT SIDE                     │
│                                                  │
│  ┌────────────────────────────────────────┐    │
│  │   Your AI Application                  │    │
│  │   (Pydantic AI Agent)                  │    │
│  └──────────────────┬─────────────────────┘    │
│                     │                            │
│  ┌──────────────────▼─────────────────────┐    │
│  │   MCP Client                           │    │
│  │   - MCPServer (Pydantic AI)            │    │
│  │   - FastMCPToolset                     │    │
│  └──────────────────┬─────────────────────┘    │
└─────────────────────┼──────────────────────────┘
                      │
                      │ MCP Protocol
                      │ (Transport Layer)
                      │
┌─────────────────────▼──────────────────────────┐
│                  SERVER SIDE                    │
│                                                 │
│  ┌──────────────────────────────────────────┐  │
│  │   MCP Server                             │  │
│  │   - Exposes Tools/Resources/Prompts      │  │
│  └──────────────────┬───────────────────────┘  │
│                     │                           │
│  ┌──────────────────▼───────────────────────┐  │
│  │   External Services                      │  │
│  │   - Databases, APIs, File Systems, etc.  │  │
│  └──────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
```

### Key Points:
- **Client** = Your Pydantic AI agent (requests capabilities)
- **Server** = MCP server (provides capabilities)
- **Transport** = How they communicate

---

## 🚀 Transport Layers

MCP supports multiple ways for clients and servers to communicate:

### 1. **STDIO (Standard Input/Output)**
Used when the MCP server runs as a **subprocess** on your local machine.

```python
# Example: Running a Python MCP server as subprocess
from pydantic_ai.mcp import MCPServerStdio

# The client starts the server process and communicates via stdin/stdout
server = MCPServerStdio(
    'uv',  # Command to run
    args=['run', 'mcp-run-python', 'stdio'],  # Arguments
    timeout=10  # Timeout in seconds
)
```

**Use Case**: Local tools, scripts, development servers

```
Your App → STDIN → MCP Server Process → STDOUT → Your App
```

---

### 2. **HTTP with SSE (Server-Sent Events)**
Used when the MCP server is running as a **separate HTTP service**.

```python
# Example: Connecting to a remote MCP server via HTTP
from pydantic_ai.mcp import MCPServerSSE

# The client connects to an HTTP endpoint
server = MCPServerSSE('http://localhost:3001/sse')
```

**Use Case**: Remote services, production deployments, shared tools

```
Your App → HTTP GET → MCP Server (HTTP) → SSE Stream → Your App
```

---

### 3. **Streamable HTTP**
Another HTTP-based transport for streaming responses.

```python
# Example: Streamable HTTP transport
from pydantic_ai.mcp import MCPServerStreamableHTTP

# Connect using streamable HTTP protocol
server = MCPServerStreamableHTTP('http://localhost:8000/mcp')
```

**Use Case**: Streaming responses, real-time data

---

## 🧰 MCP Capabilities

MCP servers can provide three types of capabilities:

### 1. **Tools** 🔧
Functions that the AI agent can call to perform actions.

**Example Tools:**
- `search_web(query: str)` - Search the internet
- `execute_code(code: str)` - Run Python code
- `query_database(sql: str)` - Query a database

```python
# When a tool is available, the agent can use it like this:
# Agent thinks: "I need to search for something"
# Agent calls: search_web("Pydantic AI MCP")
# Server executes the search and returns results
```

---

### 2. **Resources** 📁
Data or content that the agent can read (but not execute).

**Example Resources:**
- File contents
- Documentation
- Configuration data
- API responses

```python
# Resources are read-only data sources
# Agent can access: "Read the file at resources://docs/config.md"
# Server returns the content
```

---

### 3. **Prompts** 💬
Pre-defined prompt templates that can be used by agents.

**Example Prompts:**
- "Analyze this code for security issues"
- "Summarize this document"
- "Generate unit tests"

```python
# Prompts are reusable templates
# Agent can use: "Apply the 'code_review' prompt to this code"
# Server provides the structured prompt
```

---

## 🔄 Communication Flow

Here's how a typical interaction works:

```
1. Agent Initialization
   ├─ Pydantic AI Agent created
   ├─ MCP Client configured (MCPServer or FastMCPToolset)
   └─ Connection established to MCP Server

2. Capability Discovery
   ├─ Client asks: "What tools/resources/prompts do you have?"
   └─ Server responds with available capabilities

3. Agent Execution
   ├─ User asks a question
   ├─ Agent decides it needs a tool
   ├─ Client sends tool request to Server
   ├─ Server executes the tool
   ├─ Server returns result
   └─ Agent uses result to continue reasoning

4. Response Generation
   └─ Agent provides final answer to user
```

---

## 🧩 Pydantic AI's Role

Pydantic AI simplifies MCP integration:

```python
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStdio

# Step 1: Create an MCP server connection
mcp_server = MCPServerStdio('uv', args=['run', 'server.py'])

# Step 2: Create an agent with the MCP server as a toolset
agent = Agent(
    'openai:gpt-4',           # Your LLM model
    toolsets=[mcp_server]      # MCP server provides tools automatically!
)

# Step 3: Run the agent - it automatically has access to all MCP tools!
result = await agent.run('Search for the latest AI news')
```

**What Pydantic AI does for you:**
✅ Manages MCP connections (stdio, HTTP, SSE)
✅ Automatically discovers tools from MCP servers
✅ Handles tool calling and result processing
✅ Integrates seamlessly with your agents

---

## 📊 Architecture Comparison

### Traditional Approach (Without MCP)
```
Agent → Custom Integration 1 → Tool 1
      → Custom Integration 2 → Tool 2
      → Custom Integration 3 → Tool 3
```
❌ Lots of custom code
❌ Maintenance nightmare
❌ Not reusable

### MCP Approach
```
Agent → MCP Client → MCP Protocol → [Tool 1, Tool 2, Tool 3]
```
✅ Standard protocol
✅ Reusable clients and servers
✅ Easy to add new tools

---

## 🎯 Key Takeaways

✅ **Client-Server Model** - Clear separation of concerns
✅ **Multiple Transports** - stdio (local), HTTP/SSE (remote)
✅ **Three Capabilities** - Tools (actions), Resources (data), Prompts (templates)
✅ **Automatic Integration** - Pydantic AI handles the complexity
✅ **Flexible** - Mix and match different servers and transports

---

## 🔜 What's Next?

Now that you understand the architecture, we'll dive into:
- **MCP Clients** - How to connect to MCP servers
- **Configuration Options** - Different ways to set up connections
- **Hands-on Examples** - Building your first MCP-powered agent

Ready to get practical? Let's move on! 🚀
