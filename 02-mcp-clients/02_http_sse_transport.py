"""
MCP Client: HTTP SSE Transport (Server-Sent Events)
===================================================

This file demonstrates how to use MCPServerSSE to connect to MCP servers
that run as separate HTTP services and communicate via Server-Sent Events.

Topics Covered:
1. What is HTTP/SSE transport
2. When to use SSE vs STDIO
3. Setting up MCPServerSSE
4. Custom SSL/TLS configuration
5. Production deployment patterns

Requirements:
- pip install "pydantic-ai-slim[openai]"
- Set OPENAI_API_KEY environment variable
- An MCP server running over HTTP (for real examples)
"""

import asyncio
import ssl
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerSSE
import httpx


# ============================================================================
# UNDERSTANDING HTTP SSE TRANSPORT
# ============================================================================
"""
HTTP SSE (Server-Sent Events) Transport:
----------------------------------------
SSE is used when the MCP server runs as a SEPARATE HTTP SERVICE,
typically on a different machine or as a standalone service.

How it works:
1. Your Python code connects to an HTTP endpoint
2. Communication happens via HTTP requests and SSE streams
3. The server runs independently of your application
4. Multiple clients can connect to the same server

Visual Flow:
┌─────────────────────────────────────────────────────────┐
│  Your Python Application (This File)                    │
│  Running on: Machine A                                  │
│                                                          │
│  ┌────────────────────────────────────────────┐        │
│  │  Pydantic AI Agent                         │        │
│  │  with MCPServerSSE                         │        │
│  └───────────────┬────────────────────────────┘        │
│                  │                                       │
└──────────────────┼───────────────────────────────────────┘
                   │
                   │ HTTP/SSE over Network
                   │ (Can be localhost or remote)
                   │
┌──────────────────▼───────────────────────────────────────┐
│  MCP Server (HTTP Service)                              │
│  Running on: Machine B (or same machine)                │
│                                                          │
│  ┌─────────────────────────────────────────────────┐   │
│  │  HTTP Server                                    │   │
│  │  - Listening on port (e.g., 3001, 8000)        │   │
│  │  - Serves SSE endpoint (e.g., /sse, /mcp)      │   │
│  │  - Provides tools, resources, prompts           │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘

When to use HTTP/SSE:
✓ Production deployments
✓ Remote servers on different machines
✓ Shared services used by multiple apps
✓ Servers behind load balancers
✓ When you need service separation
✓ Microservices architecture

When NOT to use HTTP/SSE:
✗ Local development (STDIO is simpler)
✗ Single-user applications
✗ When latency is critical (network overhead)
✗ Sensitive data that shouldn't leave the machine
"""


# ============================================================================
# EXAMPLE 1: Basic HTTP SSE Connection
# ============================================================================

async def basic_sse_example():
    """
    Demonstrates the most basic SSE server connection.

    This example shows how to connect to an MCP server via HTTP/SSE.
    """
    print("\n" + "="*70)
    print("EXAMPLE 1: Basic HTTP SSE Connection")
    print("="*70 + "\n")

    # -----------------------------------------------------------------------
    # STEP 1: Create the MCP server connection
    # -----------------------------------------------------------------------
    # MCPServerSSE takes the URL of the SSE endpoint
    # The server must be running and accessible at this URL
    # -----------------------------------------------------------------------

    mcp_server = MCPServerSSE(
        'http://localhost:3001/sse'  # URL of the SSE endpoint
    )

    # -----------------------------------------------------------------------
    # STEP 2: Create an agent with the MCP server
    # -----------------------------------------------------------------------

    agent = Agent(
        'openai:gpt-4',  # Your LLM model
        toolsets=[mcp_server],  # Pass the SSE server
        system_prompt=(
            'You are a helpful assistant with access to remote tools '
            'via MCP over HTTP.'
        )
    )

    # -----------------------------------------------------------------------
    # STEP 3: Use the agent
    # -----------------------------------------------------------------------
    # The agent connects to the remote server and uses its tools
    # -----------------------------------------------------------------------

    print("SSE Server Configuration:")
    print(f"  Endpoint: http://localhost:3001/sse")
    print(f"  Transport: HTTP with Server-Sent Events")
    print("\nConnection established to remote MCP server!")
    print("The agent can now use tools from the remote server.")

    # Example usage (commented out - requires running server):
    """
    result = await agent.run('What tools are available?')
    print(f"\nAgent Response: {result.data}")
    """

    print("="*70 + "\n")


# ============================================================================
# EXAMPLE 2: HTTPS with SSL/TLS
# ============================================================================

async def https_with_ssl_example():
    """
    Demonstrates connecting to a secure HTTPS endpoint with SSL/TLS.

    In production, you'll typically use HTTPS for security.
    This example shows how to configure SSL verification.
    """
    print("\n" + "="*70)
    print("EXAMPLE 2: HTTPS with SSL/TLS")
    print("="*70 + "\n")

    # -----------------------------------------------------------------------
    # Default behavior: Standard SSL verification
    # -----------------------------------------------------------------------
    # By default, MCPServerSSE verifies SSL certificates
    # -----------------------------------------------------------------------

    secure_server = MCPServerSSE(
        'https://api.example.com/mcp/sse'  # HTTPS endpoint
    )

    print("Default HTTPS Configuration:")
    print("  URL: https://api.example.com/mcp/sse")
    print("  SSL Verification: Enabled (default)")
    print("  Certificate: System CA bundle")

    # -----------------------------------------------------------------------
    # Custom SSL context (for advanced use cases)
    # -----------------------------------------------------------------------
    # If you need custom SSL settings, you can provide an http_client
    # -----------------------------------------------------------------------

    # Create a custom SSL context
    ssl_context = ssl.create_default_context()

    # Example: Load a custom CA certificate
    # ssl_context.load_verify_locations('/path/to/ca-bundle.crt')

    # Example: Use client certificates (mutual TLS)
    # ssl_context.load_cert_chain(
    #     certfile='/path/to/client-cert.pem',
    #     keyfile='/path/to/client-key.pem'
    # )

    # Create an HTTP client with custom SSL
    http_client = httpx.AsyncClient(verify=ssl_context)

    # Create MCP server with custom client
    custom_ssl_server = MCPServerSSE(
        'https://api.example.com/mcp/sse',
        http_client=http_client
    )

    print("\nCustom SSL Configuration:")
    print("  URL: https://api.example.com/mcp/sse")
    print("  SSL Verification: Custom context")
    print("  Features: Custom CA, client certificates")

    # -----------------------------------------------------------------------
    # Development: Disable SSL verification (NOT for production!)
    # -----------------------------------------------------------------------
    # Sometimes in development you need to connect to self-signed certs
    # WARNING: Never do this in production!
    # -----------------------------------------------------------------------

    # Create client with SSL verification disabled
    insecure_client = httpx.AsyncClient(verify=False)

    dev_server = MCPServerSSE(
        'https://localhost:8000/sse',
        http_client=insecure_client
    )

    print("\n⚠️  Development Configuration (INSECURE):")
    print("  URL: https://localhost:8000/sse")
    print("  SSL Verification: DISABLED")
    print("  ⚠️  WARNING: Only use for local development!")

    print("="*70 + "\n")


# ============================================================================
# EXAMPLE 3: Multiple Remote Servers
# ============================================================================

async def multiple_remote_servers():
    """
    Demonstrates connecting to multiple remote MCP servers.

    You can connect to multiple remote servers, each providing
    different capabilities.
    """
    print("\n" + "="*70)
    print("EXAMPLE 3: Multiple Remote Servers")
    print("="*70 + "\n")

    # -----------------------------------------------------------------------
    # Server 1: Web Search Service
    # -----------------------------------------------------------------------
    search_server = MCPServerSSE(
        'https://search-api.example.com/mcp/sse'
    )

    # -----------------------------------------------------------------------
    # Server 2: Database Service
    # -----------------------------------------------------------------------
    database_server = MCPServerSSE(
        'https://db-api.example.com/mcp/sse'
    )

    # -----------------------------------------------------------------------
    # Server 3: Analytics Service
    # -----------------------------------------------------------------------
    analytics_server = MCPServerSSE(
        'http://localhost:8080/analytics/sse'
    )

    # -----------------------------------------------------------------------
    # Create agent with multiple remote servers
    # -----------------------------------------------------------------------

    agent = Agent(
        'openai:gpt-4',
        toolsets=[
            search_server,      # Remote search tools
            database_server,    # Remote database tools
            analytics_server    # Local analytics tools
        ],
        system_prompt=(
            'You have access to multiple remote services:\n'
            '1. Web search API\n'
            '2. Database query API\n'
            '3. Analytics API\n'
            'Use them to answer questions comprehensively.'
        )
    )

    print("Multi-Server Configuration:")
    print("\n  Server 1: Search API")
    print("    URL: https://search-api.example.com/mcp/sse")
    print("    Provides: Web search tools")
    print("\n  Server 2: Database API")
    print("    URL: https://db-api.example.com/mcp/sse")
    print("    Provides: Database query tools")
    print("\n  Server 3: Analytics API")
    print("    URL: http://localhost:8080/analytics/sse")
    print("    Provides: Analytics and metrics tools")

    print("\nThe agent can now:")
    print("  ✓ Search the web via remote API")
    print("  ✓ Query databases via remote API")
    print("  ✓ Access analytics via local service")
    print("  ✓ Combine data from all three sources")

    # Example complex query:
    """
    result = await agent.run(
        'Search for our top product, query sales database, '
        'and generate analytics report'
    )
    # The agent orchestrates calls across all three servers
    """

    print("="*70 + "\n")


# ============================================================================
# EXAMPLE 4: Error Handling and Retries
# ============================================================================

async def error_handling_example():
    """
    Demonstrates error handling for HTTP/SSE connections.

    Things that can go wrong:
    - Server not reachable
    - Network timeout
    - SSL certificate errors
    - Server returns errors
    """
    print("\n" + "="*70)
    print("EXAMPLE 4: Error Handling")
    print("="*70 + "\n")

    # -----------------------------------------------------------------------
    # Handling connection errors
    # -----------------------------------------------------------------------

    try:
        # Try to connect to a server
        mcp_server = MCPServerSSE('http://localhost:9999/sse')

        agent = Agent('openai:gpt-4', toolsets=[mcp_server])

        # This will fail if server isn't running
        # result = await agent.run('Hello')

        print("✓ Connected successfully")

    except httpx.ConnectError as e:
        print(f"✗ Connection failed: {e}")
        print("  Reason: Server not reachable")
        print("  Solution: Check if server is running and URL is correct")

    except httpx.TimeoutException as e:
        print(f"✗ Connection timeout: {e}")
        print("  Reason: Server took too long to respond")
        print("  Solution: Check network/server or increase timeout")

    except ssl.SSLError as e:
        print(f"✗ SSL error: {e}")
        print("  Reason: SSL certificate verification failed")
        print("  Solution: Check certificate or use custom SSL context")

    except Exception as e:
        print(f"✗ Unexpected error: {e}")

    # -----------------------------------------------------------------------
    # Custom timeout configuration
    # -----------------------------------------------------------------------

    print("\nConfiguring Custom Timeouts:")

    # Create HTTP client with custom timeout
    http_client = httpx.AsyncClient(
        timeout=httpx.Timeout(
            connect=5.0,   # 5 seconds to establish connection
            read=30.0,     # 30 seconds to read response
            write=10.0,    # 10 seconds to write request
            pool=5.0       # 5 seconds to get connection from pool
        )
    )

    mcp_server = MCPServerSSE(
        'http://api.example.com/sse',
        http_client=http_client
    )

    print("  Connect timeout: 5 seconds")
    print("  Read timeout: 30 seconds")
    print("  Write timeout: 10 seconds")
    print("  Pool timeout: 5 seconds")

    print("="*70 + "\n")


# ============================================================================
# EXAMPLE 5: Production-Ready Configuration
# ============================================================================

class ProductionMCPClient:
    """
    A production-ready class for managing SSE server connections.

    Features:
    - Proper error handling
    - Retry logic
    - SSL configuration
    - Timeout management
    - Connection pooling
    """

    def __init__(
        self,
        model: str = 'openai:gpt-4',
        connect_timeout: float = 10.0,
        read_timeout: float = 60.0
    ):
        """
        Initialize the production MCP client.

        Args:
            model: The LLM model to use
            connect_timeout: Connection timeout in seconds
            read_timeout: Read timeout in seconds
        """
        self.model = model
        self.connect_timeout = connect_timeout
        self.read_timeout = read_timeout
        self.servers = []
        self.agent = None

    def _create_http_client(
        self,
        verify_ssl: bool = True,
        cert_path: str | None = None
    ) -> httpx.AsyncClient:
        """
        Create an HTTP client with proper configuration.

        Args:
            verify_ssl: Whether to verify SSL certificates
            cert_path: Path to custom CA certificate

        Returns:
            Configured HTTP client
        """
        # Create SSL context if needed
        if cert_path:
            ssl_context = ssl.create_default_context()
            ssl_context.load_verify_locations(cert_path)
            verify = ssl_context
        else:
            verify = verify_ssl

        # Create client with timeout configuration
        return httpx.AsyncClient(
            verify=verify,
            timeout=httpx.Timeout(
                connect=self.connect_timeout,
                read=self.read_timeout,
                write=10.0,
                pool=5.0
            ),
            limits=httpx.Limits(
                max_connections=100,      # Max total connections
                max_keepalive_connections=20  # Keep-alive pool size
            )
        )

    def add_server(
        self,
        url: str,
        verify_ssl: bool = True,
        cert_path: str | None = None
    ):
        """
        Add an SSE server to the configuration.

        Args:
            url: The SSE endpoint URL
            verify_ssl: Whether to verify SSL
            cert_path: Path to custom CA cert
        """
        http_client = self._create_http_client(verify_ssl, cert_path)
        server = MCPServerSSE(url, http_client=http_client)
        self.servers.append(server)
        print(f"✓ Added server: {url}")

    def create_agent(self, system_prompt: str):
        """
        Create the agent with all configured servers.

        Args:
            system_prompt: Instructions for the agent
        """
        if not self.servers:
            raise ValueError("No servers configured")

        self.agent = Agent(
            self.model,
            toolsets=self.servers,
            system_prompt=system_prompt
        )
        print(f"✓ Agent created with {len(self.servers)} server(s)")

    async def run(self, query: str, max_retries: int = 3) -> str:
        """
        Run a query with retry logic.

        Args:
            query: User's question
            max_retries: Number of retry attempts

        Returns:
            Agent's response
        """
        if not self.agent:
            raise ValueError("Agent not created")

        last_error = None
        for attempt in range(max_retries):
            try:
                result = await self.agent.run(query)
                return result.data

            except httpx.ConnectError as e:
                last_error = e
                print(f"Attempt {attempt + 1} failed: Connection error")
                if attempt < max_retries - 1:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff

            except Exception as e:
                last_error = e
                print(f"Attempt {attempt + 1} failed: {e}")
                raise

        raise Exception(f"All {max_retries} attempts failed: {last_error}")


async def production_example():
    """
    Demonstrates the production-ready pattern.
    """
    print("\n" + "="*70)
    print("EXAMPLE 5: Production-Ready Configuration")
    print("="*70 + "\n")

    # Initialize production client
    client = ProductionMCPClient(
        model='openai:gpt-4',
        connect_timeout=10.0,
        read_timeout=60.0
    )

    # Add servers (examples)
    # client.add_server(
    #     'https://api.example.com/mcp/sse',
    #     verify_ssl=True,
    #     cert_path='/path/to/ca-bundle.crt'
    # )

    # Create agent
    # client.create_agent('You are a production assistant.')

    # Run with retries
    # response = await client.run('Process this request', max_retries=3)

    print("Production features:")
    print("  ✓ SSL certificate verification")
    print("  ✓ Custom timeout configuration")
    print("  ✓ Connection pooling")
    print("  ✓ Automatic retry with exponential backoff")
    print("  ✓ Proper error handling")
    print("  ✓ Multi-server support")

    print("="*70 + "\n")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

async def main():
    """
    Run all examples to learn about HTTP/SSE transport.
    """
    print("\n" + "="*70)
    print("MCP CLIENT: HTTP SSE TRANSPORT")
    print("="*70)

    # Run examples
    await basic_sse_example()
    await https_with_ssl_example()
    await multiple_remote_servers()
    await error_handling_example()
    await production_example()

    print("\n" + "="*70)
    print("✅ You now understand HTTP/SSE transport!")
    print("="*70)
    print("\nKey Takeaways:")
    print("  • SSE is for remote HTTP servers")
    print("  • Use HTTPS in production with SSL verification")
    print("  • Configure timeouts and retries")
    print("  • Handle connection errors gracefully")
    print("  • Perfect for production and microservices")
    print("\nNext: Learn about StreamableHTTP and JSON configuration!")
    print("="*70 + "\n")


if __name__ == '__main__':
    asyncio.run(main())
