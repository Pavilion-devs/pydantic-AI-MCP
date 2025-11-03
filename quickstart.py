"""
Quick Start Script - Test Your MCP Setup
=========================================

This script verifies your installation and shows a minimal working example.
Run this first to ensure everything is set up correctly!

Usage:
    python quickstart.py
"""

import asyncio
import os
import sys


def check_environment():
    """
    Check if the environment is properly configured.
    """
    print("\n" + "="*70)
    print("CHECKING ENVIRONMENT")
    print("="*70 + "\n")

    issues = []

    # Check Python version
    if sys.version_info < (3, 10):
        issues.append("❌ Python 3.10+ required")
        print(f"❌ Python version: {sys.version}")
    else:
        print(f"✅ Python version: {sys.version}")

    # Check required packages
    try:
        import pydantic_ai
        print(f"✅ pydantic-ai installed: {pydantic_ai.__version__}")
    except ImportError:
        issues.append("❌ pydantic-ai not installed")
        print("❌ pydantic-ai not installed")

    try:
        from fastmcp import FastMCP
        print("✅ fastmcp installed")
    except ImportError:
        issues.append("❌ fastmcp not installed")
        print("❌ fastmcp not installed")

    # Check API key
    api_key = os.getenv('OPENAI_API_KEY')
    if api_key and len(api_key) > 10:
        print(f"✅ OPENAI_API_KEY is set ({api_key[:8]}...)")
    else:
        issues.append("⚠️  OPENAI_API_KEY not set (needed for running agents)")
        print("⚠️  OPENAI_API_KEY not set (examples won't work)")

    print("\n" + "="*70)

    if issues:
        print("\n❌ ISSUES FOUND:")
        for issue in issues:
            print(f"  {issue}")
        print("\nTo fix:")
        print("  1. Install packages: pip install -r requirements.txt")
        print("  2. Set API key: export OPENAI_API_KEY='your-key'")
        print("="*70 + "\n")
        return False
    else:
        print("✅ ALL CHECKS PASSED!")
        print("="*70 + "\n")
        return True


async def minimal_example():
    """
    Demonstrate a minimal working MCP example.
    """
    print("\n" + "="*70)
    print("MINIMAL MCP EXAMPLE")
    print("="*70 + "\n")

    try:
        from fastmcp import FastMCP
        from pydantic_ai import Agent
        from pydantic_ai.toolsets.fastmcp import FastMCPToolset

        print("Creating MCP server with tools...")

        # Create server
        server = FastMCP('quickstart-server')

        # Add a simple tool
        @server.tool()
        async def greet(name: str) -> str:
            """Greet someone by name."""
            return f"Hello, {name}! Welcome to MCP with Pydantic AI! 👋"

        @server.tool()
        async def add(a: int, b: int) -> int:
            """Add two numbers."""
            return a + b

        @server.tool()
        async def multiply(a: int, b: int) -> int:
            """Multiply two numbers."""
            return a * b

        print("✅ Created server with 3 tools: greet, add, multiply\n")

        # Create toolset
        toolset = FastMCPToolset(server)

        # Test tools directly (without LLM)
        print("Testing tools directly:")
        result1 = await greet("Developer")
        print(f"  greet('Developer') = {result1}")

        result2 = await add(5, 3)
        print(f"  add(5, 3) = {result2}")

        result3 = await multiply(4, 7)
        print(f"  multiply(4, 7) = {result3}")

        print("\n✅ Tools working correctly!\n")

        # Check if we can create an agent
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key:
            print("Creating agent with tools...")
            agent = Agent(
                'openai:gpt-4',
                toolsets=[toolset],
                system_prompt='You are a helpful assistant with math and greeting tools.'
            )
            print("✅ Agent created successfully!")

            # Note: We don't actually run the agent to avoid API charges
            # But the setup is complete and ready to use!
            print("\n📝 Agent is ready! To use it:")
            print("   result = await agent.run('Calculate 25 + 17')")
            print("   result = await agent.run('Greet Alice')")

        else:
            print("⚠️  Skipping agent creation (no API key)")
            print("   Set OPENAI_API_KEY to test with an actual LLM")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure you've installed all dependencies:")
        print("  pip install -r requirements.txt")
        return False

    print("\n" + "="*70)
    print("✅ MINIMAL EXAMPLE COMPLETE!")
    print("="*70 + "\n")
    return True


def show_next_steps():
    """
    Show what to do next.
    """
    print("\n" + "="*70)
    print("NEXT STEPS")
    print("="*70 + "\n")

    print("🎓 Start learning:")
    print("   1. Read: 01-building-blocks/01-what-is-mcp.md")
    print("   2. Run:  python 01-building-blocks/basic_concepts.py")
    print("   3. Run:  python 02-mcp-clients/01_stdio_transport.py")
    print("   4. Run:  python examples/complete_example.py")
    print()

    print("📚 Documentation:")
    print("   - README.md - Full guide and reference")
    print("   - Each .py file has detailed comments")
    print()

    print("🔧 Common Commands:")
    print("   - Run any example: python path/to/example.py")
    print("   - List files: ls -R")
    print("   - Read markdown: cat 01-building-blocks/01-what-is-mcp.md")
    print()

    print("💡 Tips:")
    print("   - Start with the building blocks")
    print("   - Run each example to see it in action")
    print("   - Modify examples to experiment")
    print("   - Check README.md for detailed explanations")
    print()

    print("="*70 + "\n")


async def main():
    """
    Main quickstart function.
    """
    print("\n" + "="*70)
    print("MCP WITH PYDANTIC AI - QUICKSTART")
    print("="*70)
    print("\nThis script verifies your setup and shows a minimal example.")
    print("="*70)

    # Check environment
    env_ok = check_environment()

    if not env_ok:
        print("\n⚠️  Fix the issues above before continuing.\n")
        return

    # Run minimal example
    example_ok = await minimal_example()

    if example_ok:
        # Show next steps
        show_next_steps()

        print("="*70)
        print("🎉 SETUP COMPLETE!")
        print("="*70)
        print("\nYou're ready to start learning MCP with Pydantic AI!")
        print("Check out the learning paths in README.md")
        print("="*70 + "\n")


if __name__ == '__main__':
    asyncio.run(main())
