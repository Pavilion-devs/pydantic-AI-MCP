# MCP with Pydantic AI - Cheatsheet

Quick reference for common MCP patterns and code snippets.

## 🚀 Installation

```bash
# Using pip
pip install "pydantic-ai-slim[openai,fastmcp]"

# Using uv (recommended)
uv add "pydantic-ai-slim[openai,fastmcp]"
```

## 🔑 Environment Setup

```bash
# Set API key
export OPENAI_API_KEY="your-key"

# Or use .env file
echo "OPENAI_API_KEY=your-key" > .env
```

## 📦 Imports

```python
# MCP Clients
from pydantic_ai.mcp import MCPServerStdio, MCPServerSSE, MCPServerStreamableHTTP
from pydantic_ai.mcp import load_mcp_servers

# FastMCP
from fastmcp import FastMCP
from pydantic_ai.toolsets.fastmcp import FastMCPToolset

# Pydantic AI
from pydantic_ai import Agent
from pydantic import BaseModel
```

## 🔌 Connecting to Servers

### STDIO (Local Subprocess)

```python
from pydantic_ai.mcp import MCPServerStdio

# Basic
server = MCPServerStdio('uv', args=['run', 'server'])

# With environment variables
server = MCPServerStdio(
    'npx',
    args=['-y', 'server-package'],
    env={'API_KEY': 'your-key'},
    timeout=10
)
```

### HTTP/SSE (Remote Server)

```python
from pydantic_ai.mcp import MCPServerSSE

# Basic
server = MCPServerSSE('http://localhost:3001/sse')

# HTTPS with custom SSL
import httpx
import ssl

ssl_context = ssl.create_default_context()
client = httpx.AsyncClient(verify=ssl_context)
server = MCPServerSSE('https://api.example.com/sse', http_client=client)
```

### Streamable HTTP

```python
from pydantic_ai.mcp import MCPServerStreamableHTTP

server = MCPServerStreamableHTTP('http://localhost:8000/mcp')
```

### JSON Configuration

```python
from pydantic_ai.mcp import load_mcp_servers

# Load from JSON file
servers = load_mcp_servers('mcp_config.json')

# Use all servers
agent = Agent('openai:gpt-4', toolsets=list(servers.values()))
```

## 🤖 Creating Agents

### Basic Agent

```python
from pydantic_ai import Agent

agent = Agent(
    'openai:gpt-4',
    system_prompt='You are a helpful assistant.'
)
```

### Agent with MCP Server

```python
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStdio

server = MCPServerStdio('uv', args=['run', 'server'])
agent = Agent('openai:gpt-4', toolsets=[server])
```

### Agent with Multiple Servers

```python
server1 = MCPServerStdio('uv', args=['run', 'server1'])
server2 = MCPServerSSE('http://localhost:3001/sse')

agent = Agent(
    'openai:gpt-4',
    toolsets=[server1, server2],
    system_prompt='You have access to multiple tools.'
)
```

### Running an Agent

```python
# Async usage
result = await agent.run('Your question here')
print(result.data)

# With streaming
async with agent.run_stream('Your question') as response:
    async for chunk in response.stream_text():
        print(chunk, end='')
```

## 🛠️ Building MCP Servers

### Basic FastMCP Server

```python
from fastmcp import FastMCP

server = FastMCP('my-server')

@server.tool()
async def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b

# Run the server
# server.run()
```

### Server with Complex Types

```python
from fastmcp import FastMCP
from pydantic import BaseModel

server = FastMCP('typed-server')

class User(BaseModel):
    id: int
    name: str
    email: str

@server.tool()
async def get_user(user_id: int) -> User:
    """Get user by ID."""
    return User(id=user_id, name="John", email="john@example.com")

@server.tool()
async def search(query: str) -> list[str]:
    """Search for items."""
    return [f"Result 1 for {query}", f"Result 2 for {query}"]
```

### Server with Error Handling

```python
@server.tool()
async def divide(a: float, b: float) -> float:
    """Divide a by b."""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b
```

## 🔗 FastMCP Direct Integration

```python
from fastmcp import FastMCP
from pydantic_ai import Agent
from pydantic_ai.toolsets.fastmcp import FastMCPToolset

# Create server
server = FastMCP('my-server')

@server.tool()
async def hello(name: str) -> str:
    return f"Hello, {name}!"

# Use directly (no subprocess/network)
toolset = FastMCPToolset(server)
agent = Agent('openai:gpt-4', toolsets=[toolset])
```

## 📝 JSON Configuration Format

```json
{
  "mcpServers": {
    "server-name": {
      "command": "executable",
      "args": ["arg1", "arg2"],
      "env": {
        "API_KEY": "value"
      }
    }
  }
}
```

### Example Configurations

#### Python Server

```json
{
  "mcpServers": {
    "python-server": {
      "command": "uv",
      "args": ["run", "mcp-run-python", "stdio"]
    }
  }
}
```

#### Node Server with API Key

```json
{
  "mcpServers": {
    "brave-search": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-brave-search"],
      "env": {
        "BRAVE_API_KEY": "your-api-key"
      }
    }
  }
}
```

## 🔐 Security Patterns

### Environment Variables

```python
import os

# Get from environment
api_key = os.getenv('API_KEY')

# With default
api_key = os.getenv('API_KEY', 'default-value')

# Required (raises if not set)
api_key = os.environ['API_KEY']
```

### SSL/TLS Configuration

```python
import httpx
import ssl

# Custom SSL context
ssl_context = ssl.create_default_context()
ssl_context.load_verify_locations('/path/to/ca-bundle.crt')

# With client certificates
ssl_context.load_cert_chain(
    certfile='/path/to/cert.pem',
    keyfile='/path/to/key.pem'
)

# Create HTTP client
client = httpx.AsyncClient(verify=ssl_context)

# Use with MCP server
server = MCPServerSSE('https://api.example.com/sse', http_client=client)
```

## 🐛 Error Handling

### Try-Catch Pattern

```python
try:
    result = await agent.run('Your question')
    print(result.data)
except Exception as e:
    print(f"Error: {e}")
```

### Timeout Configuration

```python
import httpx

# Custom timeout
client = httpx.AsyncClient(
    timeout=httpx.Timeout(
        connect=5.0,
        read=30.0,
        write=10.0,
        pool=5.0
    )
)

server = MCPServerSSE('http://api.example.com/sse', http_client=client)
```

### Retry Logic

```python
async def run_with_retry(agent, query, max_retries=3):
    """Run agent with retry logic."""
    for attempt in range(max_retries):
        try:
            return await agent.run(query)
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            await asyncio.sleep(2 ** attempt)  # Exponential backoff
```

## 📊 Common Patterns

### Configuration Manager

```python
import os
from pathlib import Path
from pydantic_ai.mcp import load_mcp_servers

# Load environment-specific config
env = os.getenv('APP_ENV', 'development')
config_path = Path(f'mcp_config_{env}.json')
servers = load_mcp_servers(config_path)
```

### Multi-Server Agent

```python
# Define servers
search = MCPServerSSE('https://search-api.com/mcp')
db = MCPServerSSE('https://db-api.com/mcp')
analytics = MCPServerSSE('http://localhost:8080/mcp')

# Create agent with all
agent = Agent(
    'openai:gpt-4',
    toolsets=[search, db, analytics],
    system_prompt='You have access to search, database, and analytics.'
)
```

### Testing Tools Locally

```python
# Test tool without agent
result = await my_tool_function(arg1, arg2)
print(result)

# Or use the server directly
from fastmcp import FastMCP

server = FastMCP('test')

@server.tool()
async def test_tool(x: int) -> int:
    return x * 2

# Test
result = await test_tool(5)
assert result == 10
```

## 🎯 Quick Recipes

### 1. Simple Calculator Agent

```python
from fastmcp import FastMCP
from pydantic_ai import Agent
from pydantic_ai.toolsets.fastmcp import FastMCPToolset

server = FastMCP('calculator')

@server.tool()
async def add(a: float, b: float) -> float:
    return a + b

@server.tool()
async def multiply(a: float, b: float) -> float:
    return a * b

toolset = FastMCPToolset(server)
agent = Agent('openai:gpt-4', toolsets=[toolset])

result = await agent.run('What is 5 times 7 plus 10?')
```

### 2. Multi-Environment Setup

```python
# config_dev.json, config_prod.json
import os
from pydantic_ai.mcp import load_mcp_servers

env = os.getenv('ENV', 'dev')
servers = load_mcp_servers(f'config_{env}.json')
agent = Agent('openai:gpt-4', toolsets=list(servers.values()))
```

### 3. Production Server

```python
from pydantic_ai.mcp import MCPServerSSE
import httpx

# With proper timeout and SSL
client = httpx.AsyncClient(
    timeout=httpx.Timeout(30.0),
    verify=True
)

server = MCPServerSSE('https://api.production.com/mcp', http_client=client)
agent = Agent('openai:gpt-4', toolsets=[server])
```

## 🔍 Debugging Tips

```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Test tool directly
result = await my_tool(test_input)
print(f"Tool result: {result}")

# Check server connection
try:
    server = MCPServerStdio('uv', args=['run', 'server'])
    # If this succeeds, connection works
except Exception as e:
    print(f"Connection failed: {e}")
```

## 📚 Common Commands

```bash
# Run example
python examples/complete_example.py

# Test setup
python quickstart.py

# List available files
ls -R

# View file
cat 01-building-blocks/01-what-is-mcp.md

# Install dependencies
pip install -r requirements.txt
```

---

**Need more help?** Check the full README.md or individual lesson files!
