"""
FastMCP Client: Basics and Direct Server Integration
====================================================

This file demonstrates FastMCPToolset, an alternative to MCPServer that
provides enhanced features like tool transformation and OAuth support.

Topics Covered:
1. What is FastMCP and how it differs from MCPServer
2. Installing FastMCP dependencies
3. Direct FastMCP server integration (no network)
4. Basic FastMCPToolset usage
5. When to use FastMCP vs MCPServer

Requirements:
- pip install "pydantic-ai-slim[fastmcp,openai]"
- Set OPENAI_API_KEY environment variable
"""

import asyncio
from pydantic_ai import Agent


# ============================================================================
# UNDERSTANDING FASTMCP
# ============================================================================
"""
What is FastMCP?
----------------
FastMCP is described as "The fast, Pythonic way to build MCP servers and clients."

Key Differences from Standard MCP:

Standard MCPServer (pydantic_ai.mcp):
• Official MCP protocol implementation
• Supports sampling (agent-to-agent communication)
• More complete MCP spec support
• Best for standard MCP use cases

FastMCPToolset (pydantic_ai.toolsets.fastmcp):
• Enhanced MCP implementation by FastMCP team
• Tool Transformation capabilities
• OAuth support for authentication
• Simpler API for common cases
• Direct server embedding (no network overhead)
• Currently lacks sampling support

When to Use FastMCPToolset:
✓ Need tool transformation features
✓ OAuth authentication required
✓ Embedding server in same codebase
✓ Want simplified API
✓ Don't need sampling/agent-to-agent communication

When to Use MCPServer:
✓ Need full MCP spec compliance
✓ Agent-to-agent communication (sampling)
✓ Standard MCP server compatibility
✓ Working with existing MCP ecosystem

Visual Comparison:

MCPServer Flow:
┌──────────┐   MCP Protocol   ┌────────────────┐
│  Agent   │ ←─────────────→  │  MCP Server    │
│          │   (subprocess    │  (separate     │
│          │    or HTTP)      │   process)     │
└──────────┘                  └────────────────┘

FastMCPToolset Flow (Direct):
┌──────────────────────────────────┐
│  Agent + FastMCP Server          │
│  (same process, no network)      │
│                                  │
│  ┌──────┐  Direct  ┌──────────┐ │
│  │Agent │ ←──────→ │ FastMCP  │ │
│  │      │   Calls  │ Server   │ │
│  └──────┘          └──────────┘ │
└──────────────────────────────────┘
  Zero network latency!
"""


# ============================================================================
# INSTALLATION
# ============================================================================
"""
Installing FastMCP Support:
---------------------------

Option 1: pip
pip install "pydantic-ai-slim[fastmcp]"

Option 2: uv (recommended)
uv add "pydantic-ai-slim[fastmcp]"

This installs the fastmcp package which provides:
• FastMCPToolset client
• FastMCP server framework
• Tool transformation utilities
• OAuth support
"""


# ============================================================================
# EXAMPLE 1: Direct FastMCP Server Integration
# ============================================================================

async def direct_server_integration():
    """
    Demonstrates embedding a FastMCP server directly in your application.

    This is FastMCP's killer feature: zero-latency tool access by running
    the server in the same process as your agent.
    """
    print("\n" + "="*70)
    print("EXAMPLE 1: Direct FastMCP Server Integration")
    print("="*70 + "\n")

    # -----------------------------------------------------------------------
    # STEP 1: Create a FastMCP server with tools
    # -----------------------------------------------------------------------
    # Import FastMCP (only needed if fastmcp is installed)
    # -----------------------------------------------------------------------

    try:
        from fastmcp import FastMCP
        from pydantic_ai.toolsets.fastmcp import FastMCPToolset
    except ImportError:
        print("❌ FastMCP not installed. Install with:")
        print("   pip install 'pydantic-ai-slim[fastmcp]'")
        print("="*70 + "\n")
        return

    # -----------------------------------------------------------------------
    # Create a FastMCP server
    # -----------------------------------------------------------------------
    # The server is just a Python object - no subprocess, no network!
    # -----------------------------------------------------------------------

    fastmcp_server = FastMCP('my_server')

    # -----------------------------------------------------------------------
    # STEP 2: Define tools on the server
    # -----------------------------------------------------------------------
    # Tools are just async functions decorated with @fastmcp_server.tool()
    # -----------------------------------------------------------------------

    @fastmcp_server.tool()
    async def add(a: int, b: int) -> int:
        """
        Add two numbers together.

        Args:
            a: First number
            b: Second number

        Returns:
            Sum of a and b
        """
        return a + b

    @fastmcp_server.tool()
    async def multiply(a: int, b: int) -> int:
        """
        Multiply two numbers.

        Args:
            a: First number
            b: Second number

        Returns:
            Product of a and b
        """
        return a * b

    @fastmcp_server.tool()
    async def get_weather(city: str) -> str:
        """
        Get weather for a city (mock implementation).

        Args:
            city: Name of the city

        Returns:
            Weather description
        """
        # In real app, would call weather API
        return f"The weather in {city} is sunny and 72°F"

    # -----------------------------------------------------------------------
    # STEP 3: Create a toolset from the server
    # -----------------------------------------------------------------------
    # FastMCPToolset wraps the server for use with Pydantic AI
    # -----------------------------------------------------------------------

    toolset = FastMCPToolset(fastmcp_server)

    print("✓ Created FastMCP server with tools:")
    print("  • add(a, b) - Add two numbers")
    print("  • multiply(a, b) - Multiply two numbers")
    print("  • get_weather(city) - Get weather info")

    # -----------------------------------------------------------------------
    # STEP 4: Create an agent with the toolset
    # -----------------------------------------------------------------------

    agent = Agent(
        'openai:gpt-4',
        toolsets=[toolset],
        system_prompt=(
            'You are a helpful assistant with access to math and weather tools. '
            'Use the tools when needed to answer questions.'
        )
    )

    print("\n✓ Created agent with FastMCP toolset")

    # -----------------------------------------------------------------------
    # STEP 5: Use the agent
    # -----------------------------------------------------------------------

    # Example queries (commented out - requires API key)
    """
    # Math query
    result1 = await agent.run('What is 25 + 17?')
    print(f"\nMath Query: {result1.data}")
    # Agent will call the add() tool

    # Complex math
    result2 = await agent.run('Calculate 8 times 7, then add 10')
    print(f"\nComplex Math: {result2.data}")
    # Agent will call multiply() then add()

    # Weather query
    result3 = await agent.run('What is the weather in San Francisco?')
    print(f"\nWeather Query: {result3.data}")
    # Agent will call get_weather()
    """

    print("\n🚀 Benefits of Direct Integration:")
    print("  ✓ Zero network latency (same process)")
    print("  ✓ No subprocess management")
    print("  ✓ Simpler debugging")
    print("  ✓ Easy to add tools dynamically")
    print("  ✓ Full Python ecosystem access")

    print("="*70 + "\n")


# ============================================================================
# EXAMPLE 2: FastMCP with Multiple Tool Groups
# ============================================================================

async def multiple_tool_groups():
    """
    Demonstrates organizing tools into logical groups.

    When you have many tools, it's good practice to organize them.
    """
    print("\n" + "="*70)
    print("EXAMPLE 2: Multiple Tool Groups")
    print("="*70 + "\n")

    try:
        from fastmcp import FastMCP
        from pydantic_ai.toolsets.fastmcp import FastMCPToolset
    except ImportError:
        print("❌ FastMCP not installed")
        print("="*70 + "\n")
        return

    # -----------------------------------------------------------------------
    # Create a server with categorized tools
    # -----------------------------------------------------------------------

    server = FastMCP('multi_tool_server')

    # --- Math Tools ---

    @server.tool()
    async def add(a: float, b: float) -> float:
        """Add two numbers."""
        return a + b

    @server.tool()
    async def subtract(a: float, b: float) -> float:
        """Subtract b from a."""
        return a - b

    @server.tool()
    async def multiply(a: float, b: float) -> float:
        """Multiply two numbers."""
        return a * b

    @server.tool()
    async def divide(a: float, b: float) -> float:
        """Divide a by b."""
        if b == 0:
            return float('inf')
        return a / b

    # --- String Tools ---

    @server.tool()
    async def uppercase(text: str) -> str:
        """Convert text to uppercase."""
        return text.upper()

    @server.tool()
    async def lowercase(text: str) -> str:
        """Convert text to lowercase."""
        return text.lower()

    @server.tool()
    async def count_words(text: str) -> int:
        """Count words in text."""
        return len(text.split())

    # --- List Tools ---

    @server.tool()
    async def sort_numbers(numbers: list[int]) -> list[int]:
        """Sort a list of numbers."""
        return sorted(numbers)

    @server.tool()
    async def find_max(numbers: list[int]) -> int:
        """Find maximum number in list."""
        return max(numbers) if numbers else 0

    # -----------------------------------------------------------------------
    # Create toolset and agent
    # -----------------------------------------------------------------------

    toolset = FastMCPToolset(server)
    agent = Agent(
        'openai:gpt-4',
        toolsets=[toolset],
        system_prompt=(
            'You have access to math, string, and list manipulation tools. '
            'Use them to help answer questions.'
        )
    )

    print("✓ Created server with organized tools:")
    print("\n  Math Tools:")
    print("    • add, subtract, multiply, divide")
    print("\n  String Tools:")
    print("    • uppercase, lowercase, count_words")
    print("\n  List Tools:")
    print("    • sort_numbers, find_max")

    # Example queries
    """
    # Math
    result = await agent.run('What is (10 + 5) * 3?')

    # String
    result = await agent.run('Convert "hello world" to uppercase')

    # List
    result = await agent.run('Find the maximum of [3, 7, 2, 9, 1]')
    """

    print("="*70 + "\n")


# ============================================================================
# EXAMPLE 3: FastMCP with Complex Return Types
# ============================================================================

async def complex_return_types():
    """
    Demonstrates using Pydantic models as return types.

    FastMCP integrates seamlessly with Pydantic for structured data.
    """
    print("\n" + "="*70)
    print("EXAMPLE 3: Complex Return Types")
    print("="*70 + "\n")

    try:
        from fastmcp import FastMCP
        from pydantic_ai.toolsets.fastmcp import FastMCPToolset
        from pydantic import BaseModel
    except ImportError:
        print("❌ FastMCP not installed")
        print("="*70 + "\n")
        return

    # -----------------------------------------------------------------------
    # Define data models
    # -----------------------------------------------------------------------

    class User(BaseModel):
        """A user in the system."""
        id: int
        name: str
        email: str
        active: bool

    class SearchResult(BaseModel):
        """A search result."""
        title: str
        url: str
        snippet: str
        relevance: float

    class WeatherData(BaseModel):
        """Weather information."""
        city: str
        temperature: float
        condition: str
        humidity: int

    # -----------------------------------------------------------------------
    # Create server with typed tools
    # -----------------------------------------------------------------------

    server = FastMCP('typed_server')

    @server.tool()
    async def get_user(user_id: int) -> User:
        """
        Get user information by ID.

        Args:
            user_id: The user's ID

        Returns:
            User object with details
        """
        # Mock implementation
        return User(
            id=user_id,
            name=f"User {user_id}",
            email=f"user{user_id}@example.com",
            active=True
        )

    @server.tool()
    async def search_web(query: str) -> list[SearchResult]:
        """
        Search the web for a query.

        Args:
            query: Search query

        Returns:
            List of search results
        """
        # Mock implementation
        return [
            SearchResult(
                title=f"Result for: {query}",
                url="https://example.com/1",
                snippet="This is a relevant result...",
                relevance=0.95
            ),
            SearchResult(
                title=f"Another result: {query}",
                url="https://example.com/2",
                snippet="More information about...",
                relevance=0.87
            )
        ]

    @server.tool()
    async def get_weather_data(city: str) -> WeatherData:
        """
        Get detailed weather data.

        Args:
            city: City name

        Returns:
            Weather data object
        """
        # Mock implementation
        return WeatherData(
            city=city,
            temperature=72.5,
            condition="Partly Cloudy",
            humidity=65
        )

    # -----------------------------------------------------------------------
    # Create agent
    # -----------------------------------------------------------------------

    toolset = FastMCPToolset(server)
    agent = Agent(
        'openai:gpt-4',
        toolsets=[toolset],
        system_prompt='You can look up users, search the web, and get weather data.'
    )

    print("✓ Created server with structured return types:")
    print("  • get_user(id) -> User")
    print("  • search_web(query) -> list[SearchResult]")
    print("  • get_weather_data(city) -> WeatherData")
    print("\n🎯 Benefits of typed returns:")
    print("  ✓ LLM gets structured data")
    print("  ✓ Type safety in your code")
    print("  ✓ Automatic validation")
    print("  ✓ Better documentation")

    print("="*70 + "\n")


# ============================================================================
# EXAMPLE 4: Comparing FastMCP vs MCPServer
# ============================================================================

def compare_fastmcp_vs_mcpserver():
    """
    Side-by-side comparison of FastMCP and MCPServer approaches.
    """
    print("\n" + "="*70)
    print("EXAMPLE 4: FastMCP vs MCPServer Comparison")
    print("="*70 + "\n")

    print("FastMCPToolset Approach:")
    print("-" * 70)
    print("""
from fastmcp import FastMCP
from pydantic_ai import Agent
from pydantic_ai.toolsets.fastmcp import FastMCPToolset

# Define server and tools in same file
server = FastMCP('my_server')

@server.tool()
async def add(a: int, b: int) -> int:
    return a + b

# Use directly (same process)
toolset = FastMCPToolset(server)
agent = Agent('openai:gpt-4', toolsets=[toolset])

Pros:
✓ Zero network latency
✓ Simple setup
✓ Easy debugging
✓ Dynamic tool addition
✓ Full Python access

Cons:
✗ No sampling support
✗ Not a separate service
✗ Can't share across apps
    """)

    print("\nMCPServer Approach:")
    print("-" * 70)
    print("""
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStdio

# Connect to external server (subprocess or HTTP)
server = MCPServerStdio('uv', args=['run', 'mcp-server'])

# Tools come from external server
agent = Agent('openai:gpt-4', toolsets=[server])

Pros:
✓ Full MCP spec support
✓ Sampling (agent-to-agent)
✓ Separate service
✓ Shareable across apps
✓ Standard ecosystem

Cons:
✗ Network/subprocess overhead
✗ More complex setup
✗ Harder debugging
✗ Separate codebase
    """)

    print("\nWhen to Use Each:")
    print("-" * 70)
    print("""
Use FastMCPToolset when:
• Building a single application
• Performance is critical
• Tools are application-specific
• You want simple Python tooling
• Don't need agent-to-agent communication

Use MCPServer when:
• Building distributed systems
• Need to share tools across apps
• Want standard MCP compatibility
• Need sampling capabilities
• Working with existing MCP servers
    """)

    print("="*70 + "\n")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

async def main():
    """
    Run all examples to learn about FastMCP basics.
    """
    print("\n" + "="*70)
    print("FASTMCP CLIENT: BASICS AND DIRECT INTEGRATION")
    print("="*70)

    # Run examples
    await direct_server_integration()
    await multiple_tool_groups()
    await complex_return_types()
    compare_fastmcp_vs_mcpserver()

    print("\n" + "="*70)
    print("✅ You now understand FastMCP basics!")
    print("="*70)
    print("\nKey Takeaways:")
    print("  • FastMCP embeds servers in your app (zero latency)")
    print("  • Use @server.tool() decorator for tools")
    print("  • Supports complex Pydantic types")
    print("  • Great for single applications")
    print("  • Choose based on your use case")
    print("\nNext: Learn about FastMCP remote connections!")
    print("="*70 + "\n")


if __name__ == '__main__':
    asyncio.run(main())
