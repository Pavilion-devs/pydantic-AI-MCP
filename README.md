# MCP with Pydantic AI - Complete Learning Guide

A comprehensive, hands-on guide to learning the Model Context Protocol (MCP) with Pydantic AI. This guide includes detailed explanations and working code examples for every concept.

## 🎯 What You'll Learn

- **What MCP is** and why it's revolutionary for AI applications
- **MCP Architecture** - clients, servers, transports, and capabilities
- **Building MCP Clients** - connecting to servers via STDIO, HTTP/SSE
- **Configuration Management** - JSON configs, environment variables, multi-environment setup
- **FastMCP Integration** - enhanced features with zero-latency direct integration
- **Building MCP Servers** - creating tools, resources, and prompts
- **Production Patterns** - error handling, retries, security, best practices

## 📚 Guide Structure

```
mcp-pydantic-ai-guide/
├── 01-building-blocks/          # Core concepts and fundamentals
│   ├── 01-what-is-mcp.md       # Introduction to MCP
│   ├── 02-mcp-architecture.md   # Understanding the architecture
│   └── basic_concepts.py        # Runnable Python examples
│
├── 02-mcp-clients/              # Working with MCP clients
│   ├── 01_stdio_transport.py   # STDIO (subprocess) connections
│   ├── 02_http_sse_transport.py # HTTP/SSE remote connections
│   └── 03_json_config.py        # JSON configuration patterns
│
├── 03-fastmcp-client/           # FastMCP enhanced features
│   └── 01_fastmcp_basics.py     # Direct integration and usage
│
├── 04-mcp-servers/              # Building your own servers
│   └── 01_basic_server.py       # Creating tools and servers
│
├── examples/                     # Complete working examples
│   └── complete_example.py      # Full research assistant app
│
└── README.md                    # This file
```

## 🚀 Quick Start

### Prerequisites

1. **Python 3.10+**
2. **Package manager** (pip or uv recommended)
3. **API Keys** (Optional - for running examples):
   - OpenAI API key (for GPT-4)
   - Or any other supported LLM provider

### Installation

#### Option 1: Using pip

```bash
# Install Pydantic AI with MCP support
pip install "pydantic-ai-slim[openai,fastmcp]"
```

#### Option 2: Using uv (Recommended)

```bash
# Install uv if you don't have it
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv add "pydantic-ai-slim[openai,fastmcp]"
```

### Set Up Environment Variables

```bash
# Create a .env file
echo "OPENAI_API_KEY=your-api-key-here" > .env

# Or export directly
export OPENAI_API_KEY="your-api-key-here"
```

## 📖 Learning Path

### Path 1: For Complete Beginners

Start here if you're new to MCP:

1. **Read**: `01-building-blocks/01-what-is-mcp.md`
   - Understand what MCP is and why it exists

2. **Read**: `01-building-blocks/02-mcp-architecture.md`
   - Learn about clients, servers, and transports

3. **Run**: `01-building-blocks/basic_concepts.py`
   ```bash
   python 01-building-blocks/basic_concepts.py
   ```
   - See the concepts in action

4. **Run**: `02-mcp-clients/01_stdio_transport.py`
   ```bash
   python 02-mcp-clients/01_stdio_transport.py
   ```
   - Learn to connect to local MCP servers

5. **Run**: `02-mcp-clients/02_http_sse_transport.py`
   ```bash
   python 02-mcp-clients/02_http_sse_transport.py
   ```
   - Learn to connect to remote servers

6. **Run**: `examples/complete_example.py`
   ```bash
   python examples/complete_example.py
   ```
   - See a complete working application

### Path 2: For Developers Building MCP Servers

Start here if you want to build MCP servers:

1. **Read**: Core concepts (Building Blocks)
   - Get the foundation

2. **Run**: `04-mcp-servers/01_basic_server.py`
   ```bash
   python 04-mcp-servers/01_basic_server.py
   ```
   - Learn to create your own MCP server

3. **Run**: `03-fastmcp-client/01_fastmcp_basics.py`
   ```bash
   python 03-fastmcp-client/01_fastmcp_basics.py
   ```
   - Understand FastMCP's direct integration

4. **Study**: `examples/complete_example.py`
   - See production-ready patterns

### Path 3: For Production Applications

Start here for enterprise/production use:

1. **Study**: Configuration management
   ```bash
   python 02-mcp-clients/03_json_config.py
   ```
   - Learn environment-specific configs

2. **Study**: HTTP/SSE transport
   ```bash
   python 02-mcp-clients/02_http_sse_transport.py
   ```
   - Production deployment patterns
   - SSL/TLS configuration
   - Error handling and retries

3. **Study**: Complete example
   ```bash
   python examples/complete_example.py
   ```
   - Production-ready code structure

## 💡 Key Concepts

### MCP in 60 Seconds

**MCP** = Model Context Protocol = A standard way for AI apps to use external tools

```python
# Without MCP: Custom integration for each tool
def my_agent():
    # Custom code for Tool A
    # Custom code for Tool B
    # Custom code for Tool C
    # = Lots of work!

# With MCP: One protocol, many tools
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStdio

server = MCPServerStdio('uv', args=['run', 'mcp-server'])
agent = Agent('openai:gpt-4', toolsets=[server])
# All tools from server are automatically available!
```

### Three Ways to Use MCP with Pydantic AI

#### 1. MCPServer (Standard Protocol)

```python
from pydantic_ai.mcp import MCPServerStdio

# Connect to subprocess server
server = MCPServerStdio('uv', args=['run', 'mcp-server'])
agent = Agent('openai:gpt-4', toolsets=[server])
```

**Use when**: Working with standard MCP servers, need full MCP spec support

#### 2. FastMCPToolset (Enhanced Features)

```python
from fastmcp import FastMCP
from pydantic_ai.toolsets.fastmcp import FastMCPToolset

# Embed server directly (zero latency!)
server = FastMCP('my_server')

@server.tool()
async def my_tool(x: int) -> int:
    return x * 2

toolset = FastMCPToolset(server)
agent = Agent('openai:gpt-4', toolsets=[toolset])
```

**Use when**: Building single app, need performance, want simple Python tools

#### 3. JSON Configuration

```python
from pydantic_ai.mcp import load_mcp_servers

# Load multiple servers from config
servers = load_mcp_servers('mcp_config.json')
agent = Agent('openai:gpt-4', toolsets=list(servers.values()))
```

**Use when**: Managing multiple servers, sharing configs across tools

### Transport Types

| Transport | Use Case | Example |
|-----------|----------|---------|
| **STDIO** | Local subprocess servers | Development, local tools |
| **HTTP/SSE** | Remote HTTP servers | Production, microservices |
| **StreamableHTTP** | Streaming responses | Real-time data |

## 🔧 Common Patterns

### Pattern 1: Local Development Server

```python
from fastmcp import FastMCP
from pydantic_ai import Agent
from pydantic_ai.toolsets.fastmcp import FastMCPToolset

# Create server with tools
server = FastMCP('dev-server')

@server.tool()
async def hello(name: str) -> str:
    return f"Hello, {name}!"

# Use directly
toolset = FastMCPToolset(server)
agent = Agent('openai:gpt-4', toolsets=[toolset])

# Run
result = await agent.run('Say hello to Alice')
```

### Pattern 2: Production Multi-Server

```python
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerSSE

# Multiple remote services
search = MCPServerSSE('https://search-api.com/mcp')
database = MCPServerSSE('https://db-api.com/mcp')
analytics = MCPServerSSE('https://analytics-api.com/mcp')

# Agent with all servers
agent = Agent(
    'openai:gpt-4',
    toolsets=[search, database, analytics]
)
```

### Pattern 3: Environment-Based Configuration

```python
import os
from pathlib import Path
from pydantic_ai.mcp import load_mcp_servers
from pydantic_ai import Agent

# Load environment-specific config
env = os.getenv('APP_ENV', 'development')
config_path = Path(f'mcp_config_{env}.json')

# Create agent
servers = load_mcp_servers(config_path)
agent = Agent('openai:gpt-4', toolsets=list(servers.values()))
```

## 📝 Example Use Cases

### Research Assistant (See `examples/complete_example.py`)

- Search the web
- Save and organize notes
- Analyze text
- Generate summaries
- Export reports

### Code Analysis Tool

- Read code files
- Run static analysis
- Execute tests
- Generate documentation

### Data Pipeline Agent

- Query databases
- Transform data
- Generate reports
- Send notifications

### DevOps Assistant

- Monitor systems
- Check logs
- Deploy services
- Manage infrastructure

## 🐛 Troubleshooting

### Common Issues

#### 1. `ModuleNotFoundError: No module named 'fastmcp'`

**Solution**:
```bash
pip install "pydantic-ai-slim[fastmcp]"
```

#### 2. `Server timeout` or connection errors

**Solution**:
```python
# Increase timeout
server = MCPServerStdio(
    'uv',
    args=['run', 'server'],
    timeout=30  # Increase from default
)
```

#### 3. API key errors

**Solution**:
```bash
# Ensure environment variable is set
export OPENAI_API_KEY="your-key"

# Or use .env file
echo "OPENAI_API_KEY=your-key" > .env
```

#### 4. SSL certificate errors

**Solution**:
```python
import httpx
import ssl

# Custom SSL context
ssl_context = ssl.create_default_context()
client = httpx.AsyncClient(verify=ssl_context)

server = MCPServerSSE('https://...', http_client=client)
```

## 🔐 Security Best Practices

1. **Never commit API keys** to version control
2. **Use environment variables** for secrets
3. **Enable SSL/TLS** in production
4. **Validate inputs** in MCP tools
5. **Handle errors gracefully**
6. **Use connection timeouts**
7. **Implement rate limiting**
8. **Log security events**

## 🚢 Deployment

### Docker Example

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy code
COPY . .

# Set environment variables
ENV OPENAI_API_KEY=""
ENV APP_ENV="production"

# Run server
CMD ["python", "-m", "your_mcp_server"]
```

### Environment Variables

```bash
# Development
APP_ENV=development
OPENAI_API_KEY=your-dev-key
DEBUG=true

# Production
APP_ENV=production
OPENAI_API_KEY=your-prod-key
DEBUG=false
SSL_VERIFY=true
```

## 📚 Additional Resources

- **Official Docs**: https://ai.pydantic.dev/mcp/overview/
- **MCP Spec**: https://spec.modelcontextprotocol.io/
- **Pydantic AI**: https://ai.pydantic.dev/
- **FastMCP**: https://github.com/jlowin/fastmcp
- **MCP Servers**: https://github.com/modelcontextprotocol/servers

## 🤝 Contributing

Found an issue or want to improve the guide? Contributions are welcome!

## 📄 License

This guide is provided as educational material. Feel free to use and adapt for your learning.

## 🎓 Learning Tips

1. **Run every example** - Don't just read, execute the code
2. **Modify the examples** - Change parameters, add features
3. **Build something** - Apply what you learn to a real project
4. **Read error messages** - They're educational!
5. **Experiment** - Break things and fix them
6. **Share** - Teach others what you've learned

## ✅ Checklist

Use this checklist to track your progress:

- [ ] Understand what MCP is and why it exists
- [ ] Know the difference between clients and servers
- [ ] Can connect to STDIO servers
- [ ] Can connect to HTTP/SSE servers
- [ ] Understand JSON configuration
- [ ] Know when to use FastMCP vs MCPServer
- [ ] Can build a basic MCP server
- [ ] Can define tools with proper types
- [ ] Understand error handling patterns
- [ ] Can deploy to production

## 🎉 Next Steps

After completing this guide:

1. **Build your own MCP server** for a real use case
2. **Integrate multiple MCP servers** in an application
3. **Deploy to production** with proper security
4. **Share your server** with the MCP community
5. **Contribute** to the MCP ecosystem

---

**Happy Learning! 🚀**

If you found this guide helpful, consider sharing it with others learning MCP!
