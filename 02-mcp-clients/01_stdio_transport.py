"""
MCP Client: STDIO Transport (Subprocess Communication)
======================================================

This file demonstrates how to use MCPServerStdio to connect to MCP servers
that run as local subprocesses and communicate via standard input/output.

Topics Covered:
1. What is STDIO transport
2. When to use STDIO vs HTTP
3. Setting up MCPServerStdio
4. Running MCP servers as subprocesses
5. Complete working examples

Requirements:
- pip install "pydantic-ai-slim[openai]"
- Set OPENAI_API_KEY environment variable
"""

import asyncio
import os
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStdio


# ============================================================================
# UNDERSTANDING STDIO TRANSPORT
# ============================================================================
"""
STDIO (Standard Input/Output) Transport:
---------------------------------------
STDIO is used when the MCP server runs as a SUBPROCESS on your local machine.

How it works:
1. Your Python code starts the MCP server as a subprocess
2. Communication happens via stdin (input) and stdout (output)
3. The server process lives as long as your application runs
4. When your app exits, the subprocess terminates

Visual Flow:
┌─────────────────────────────────────────────────────────┐
│  Your Python Application (This File)                    │
│                                                          │
│  ┌────────────────────────────────────────────┐        │
│  │  Pydantic AI Agent                         │        │
│  │  with MCPServerStdio                       │        │
│  └───────────────┬────────────────────────────┘        │
│                  │                                       │
│                  │ Sends requests via STDIN             │
│                  │ Receives responses via STDOUT        │
│                  ▼                                       │
│  ┌─────────────────────────────────────────────────┐   │
│  │  MCP Server Process (subprocess)                │   │
│  │  - Running locally in your machine              │   │
│  │  - Started by MCPServerStdio                    │   │
│  │  - Provides tools, resources, prompts           │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘

When to use STDIO:
✓ Local development and testing
✓ Running trusted scripts on your machine
✓ When you need low latency (no network overhead)
✓ Private/sensitive operations (stays on your machine)

When NOT to use STDIO:
✗ Need to share tools with other machines
✗ Running in production with multiple instances
✗ Server is already running separately
"""


# ============================================================================
# EXAMPLE 1: Basic STDIO Server Connection
# ============================================================================

async def basic_stdio_example():
    """
    Demonstrates the most basic STDIO server connection.

    This example shows the essential components needed to connect
    to an MCP server via STDIO transport.
    """
    print("\n" + "="*70)
    print("EXAMPLE 1: Basic STDIO Connection")
    print("="*70 + "\n")

    # -----------------------------------------------------------------------
    # STEP 1: Create the MCP server connection
    # -----------------------------------------------------------------------
    # MCPServerStdio takes three main parameters:
    # - command: The executable to run (e.g., 'python', 'node', 'uv')
    # - args: List of arguments to pass to the command
    # - timeout: How long to wait for server startup (seconds)
    # -----------------------------------------------------------------------

    mcp_server = MCPServerStdio(
        'uv',  # Command: Using 'uv' package runner
        args=[
            'run',              # uv subcommand
            'mcp-run-python',   # The MCP server package
            'stdio'             # Transport type argument
        ],
        timeout=10  # Wait up to 10 seconds for server to start
    )

    # -----------------------------------------------------------------------
    # STEP 2: Create an agent with the MCP server as a toolset
    # -----------------------------------------------------------------------
    # The agent automatically discovers and uses all tools provided
    # by the MCP server. No need to manually register each tool!
    # -----------------------------------------------------------------------

    agent = Agent(
        'openai:gpt-4',  # Specify your LLM model
        toolsets=[mcp_server],  # Pass the MCP server as a toolset
        system_prompt=(
            'You are a helpful assistant with access to external tools '
            'via MCP. Use the tools when needed to answer questions.'
        )
    )

    # -----------------------------------------------------------------------
    # STEP 3: Use the agent
    # -----------------------------------------------------------------------
    # When you run the agent, it can automatically call MCP tools
    # based on what the LLM decides is needed
    # -----------------------------------------------------------------------

    # Note: This is commented out because it requires a real MCP server
    # In the next examples, we'll show real working implementations
    """
    result = await agent.run('What tools do you have access to?')
    print(f"Agent Response: {result.data}")
    """

    print("Configuration created successfully!")
    print(f"Command: {mcp_server}")
    print("\nThis creates a subprocess that:")
    print("  1. Runs 'uv run mcp-run-python stdio'")
    print("  2. Communicates via stdin/stdout")
    print("  3. Provides tools to the agent")
    print("="*70 + "\n")


# ============================================================================
# EXAMPLE 2: STDIO with Environment Variables
# ============================================================================

async def stdio_with_env_vars():
    """
    Demonstrates passing environment variables to the MCP server subprocess.

    Many MCP servers need API keys or configuration via environment variables.
    This example shows how to pass them securely.
    """
    print("\n" + "="*70)
    print("EXAMPLE 2: STDIO with Environment Variables")
    print("="*70 + "\n")

    # -----------------------------------------------------------------------
    # Creating a server that needs environment variables
    # -----------------------------------------------------------------------
    # Example: Brave Search MCP Server needs a BRAVE_API_KEY
    # We pass environment variables using the 'env' parameter
    # -----------------------------------------------------------------------

    mcp_server = MCPServerStdio(
        command="npx",  # Using Node.js package runner
        args=[
            "-y",  # Auto-confirm npx
            "@modelcontextprotocol/server-brave-search"  # MCP server package
        ],
        env={
            # Pass API key from your environment
            "BRAVE_API_KEY": os.getenv("BRAVE_API_KEY", "your-api-key-here")
        },
        timeout=15  # Brave search might take longer to initialize
    )

    print("Server Configuration:")
    print(f"  Command: npx -y @modelcontextprotocol/server-brave-search")
    print(f"  Environment: BRAVE_API_KEY={'*' * 10}")
    print("\nThis server can now:")
    print("  ✓ Access the Brave Search API")
    print("  ✓ Search the web on behalf of the agent")
    print("  ✓ Return real-time search results")

    # -----------------------------------------------------------------------
    # Use with an agent
    # -----------------------------------------------------------------------
    # The agent can now search the web using Brave Search!
    # -----------------------------------------------------------------------

    agent = Agent(
        'openai:gpt-4',
        toolsets=[mcp_server],
        system_prompt='You can search the web using Brave Search.'
    )

    # Example query (commented out - requires valid API key):
    """
    result = await agent.run('Search for the latest news about AI')
    print(f"\nSearch Results: {result.data}")
    """

    print("="*70 + "\n")


# ============================================================================
# EXAMPLE 3: Multiple STDIO Servers
# ============================================================================

async def multiple_stdio_servers():
    """
    Demonstrates using multiple MCP servers simultaneously.

    Your agent can connect to multiple MCP servers at once,
    giving it access to a combined set of tools from all servers.
    """
    print("\n" + "="*70)
    print("EXAMPLE 3: Multiple STDIO Servers")
    print("="*70 + "\n")

    # -----------------------------------------------------------------------
    # Server 1: Web Search
    # -----------------------------------------------------------------------
    search_server = MCPServerStdio(
        command="npx",
        args=["-y", "@modelcontextprotocol/server-brave-search"],
        env={"BRAVE_API_KEY": os.getenv("BRAVE_API_KEY", "key1")},
        timeout=15
    )

    # -----------------------------------------------------------------------
    # Server 2: File System Access
    # -----------------------------------------------------------------------
    filesystem_server = MCPServerStdio(
        command="npx",
        args=["-y", "@modelcontextprotocol/server-filesystem", "/tmp"],
        timeout=10
    )

    # -----------------------------------------------------------------------
    # Server 3: Custom Python MCP Server
    # -----------------------------------------------------------------------
    custom_server = MCPServerStdio(
        command="uv",
        args=["run", "my-custom-mcp-server"],
        timeout=10
    )

    # -----------------------------------------------------------------------
    # Create agent with ALL servers
    # -----------------------------------------------------------------------
    # The agent now has access to tools from ALL three servers!
    # -----------------------------------------------------------------------

    agent = Agent(
        'openai:gpt-4',
        toolsets=[
            search_server,       # Web search tools
            filesystem_server,   # File system tools
            custom_server        # Your custom tools
        ],
        system_prompt=(
            'You have access to multiple tools:\n'
            '1. Web search via Brave\n'
            '2. File system operations\n'
            '3. Custom tools\n'
            'Use them as needed to help the user.'
        )
    )

    print("Agent created with 3 MCP servers:")
    print("  1. Brave Search - Web search capabilities")
    print("  2. File System - Read/write files in /tmp")
    print("  3. Custom Server - Your custom tools")
    print("\nThe agent can now:")
    print("  ✓ Search the web")
    print("  ✓ Read and write files")
    print("  ✓ Use your custom tools")
    print("  ✓ Combine tools to solve complex tasks")

    # Example of a complex query using multiple tools:
    """
    result = await agent.run(
        'Search for Python best practices, '
        'then create a file with the top 5 tips.'
    )
    # The agent would:
    # 1. Use search_server to search the web
    # 2. Use filesystem_server to create a file
    # 3. Return the result
    """

    print("="*70 + "\n")


# ============================================================================
# EXAMPLE 4: Error Handling and Timeout Configuration
# ============================================================================

async def error_handling_example():
    """
    Demonstrates proper error handling for STDIO connections.

    Things that can go wrong:
    - Server command not found
    - Server fails to start
    - Server times out
    - Server crashes during operation
    """
    print("\n" + "="*70)
    print("EXAMPLE 4: Error Handling")
    print("="*70 + "\n")

    # -----------------------------------------------------------------------
    # Handling server startup timeout
    # -----------------------------------------------------------------------

    try:
        # Server with a short timeout for demonstration
        mcp_server = MCPServerStdio(
            command="uv",
            args=["run", "slow-mcp-server"],
            timeout=5  # Only wait 5 seconds
        )

        agent = Agent('openai:gpt-4', toolsets=[mcp_server])

        # If server takes longer than 5 seconds to start, this will fail
        # result = await agent.run('Hello')

        print("✓ Server started successfully within timeout")

    except TimeoutError as e:
        print(f"✗ Server failed to start within timeout: {e}")
        print("  Solution: Increase timeout or fix server startup")

    except FileNotFoundError as e:
        print(f"✗ Server command not found: {e}")
        print("  Solution: Install the required command or check PATH")

    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        print("  Solution: Check server logs and configuration")

    # -----------------------------------------------------------------------
    # Best practices for timeout configuration
    # -----------------------------------------------------------------------

    print("\nTimeout Best Practices:")
    print("  • Simple servers: 5-10 seconds")
    print("  • Servers with heavy dependencies: 15-30 seconds")
    print("  • Servers that download data: 30-60 seconds")
    print("  • Development: Use longer timeouts for easier debugging")
    print("  • Production: Use shorter timeouts for faster failures")

    print("="*70 + "\n")


# ============================================================================
# EXAMPLE 5: Complete Working Example Pattern
# ============================================================================

class MCPStdioExample:
    """
    A complete class showing best practices for MCP STDIO usage.

    This demonstrates a production-ready pattern for using STDIO servers.
    """

    def __init__(self, model: str = 'openai:gpt-4'):
        """
        Initialize the MCP client.

        Args:
            model: The LLM model to use
        """
        self.model = model
        self.agent = None
        self.servers = []

    def add_server(
        self,
        command: str,
        args: list[str],
        env: dict[str, str] | None = None,
        timeout: int = 10
    ):
        """
        Add an MCP server to the configuration.

        Args:
            command: The command to execute
            args: Arguments for the command
            env: Environment variables for the server
            timeout: Startup timeout in seconds
        """
        server = MCPServerStdio(
            command=command,
            args=args,
            env=env or {},
            timeout=timeout
        )
        self.servers.append(server)
        print(f"✓ Added server: {command} {' '.join(args)}")

    def create_agent(self, system_prompt: str):
        """
        Create the agent with all configured servers.

        Args:
            system_prompt: Instructions for the agent
        """
        if not self.servers:
            raise ValueError("No servers configured. Add servers first.")

        self.agent = Agent(
            self.model,
            toolsets=self.servers,
            system_prompt=system_prompt
        )
        print(f"✓ Agent created with {len(self.servers)} server(s)")

    async def run(self, query: str) -> str:
        """
        Run a query with the agent.

        Args:
            query: The user's question or request

        Returns:
            The agent's response
        """
        if not self.agent:
            raise ValueError("Agent not created. Call create_agent() first.")

        result = await self.agent.run(query)
        return result.data


async def complete_example():
    """
    Demonstrates the complete pattern using the class above.
    """
    print("\n" + "="*70)
    print("EXAMPLE 5: Complete Working Pattern")
    print("="*70 + "\n")

    # Initialize the client
    client = MCPStdioExample(model='openai:gpt-4')

    # Add servers (examples - commented out)
    # client.add_server(
    #     command="npx",
    #     args=["-y", "@modelcontextprotocol/server-brave-search"],
    #     env={"BRAVE_API_KEY": os.getenv("BRAVE_API_KEY")},
    #     timeout=15
    # )

    # Create the agent
    # client.create_agent(
    #     system_prompt="You are a helpful assistant with web search."
    # )

    # Run queries
    # response = await client.run("What's the weather today?")
    # print(f"Response: {response}")

    print("Complete pattern demonstrated!")
    print("Use this pattern in your applications for clean MCP integration.")
    print("="*70 + "\n")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

async def main():
    """
    Run all examples to learn about STDIO transport.
    """
    print("\n" + "="*70)
    print("MCP CLIENT: STDIO TRANSPORT")
    print("="*70)

    # Run examples
    await basic_stdio_example()
    await stdio_with_env_vars()
    await multiple_stdio_servers()
    await error_handling_example()
    await complete_example()

    print("\n" + "="*70)
    print("✅ You now understand STDIO transport!")
    print("="*70)
    print("\nKey Takeaways:")
    print("  • STDIO is for local subprocess servers")
    print("  • Use 'env' parameter for API keys")
    print("  • You can use multiple servers together")
    print("  • Always handle timeouts and errors")
    print("  • Perfect for development and local tools")
    print("\nNext: Learn about HTTP/SSE transport for remote servers!")
    print("="*70 + "\n")


if __name__ == '__main__':
    asyncio.run(main())
