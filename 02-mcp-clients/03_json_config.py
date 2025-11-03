"""
MCP Client: JSON Configuration
==============================

This file demonstrates how to configure MCP servers using JSON configuration
files, which is the standard MCP configuration format used by many tools.

Topics Covered:
1. MCP JSON configuration format
2. Loading servers from JSON files
3. Multi-server configuration
4. Environment variable substitution
5. Configuration best practices

Requirements:
- pip install "pydantic-ai-slim[openai]"
- Set OPENAI_API_KEY environment variable
"""

import asyncio
import json
import os
from pathlib import Path
from pydantic_ai import Agent
from pydantic_ai.mcp import load_mcp_servers


# ============================================================================
# UNDERSTANDING JSON CONFIGURATION
# ============================================================================
"""
JSON Configuration Format:
--------------------------
MCP uses a standard JSON format to configure multiple servers.
This format is compatible with Claude Desktop, Cline, and other MCP clients.

Standard Structure:
{
  "mcpServers": {
    "server-name": {
      "command": "executable",
      "args": ["arg1", "arg2"],
      "env": {
        "VAR_NAME": "value"
      }
    }
  }
}

Benefits of JSON Configuration:
✓ Share configurations across tools
✓ Version control your MCP setup
✓ Easy to maintain multiple servers
✓ Standard format everyone understands
✓ Environment-specific configs (dev, prod)

Supported in:
• Claude Desktop
• Cline VS Code extension
• Pydantic AI (via load_mcp_servers)
• Other MCP-compatible tools
"""


# ============================================================================
# EXAMPLE 1: Basic JSON Configuration
# ============================================================================

def create_basic_config():
    """
    Creates a basic MCP configuration file.

    This demonstrates the simplest possible JSON config with one server.
    """
    print("\n" + "="*70)
    print("EXAMPLE 1: Basic JSON Configuration")
    print("="*70 + "\n")

    # -----------------------------------------------------------------------
    # Define the configuration
    # -----------------------------------------------------------------------
    # This is a minimal config with one MCP server
    # -----------------------------------------------------------------------

    config = {
        "mcpServers": {
            # Server name (can be anything descriptive)
            "python-server": {
                # Command to run
                "command": "uv",
                # Arguments for the command
                "args": [
                    "run",
                    "mcp-run-python",
                    "stdio"
                ]
            }
        }
    }

    # -----------------------------------------------------------------------
    # Save to file
    # -----------------------------------------------------------------------

    config_path = Path("mcp_config_basic.json")
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)

    print(f"✓ Created configuration file: {config_path}")
    print(f"\nConfiguration content:")
    print(json.dumps(config, indent=2))

    # -----------------------------------------------------------------------
    # Load and use the configuration
    # -----------------------------------------------------------------------

    # load_mcp_servers reads the JSON file and creates MCPServer instances
    servers = load_mcp_servers(config_path)

    print(f"\n✓ Loaded {len(servers)} server(s) from configuration")
    print(f"  Server names: {list(servers.keys())}")

    # You can now use these servers with an agent
    # agent = Agent('openai:gpt-4', toolsets=list(servers.values()))

    print("="*70 + "\n")
    return config_path


# ============================================================================
# EXAMPLE 2: Multi-Server Configuration
# ============================================================================

def create_multi_server_config():
    """
    Creates a configuration with multiple MCP servers.

    This shows how to configure different types of servers together.
    """
    print("\n" + "="*70)
    print("EXAMPLE 2: Multi-Server Configuration")
    print("="*70 + "\n")

    # -----------------------------------------------------------------------
    # Configuration with multiple servers
    # -----------------------------------------------------------------------

    config = {
        "mcpServers": {
            # Server 1: Web Search
            "brave-search": {
                "command": "npx",
                "args": [
                    "-y",
                    "@modelcontextprotocol/server-brave-search"
                ],
                "env": {
                    "BRAVE_API_KEY": "your-api-key-here"
                }
            },

            # Server 2: File System
            "filesystem": {
                "command": "npx",
                "args": [
                    "-y",
                    "@modelcontextprotocol/server-filesystem",
                    "/tmp"  # Directory to allow access to
                ]
            },

            # Server 3: GitHub
            "github": {
                "command": "npx",
                "args": [
                    "-y",
                    "@modelcontextprotocol/server-github"
                ],
                "env": {
                    "GITHUB_TOKEN": "your-github-token"
                }
            },

            # Server 4: Custom Python Server
            "custom-tools": {
                "command": "uv",
                "args": [
                    "run",
                    "--directory",
                    "/path/to/your/server",
                    "-m",
                    "your_mcp_server"
                ]
            }
        }
    }

    # -----------------------------------------------------------------------
    # Save configuration
    # -----------------------------------------------------------------------

    config_path = Path("mcp_config_multi.json")
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)

    print(f"✓ Created multi-server configuration: {config_path}")
    print(f"\nServers configured:")
    for server_name in config["mcpServers"].keys():
        print(f"  • {server_name}")

    # -----------------------------------------------------------------------
    # Load servers
    # -----------------------------------------------------------------------

    servers = load_mcp_servers(config_path)

    print(f"\n✓ Loaded {len(servers)} servers")
    print("\nAgent capabilities:")
    print("  ✓ Search the web (Brave)")
    print("  ✓ Access file system")
    print("  ✓ Interact with GitHub")
    print("  ✓ Use custom tools")

    # Create agent with all servers
    # agent = Agent(
    #     'openai:gpt-4',
    #     toolsets=list(servers.values()),
    #     system_prompt='You have access to web search, files, GitHub, and custom tools.'
    # )

    print("="*70 + "\n")
    return config_path


# ============================================================================
# EXAMPLE 3: Environment Variable Substitution
# ============================================================================

def create_config_with_env_vars():
    """
    Creates a configuration that uses environment variables.

    This demonstrates how to keep secrets out of config files.
    """
    print("\n" + "="*70)
    print("EXAMPLE 3: Environment Variables")
    print("="*70 + "\n")

    # -----------------------------------------------------------------------
    # First, set environment variables (in real apps, use .env files)
    # -----------------------------------------------------------------------

    # Example environment variables (normally set outside the code)
    os.environ['BRAVE_API_KEY'] = 'your-brave-key-here'
    os.environ['GITHUB_TOKEN'] = 'your-github-token-here'
    os.environ['CUSTOM_SERVER_PATH'] = '/path/to/server'

    # -----------------------------------------------------------------------
    # Configuration referencing environment variables
    # -----------------------------------------------------------------------
    # Note: MCP config format doesn't support ${VAR} syntax directly,
    # so we need to substitute values when creating the config
    # -----------------------------------------------------------------------

    config = {
        "mcpServers": {
            "brave-search": {
                "command": "npx",
                "args": ["-y", "@modelcontextprotocol/server-brave-search"],
                "env": {
                    # Get value from environment
                    "BRAVE_API_KEY": os.getenv("BRAVE_API_KEY", "")
                }
            },
            "github": {
                "command": "npx",
                "args": ["-y", "@modelcontextprotocol/server-github"],
                "env": {
                    "GITHUB_TOKEN": os.getenv("GITHUB_TOKEN", "")
                }
            },
            "custom-server": {
                "command": "uv",
                "args": [
                    "run",
                    "--directory",
                    os.getenv("CUSTOM_SERVER_PATH", "."),
                    "-m",
                    "server"
                ]
            }
        }
    }

    # -----------------------------------------------------------------------
    # Save configuration
    # -----------------------------------------------------------------------

    config_path = Path("mcp_config_env.json")
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)

    print(f"✓ Created configuration with env vars: {config_path}")
    print("\n🔒 Security Best Practices:")
    print("  • Never commit API keys to version control")
    print("  • Use environment variables for secrets")
    print("  • Use .env files for local development")
    print("  • Use secret managers in production")
    print("\nConfiguration uses these environment variables:")
    print("  • BRAVE_API_KEY")
    print("  • GITHUB_TOKEN")
    print("  • CUSTOM_SERVER_PATH")

    print("="*70 + "\n")
    return config_path


# ============================================================================
# EXAMPLE 4: Environment-Specific Configurations
# ============================================================================

def create_environment_configs():
    """
    Creates separate configurations for different environments.

    This shows how to organize configs for dev, staging, and production.
    """
    print("\n" + "="*70)
    print("EXAMPLE 4: Environment-Specific Configs")
    print("="*70 + "\n")

    # -----------------------------------------------------------------------
    # Development Configuration
    # -----------------------------------------------------------------------
    # Use local servers, relaxed security, verbose logging
    # -----------------------------------------------------------------------

    dev_config = {
        "mcpServers": {
            "local-dev-server": {
                "command": "uv",
                "args": [
                    "run",
                    "--directory",
                    "./dev-server",
                    "-m",
                    "server",
                    "--debug"  # Debug mode for development
                ]
            },
            "mock-api": {
                "command": "python",
                "args": ["./mocks/api_server.py"]
            }
        }
    }

    # -----------------------------------------------------------------------
    # Staging Configuration
    # -----------------------------------------------------------------------
    # Use staging services, moderate security
    # -----------------------------------------------------------------------

    staging_config = {
        "mcpServers": {
            "staging-api": {
                "command": "npx",
                "args": ["-y", "staging-mcp-server"],
                "env": {
                    "API_URL": "https://staging-api.example.com",
                    "API_KEY": os.getenv("STAGING_API_KEY", "")
                }
            }
        }
    }

    # -----------------------------------------------------------------------
    # Production Configuration
    # -----------------------------------------------------------------------
    # Use production services, full security, monitoring
    # -----------------------------------------------------------------------

    prod_config = {
        "mcpServers": {
            "prod-api": {
                "command": "npx",
                "args": ["-y", "production-mcp-server"],
                "env": {
                    "API_URL": "https://api.example.com",
                    "API_KEY": os.getenv("PROD_API_KEY", ""),
                    "ENABLE_MONITORING": "true",
                    "LOG_LEVEL": "error"
                }
            }
        }
    }

    # -----------------------------------------------------------------------
    # Save all configurations
    # -----------------------------------------------------------------------

    for env_name, config in [
        ("development", dev_config),
        ("staging", staging_config),
        ("production", prod_config)
    ]:
        path = Path(f"mcp_config_{env_name}.json")
        with open(path, 'w') as f:
            json.dump(config, f, indent=2)
        print(f"✓ Created {env_name} config: {path}")

    # -----------------------------------------------------------------------
    # Usage pattern
    # -----------------------------------------------------------------------

    print("\nUsage pattern:")
    print("""
    # In your application, load based on environment
    import os
    from pathlib import Path
    from pydantic_ai.mcp import load_mcp_servers

    # Get environment from ENV variable
    env = os.getenv('APP_ENV', 'development')
    config_path = Path(f'mcp_config_{env}.json')

    # Load appropriate configuration
    servers = load_mcp_servers(config_path)

    # Create agent with environment-specific servers
    agent = Agent('openai:gpt-4', toolsets=list(servers.values()))
    """)

    print("="*70 + "\n")


# ============================================================================
# EXAMPLE 5: Production-Ready Configuration Management
# ============================================================================

class MCPConfigManager:
    """
    A production-ready class for managing MCP configurations.

    Features:
    - Load configs from JSON files
    - Environment variable substitution
    - Configuration validation
    - Hot-reload support
    - Multiple environment support
    """

    def __init__(self, config_dir: Path | str = "."):
        """
        Initialize the config manager.

        Args:
            config_dir: Directory containing configuration files
        """
        self.config_dir = Path(config_dir)
        self.configs: dict[str, dict] = {}
        self.servers: dict[str, list] = {}

    def load_config(self, config_name: str) -> dict:
        """
        Load a configuration file.

        Args:
            config_name: Name of the config (without .json extension)

        Returns:
            Configuration dictionary
        """
        config_path = self.config_dir / f"{config_name}.json"

        if not config_path.exists():
            raise FileNotFoundError(f"Config not found: {config_path}")

        with open(config_path, 'r') as f:
            config = json.load(f)

        # Validate configuration
        if "mcpServers" not in config:
            raise ValueError("Invalid config: missing 'mcpServers' key")

        self.configs[config_name] = config
        print(f"✓ Loaded configuration: {config_name}")
        return config

    def get_servers(self, config_name: str):
        """
        Get MCP servers from a configuration.

        Args:
            config_name: Name of the configuration

        Returns:
            Dictionary of MCPServer instances
        """
        if config_name not in self.configs:
            self.load_config(config_name)

        config_path = self.config_dir / f"{config_name}.json"
        servers = load_mcp_servers(config_path)

        self.servers[config_name] = servers
        return servers

    def create_agent(
        self,
        config_name: str,
        model: str = 'openai:gpt-4',
        system_prompt: str | None = None
    ) -> Agent:
        """
        Create an agent with servers from a configuration.

        Args:
            config_name: Name of the configuration
            model: LLM model to use
            system_prompt: System prompt for the agent

        Returns:
            Configured Agent instance
        """
        servers = self.get_servers(config_name)

        agent = Agent(
            model,
            toolsets=list(servers.values()),
            system_prompt=system_prompt or f"Using {config_name} configuration."
        )

        print(f"✓ Created agent with {len(servers)} server(s)")
        return agent

    def list_configs(self) -> list[str]:
        """
        List all available configuration files.

        Returns:
            List of configuration names
        """
        config_files = self.config_dir.glob("mcp_config_*.json")
        names = [f.stem.replace("mcp_config_", "") for f in config_files]
        return sorted(names)

    def validate_config(self, config_name: str) -> tuple[bool, list[str]]:
        """
        Validate a configuration.

        Args:
            config_name: Name of the configuration

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []

        try:
            config = self.load_config(config_name)

            # Check each server configuration
            for server_name, server_config in config["mcpServers"].items():
                if "command" not in server_config:
                    errors.append(f"{server_name}: missing 'command'")

                if "args" not in server_config:
                    errors.append(f"{server_name}: missing 'args'")

                # Check environment variables
                if "env" in server_config:
                    for env_var, value in server_config["env"].items():
                        if not value:
                            errors.append(
                                f"{server_name}: empty env var '{env_var}'"
                            )

        except Exception as e:
            errors.append(f"Failed to load config: {e}")

        return (len(errors) == 0, errors)


async def config_manager_example():
    """
    Demonstrates the configuration manager.
    """
    print("\n" + "="*70)
    print("EXAMPLE 5: Configuration Manager")
    print("="*70 + "\n")

    # Create config manager
    manager = MCPConfigManager()

    # List available configurations
    configs = manager.list_configs()
    print(f"Available configurations: {configs}")

    # Validate a configuration (if any exist)
    if configs:
        is_valid, errors = manager.validate_config(configs[0])
        print(f"\nValidation of '{configs[0]}':")
        print(f"  Valid: {is_valid}")
        if errors:
            print(f"  Errors: {errors}")

    # Create an agent from configuration
    # agent = manager.create_agent('development', model='openai:gpt-4')

    print("\n✓ Configuration manager provides:")
    print("  • Centralized config management")
    print("  • Configuration validation")
    print("  • Multiple environment support")
    print("  • Easy agent creation")
    print("  • Config discovery")

    print("="*70 + "\n")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

async def main():
    """
    Run all examples to learn about JSON configuration.
    """
    print("\n" + "="*70)
    print("MCP CLIENT: JSON CONFIGURATION")
    print("="*70)

    # Run examples
    create_basic_config()
    create_multi_server_config()
    create_config_with_env_vars()
    create_environment_configs()
    await config_manager_example()

    print("\n" + "="*70)
    print("✅ You now understand JSON configuration!")
    print("="*70)
    print("\nKey Takeaways:")
    print("  • JSON configs are standard across MCP tools")
    print("  • Use load_mcp_servers() to load configs")
    print("  • Keep secrets in environment variables")
    print("  • Organize configs by environment")
    print("  • Validate configs before use")
    print("\nNext: Learn about FastMCP client for enhanced features!")
    print("="*70 + "\n")


if __name__ == '__main__':
    asyncio.run(main())
