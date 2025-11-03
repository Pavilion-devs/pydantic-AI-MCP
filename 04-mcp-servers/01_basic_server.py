"""
Building MCP Servers: Basic Server with Tools
==============================================

This file demonstrates how to build your own MCP server using FastMCP.
Your server can provide tools, resources, and prompts to any MCP client.

Topics Covered:
1. Creating a basic MCP server
2. Defining tools with @server.tool()
3. Type annotations and documentation
4. Running the server
5. Testing your server

Requirements:
- pip install "pydantic-ai-slim[fastmcp,openai]"
- Set OPENAI_API_KEY environment variable
"""

import asyncio
from datetime import datetime
from fastmcp import FastMCP


# ============================================================================
# UNDERSTANDING MCP SERVERS
# ============================================================================
"""
What is an MCP Server?
----------------------
An MCP server is a program that provides capabilities (tools, resources, prompts)
to MCP clients (like Pydantic AI agents, Claude Desktop, etc.).

Server Flow:
┌─────────────────────────────────────────────────────────┐
│  Your MCP Server (This File)                            │
│                                                          │
│  ┌─────────────────────────────────────────┐           │
│  │  FastMCP Server                         │           │
│  │  - Exposes tools                        │           │
│  │  - Exposes resources (optional)         │           │
│  │  - Exposes prompts (optional)           │           │
│  └──────────────────┬──────────────────────┘           │
│                     │                                    │
│                     │ Uses your functions                │
│                     │                                    │
│  ┌──────────────────▼──────────────────────┐           │
│  │  Your Business Logic                    │           │
│  │  - Database queries                     │           │
│  │  - API calls                            │           │
│  │  - File operations                      │           │
│  │  - Computations                         │           │
│  └─────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────┘
                     ▲
                     │ MCP Protocol
                     │
         ┌───────────┴────────────┐
         │  MCP Client            │
         │  (Pydantic AI Agent,   │
         │   Claude Desktop, etc) │
         └────────────────────────┘

Why Build a Server?
✓ Share tools across multiple applications
✓ Provide specialized capabilities
✓ Create reusable service interfaces
✓ Enable AI agents to access your systems
"""


# ============================================================================
# EXAMPLE 1: Minimal MCP Server
# ============================================================================

# Create the server
# The name is used for identification
server = FastMCP("basic-calculator")


@server.tool()
async def add(a: float, b: float) -> float:
    """
    Add two numbers together.

    This is a minimal tool example. The docstring becomes the tool description
    that the LLM sees, so make it clear and informative!

    Args:
        a: First number
        b: Second number

    Returns:
        The sum of a and b
    """
    # The actual implementation
    return a + b


@server.tool()
async def subtract(a: float, b: float) -> float:
    """
    Subtract b from a.

    Args:
        a: Number to subtract from
        b: Number to subtract

    Returns:
        The difference (a - b)
    """
    return a - b


# -----------------------------------------------------------------------
# Understanding tool definitions:
# -----------------------------------------------------------------------
"""
Key Components of a Tool:

1. Decorator: @server.tool()
   - Registers the function as an MCP tool
   - Makes it available to clients

2. Function Signature: async def tool_name(args) -> return_type
   - Must be async (use 'async def')
   - Arguments define what the LLM can pass
   - Return type tells LLM what to expect

3. Type Annotations: a: float, b: float -> float
   - Required! MCP uses these to generate tool schema
   - LLM sees these types and uses them correctly
   - Helps with validation

4. Docstring: The first string in the function
   - Becomes the tool description for the LLM
   - Should explain what the tool does
   - Document args and return value
   - Clear docstrings = better LLM usage!

5. Implementation: The actual code
   - Can do anything: DB queries, API calls, computations
   - Should handle errors gracefully
   - Return value must match return type annotation
"""


# ============================================================================
# EXAMPLE 2: Server with Multiple Tool Categories
# ============================================================================

# Create a more complete server
math_server = FastMCP("math-tools")


# --- Basic Math Tools ---

@math_server.tool()
async def multiply(a: float, b: float) -> float:
    """
    Multiply two numbers.

    Args:
        a: First number
        b: Second number

    Returns:
        The product of a and b
    """
    return a * b


@math_server.tool()
async def divide(a: float, b: float) -> float:
    """
    Divide a by b.

    Args:
        a: Numerator
        b: Denominator (must not be zero)

    Returns:
        The quotient a / b

    Raises:
        ValueError: If b is zero
    """
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


@math_server.tool()
async def power(base: float, exponent: float) -> float:
    """
    Raise base to the power of exponent.

    Args:
        base: The base number
        exponent: The exponent

    Returns:
        base raised to the power of exponent
    """
    return base ** exponent


# --- Advanced Math Tools ---

@math_server.tool()
async def factorial(n: int) -> int:
    """
    Calculate factorial of n (n!).

    Args:
        n: A non-negative integer

    Returns:
        The factorial of n

    Raises:
        ValueError: If n is negative
    """
    if n < 0:
        raise ValueError("Factorial not defined for negative numbers")
    if n == 0 or n == 1:
        return 1

    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


@math_server.tool()
async def is_prime(n: int) -> bool:
    """
    Check if a number is prime.

    Args:
        n: Integer to check

    Returns:
        True if n is prime, False otherwise
    """
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False

    # Check odd divisors up to sqrt(n)
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True


# ============================================================================
# EXAMPLE 3: Tools with Complex Types
# ============================================================================

# Create a server with structured data
data_server = FastMCP("data-tools")


@data_server.tool()
async def sum_list(numbers: list[float]) -> float:
    """
    Calculate the sum of a list of numbers.

    Args:
        numbers: List of numbers to sum

    Returns:
        The sum of all numbers in the list
    """
    return sum(numbers)


@data_server.tool()
async def average(numbers: list[float]) -> float:
    """
    Calculate the average of a list of numbers.

    Args:
        numbers: List of numbers (must not be empty)

    Returns:
        The arithmetic mean of the numbers

    Raises:
        ValueError: If the list is empty
    """
    if not numbers:
        raise ValueError("Cannot calculate average of empty list")
    return sum(numbers) / len(numbers)


@data_server.tool()
async def statistics(numbers: list[float]) -> dict[str, float]:
    """
    Calculate statistics for a list of numbers.

    Args:
        numbers: List of numbers

    Returns:
        Dictionary containing min, max, mean, and count
    """
    if not numbers:
        return {"min": 0, "max": 0, "mean": 0, "count": 0}

    return {
        "min": min(numbers),
        "max": max(numbers),
        "mean": sum(numbers) / len(numbers),
        "count": len(numbers)
    }


@data_server.tool()
async def filter_above_threshold(
    numbers: list[float],
    threshold: float
) -> list[float]:
    """
    Filter numbers above a threshold.

    Args:
        numbers: List of numbers to filter
        threshold: Minimum value (exclusive)

    Returns:
        List containing only numbers greater than threshold
    """
    return [n for n in numbers if n > threshold]


# ============================================================================
# EXAMPLE 4: Tools with String Processing
# ============================================================================

text_server = FastMCP("text-tools")


@text_server.tool()
async def count_words(text: str) -> int:
    """
    Count the number of words in text.

    Args:
        text: The text to analyze

    Returns:
        Number of words in the text
    """
    return len(text.split())


@text_server.tool()
async def reverse_text(text: str) -> str:
    """
    Reverse the given text.

    Args:
        text: Text to reverse

    Returns:
        The reversed text
    """
    return text[::-1]


@text_server.tool()
async def to_title_case(text: str) -> str:
    """
    Convert text to title case.

    Args:
        text: Text to convert

    Returns:
        Text in title case (first letter of each word capitalized)
    """
    return text.title()


@text_server.tool()
async def find_and_replace(
    text: str,
    find: str,
    replace: str
) -> str:
    """
    Find and replace all occurrences in text.

    Args:
        text: The text to search in
        find: The substring to find
        replace: The substring to replace with

    Returns:
        Text with all occurrences replaced
    """
    return text.replace(find, replace)


# ============================================================================
# EXAMPLE 5: Tools with Side Effects (APIs, Files, etc.)
# ============================================================================

utility_server = FastMCP("utility-tools")


@utility_server.tool()
async def get_current_time() -> str:
    """
    Get the current date and time.

    Returns:
        Current timestamp in ISO format
    """
    return datetime.now().isoformat()


@utility_server.tool()
async def format_timestamp(timestamp: str, format_str: str) -> str:
    """
    Format a timestamp string.

    Args:
        timestamp: ISO format timestamp
        format_str: Python datetime format string (e.g., "%Y-%m-%d")

    Returns:
        Formatted timestamp string
    """
    dt = datetime.fromisoformat(timestamp)
    return dt.strftime(format_str)


@utility_server.tool()
async def sleep_seconds(seconds: int) -> str:
    """
    Sleep for a specified number of seconds.

    Useful for testing async behavior or adding delays.

    Args:
        seconds: Number of seconds to sleep (max 10)

    Returns:
        Confirmation message

    Raises:
        ValueError: If seconds > 10
    """
    if seconds > 10:
        raise ValueError("Maximum sleep time is 10 seconds")

    await asyncio.sleep(seconds)
    return f"Slept for {seconds} seconds"


# ============================================================================
# RUNNING THE SERVER
# ============================================================================

async def demo_server_usage():
    """
    Demonstrates how to use the server locally for testing.
    """
    print("\n" + "="*70)
    print("TESTING MCP SERVER LOCALLY")
    print("="*70 + "\n")

    # You can test tools directly
    result1 = await add(5, 3)
    print(f"add(5, 3) = {result1}")

    result2 = await multiply(4, 7)
    print(f"multiply(4, 7) = {result2}")

    result3 = await is_prime(17)
    print(f"is_prime(17) = {result3}")

    result4 = await statistics([1, 2, 3, 4, 5])
    print(f"statistics([1,2,3,4,5]) = {result4}")

    print("\n" + "="*70)
    print("SERVER INFO")
    print("="*70 + "\n")

    print(f"Server Name: {server.name}")
    print(f"Tools Available: add, subtract")
    print("\nTo use this server:")
    print("  1. Run this file: python 01_basic_server.py")
    print("  2. Connect with MCPServerStdio or FastMCPToolset")
    print("  3. The agent can call your tools!")

    print("="*70 + "\n")


async def main():
    """
    Main function demonstrating server concepts.
    """
    print("\n" + "="*70)
    print("BUILDING MCP SERVERS: BASIC SERVER WITH TOOLS")
    print("="*70)

    await demo_server_usage()

    print("\n" + "="*70)
    print("✅ You now understand basic MCP server creation!")
    print("="*70)
    print("\nKey Takeaways:")
    print("  • Use FastMCP('name') to create a server")
    print("  • Use @server.tool() to define tools")
    print("  • Functions must be async")
    print("  • Type annotations are required")
    print("  • Docstrings become tool descriptions")
    print("  • Handle errors gracefully")
    print("\nNext: Learn about resources and prompts!")
    print("="*70 + "\n")


# ============================================================================
# SERVER ENTRY POINT
# ============================================================================

if __name__ == '__main__':
    # For testing tools
    asyncio.run(main())

    # To run as an actual MCP server, uncomment:
    # server.run()
    # This starts the server and listens for MCP client connections
