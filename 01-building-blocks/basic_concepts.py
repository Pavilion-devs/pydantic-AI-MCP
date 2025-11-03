"""
Building Blocks: Understanding MCP with Pydantic AI
===================================================

This file demonstrates the fundamental concepts of MCP (Model Context Protocol)
and how it integrates with Pydantic AI.

Topics Covered:
1. What MCP solves
2. Basic Agent without MCP
3. Basic Agent with MCP
4. Understanding the difference
"""

import asyncio
from pydantic_ai import Agent


# ============================================================================
# EXAMPLE 1: Traditional Agent WITHOUT MCP
# ============================================================================
# This is a basic Pydantic AI agent that only has access to the LLM's
# built-in knowledge. It cannot interact with external tools or services.
# ============================================================================

async def basic_agent_without_mcp():
    """
    Demonstrates a simple agent without any external tool access.

    Limitations:
    - Cannot search the web
    - Cannot access databases
    - Cannot execute code
    - Only relies on LLM's training data
    """

    # Create a basic agent with just a model
    # The agent only knows what the LLM was trained on
    agent = Agent(
        'openai:gpt-4',  # Specify which LLM to use
        system_prompt='You are a helpful assistant.'  # Basic instruction
    )

    # Run a query that would benefit from external data
    result = await agent.run('What is the current weather in New York?')

    # The agent will likely say it cannot access real-time data
    print("Agent Response (No MCP):")
    print(result.data)
    print("\n" + "="*60 + "\n")


# ============================================================================
# EXAMPLE 2: Understanding the MCP Architecture
# ============================================================================
# Before we create an MCP-enabled agent, let's understand the components:
#
# Component Breakdown:
# -------------------
# 1. Your Application (This file)
#    └─ Creates and runs the Pydantic AI Agent
#
# 2. MCP Client (Provided by Pydantic AI)
#    └─ MCPServerStdio, MCPServerSSE, or MCPServerStreamableHTTP
#    └─ Handles communication with MCP servers
#
# 3. Transport Layer (The connection method)
#    └─ STDIO: For local subprocess servers
#    └─ HTTP/SSE: For remote HTTP servers
#
# 4. MCP Server (External service)
#    └─ Provides Tools, Resources, and/or Prompts
#    └─ Examples: Web search, database access, code execution
#
# 5. LLM Provider (OpenAI, Anthropic, etc.)
#    └─ The actual language model doing the reasoning
# ============================================================================


# ============================================================================
# EXAMPLE 3: Conceptual MCP-Enabled Agent
# ============================================================================
# This example shows how an agent WOULD look with MCP integration.
# Note: This is pseudo-code to illustrate the concept.
# Real examples will come in the next lessons with actual MCP servers.
# ============================================================================

async def conceptual_mcp_agent():
    """
    Conceptual example showing how MCP extends agent capabilities.

    This is NOT runnable code - it's here to show the pattern.
    In the next lessons, we'll use real MCP servers.
    """

    print("CONCEPTUAL EXAMPLE - Understanding MCP Integration:")
    print("="*60)

    # -----------------------------------------------------------------------
    # STEP 1: Import the MCP client you need
    # -----------------------------------------------------------------------
    # from pydantic_ai.mcp import MCPServerStdio  # For local subprocess servers
    # from pydantic_ai.mcp import MCPServerSSE    # For remote HTTP servers

    # -----------------------------------------------------------------------
    # STEP 2: Create an MCP server connection
    # -----------------------------------------------------------------------
    # This tells Pydantic AI how to connect to the MCP server
    # mcp_server = MCPServerStdio(
    #     'command',           # The command to run the server
    #     args=['arg1', 'arg2'],  # Arguments for the command
    #     timeout=10           # Connection timeout
    # )

    # -----------------------------------------------------------------------
    # STEP 3: Create an agent with the MCP server as a toolset
    # -----------------------------------------------------------------------
    # The agent now has access to ALL tools provided by the MCP server!
    # agent = Agent(
    #     'openai:gpt-4',           # Your LLM model
    #     toolsets=[mcp_server],     # Pass the MCP server as a toolset
    #     system_prompt='You are a helpful assistant with access to external tools.'
    # )

    # -----------------------------------------------------------------------
    # STEP 4: Run the agent
    # -----------------------------------------------------------------------
    # The agent can now use MCP tools automatically!
    # When the LLM decides it needs to search the web, access a database,
    # or use any other MCP tool, Pydantic AI handles it automatically.
    # result = await agent.run('What is the current weather in New York?')

    # -----------------------------------------------------------------------
    # What happens behind the scenes:
    # -----------------------------------------------------------------------
    # 1. Your query goes to the LLM
    # 2. LLM sees it needs real-time data
    # 3. LLM decides to call a weather tool (provided by MCP server)
    # 4. Pydantic AI sends the tool request to the MCP server
    # 5. MCP server executes the tool (calls weather API)
    # 6. Result comes back through MCP → Pydantic AI → LLM
    # 7. LLM generates final response using the real data
    # 8. You get an accurate, up-to-date answer!

    print("With MCP, the agent can:")
    print("✓ Search the web in real-time")
    print("✓ Access databases")
    print("✓ Execute code safely")
    print("✓ Read files and resources")
    print("✓ Use ANY tool the MCP server provides")
    print("\n" + "="*60 + "\n")


# ============================================================================
# EXAMPLE 4: Understanding MCP Capabilities
# ============================================================================

class MCPCapabilitiesExplainer:
    """
    Explains the three types of capabilities MCP servers can provide.
    """

    @staticmethod
    def explain_tools():
        """
        TOOLS: Functions the agent can execute

        Tools are executable functions that perform actions.
        Think of them as "verbs" - things the agent can DO.
        """
        print("MCP CAPABILITY 1: TOOLS 🔧")
        print("="*60)
        print("Tools are functions the agent can call to perform actions.\n")

        print("Example Tools:")
        print("  • search_web(query: str) -> str")
        print("    └─ Searches the internet and returns results")
        print("")
        print("  • execute_python(code: str) -> str")
        print("    └─ Runs Python code in a sandbox and returns output")
        print("")
        print("  • query_database(sql: str) -> list")
        print("    └─ Executes SQL query and returns rows")
        print("")
        print("  • send_email(to: str, subject: str, body: str) -> bool")
        print("    └─ Sends an email and returns success status")
        print("\n" + "="*60 + "\n")

    @staticmethod
    def explain_resources():
        """
        RESOURCES: Data the agent can read

        Resources are read-only data sources.
        Think of them as "nouns" - things the agent can READ.
        """
        print("MCP CAPABILITY 2: RESOURCES 📁")
        print("="*60)
        print("Resources are data sources the agent can read (but not modify).\n")

        print("Example Resources:")
        print("  • file://project/README.md")
        print("    └─ Contents of the README file")
        print("")
        print("  • config://app/settings")
        print("    └─ Application configuration data")
        print("")
        print("  • docs://api/endpoints")
        print("    └─ API documentation content")
        print("")
        print("  • data://metrics/latest")
        print("    └─ Latest metrics data")
        print("\n" + "="*60 + "\n")

    @staticmethod
    def explain_prompts():
        """
        PROMPTS: Reusable prompt templates

        Prompts are pre-defined instructions the agent can use.
        Think of them as "recipes" - structured ways to approach tasks.
        """
        print("MCP CAPABILITY 3: PROMPTS 💬")
        print("="*60)
        print("Prompts are reusable templates for common tasks.\n")

        print("Example Prompts:")
        print("  • 'code_review'")
        print("    └─ Template: 'Review this code for bugs, security issues,")
        print("       and best practices. Provide specific suggestions.'")
        print("")
        print("  • 'summarize_document'")
        print("    └─ Template: 'Read this document and provide a concise")
        print("       summary with key points and action items.'")
        print("")
        print("  • 'generate_tests'")
        print("    └─ Template: 'Generate comprehensive unit tests for this")
        print("       code with edge cases and error handling.'")
        print("\n" + "="*60 + "\n")


# ============================================================================
# EXAMPLE 5: MCP vs Traditional Integration
# ============================================================================

def compare_mcp_vs_traditional():
    """
    Compares traditional API integration vs MCP integration.

    This demonstrates WHY MCP is powerful.
    """
    print("MCP vs TRADITIONAL INTEGRATION")
    print("="*60)

    print("\n❌ TRADITIONAL APPROACH (Without MCP):")
    print("-"*60)
    print("""
    # To add web search to your agent:
    import requests

    def search_web(query: str) -> str:
        # Custom integration code for Search API
        response = requests.get(f'https://api.search.com?q={query}')
        return response.json()['results']

    # To add database access:
    import psycopg2

    def query_db(sql: str) -> list:
        # Custom integration code for Database
        conn = psycopg2.connect('postgresql://...')
        cursor = conn.cursor()
        cursor.execute(sql)
        return cursor.fetchall()

    # To add code execution:
    import subprocess

    def run_code(code: str) -> str:
        # Custom integration code for Code Runner
        result = subprocess.run(['python', '-c', code], capture_output=True)
        return result.stdout.decode()

    # Problems:
    # 1. You write custom integration for EACH tool
    # 2. Each tool needs different authentication, error handling, etc.
    # 3. Not reusable across different AI applications
    # 4. Maintenance nightmare when APIs change
    """)

    print("\n✅ MCP APPROACH:")
    print("-"*60)
    print("""
    from pydantic_ai import Agent
    from pydantic_ai.mcp import MCPServerStdio

    # Connect to an MCP server that provides ALL these tools:
    mcp_server = MCPServerStdio('uv', args=['run', 'my-mcp-server'])

    # Create agent with ALL tools available automatically:
    agent = Agent('openai:gpt-4', toolsets=[mcp_server])

    # The agent now has access to:
    # ✓ Web search
    # ✓ Database access
    # ✓ Code execution
    # ✓ And ANY other tool the MCP server provides!

    # Benefits:
    # 1. ONE integration (MCP) works for ALL tools
    # 2. Standard protocol handles auth, errors, etc.
    # 3. MCP servers are reusable across applications
    # 4. Easy to swap or add new MCP servers
    """)

    print("="*60 + "\n")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

async def main():
    """
    Run all examples to understand MCP building blocks.
    """
    print("\n" + "="*60)
    print("MCP BUILDING BLOCKS - FUNDAMENTAL CONCEPTS")
    print("="*60 + "\n")

    # Example 1: Basic agent without MCP
    print("EXAMPLE 1: Agent Without MCP")
    print("-"*60)
    # Uncomment to run (requires OpenAI API key):
    # await basic_agent_without_mcp()
    print("(Commented out - requires API key)\n")

    # Example 2: Conceptual overview
    print("EXAMPLE 2: MCP Conceptual Overview")
    print("-"*60)
    await conceptual_mcp_agent()

    # Example 3: Understanding capabilities
    print("EXAMPLE 3: MCP Capabilities")
    print("-"*60)
    explainer = MCPCapabilitiesExplainer()
    explainer.explain_tools()
    explainer.explain_resources()
    explainer.explain_prompts()

    # Example 4: Comparison
    print("EXAMPLE 4: Why MCP?")
    print("-"*60)
    compare_mcp_vs_traditional()

    print("="*60)
    print("✅ You now understand the building blocks of MCP!")
    print("="*60)
    print("\nNext Steps:")
    print("→ Learn about MCP Clients (different transport types)")
    print("→ See real working examples with actual MCP servers")
    print("→ Build your own MCP-powered agents")
    print("="*60 + "\n")


if __name__ == '__main__':
    # Run all examples
    asyncio.run(main())
