"""Azure DevOps MCP Server entry point.

MCP server for Azure DevOps providing 13 tools for managing:
- Pull Requests (3 tools)
- Work Items (3 tools)
- Pipelines (4 tools)
- Variable Groups (3 tools)

Requires environment variables:
- AZURE_DEVOPS_EXT_PAT: Personal Access Token
- AZURE_DEVOPS_ORG: Organization URL (https://dev.azure.com/your-org)
- AZURE_DEVOPS_PROJECT: Project name

For local development, you can create a .env file in the project root.
See .env.example for a template.
"""

import asyncio
import logging
from pathlib import Path

logger = logging.getLogger("azure_devops_mcp.server")

# Load .env file if present (for local development)
# This is optional - if python-dotenv is not installed, it will be skipped
try:
    from dotenv import load_dotenv

    # Find .env file in project root (3 levels up from this file)
    env_path = Path(__file__).parent.parent.parent / ".env"
    # override=False means existing environment variables take precedence
    load_dotenv(dotenv_path=env_path, override=False)
except ImportError:
    # python-dotenv not installed, skip .env loading
    pass

# Import the FastMCP instance (must be imported before tool modules)
from azure_devops_mcp.mcp_instance import mcp  # noqa: E402

# Import tool modules - decorators execute on import and register with mcp
from azure_devops_mcp.tools import (  # noqa: E402
    pipelines,  # noqa: F401
    pull_requests,  # noqa: F401
    variable_groups,  # noqa: F401
    work_items,  # noqa: F401
)

# Import utilities for startup validation
from azure_devops_mcp.utils.context import get_context  # noqa: E402
from azure_devops_mcp.utils.startup import validate_startup  # noqa: E402


def main():
    """Run the Azure DevOps MCP server."""
    logger.info("Azure DevOps MCP Server starting...")

    # Run startup validation checks (non-blocking, logs warnings only)
    logger.info("Running startup validation checks...")
    validation_result = asyncio.run(validate_startup())

    # Log environment configuration (without exposing PAT)
    logger.info("Checking environment configuration...")
    context = get_context()
    logger.info(f"Organization: {context.organization or 'Not configured'}")
    logger.info(f"Project: {context.project or 'Not configured'}")
    logger.info(f"Authentication: {'Configured' if context.authenticated else 'Not configured'}")

    # Log validation summary
    if validation_result["errors"]:
        logger.warning(
            f"Startup validation found {len(validation_result['errors'])} error(s). "
            "Some functionality may not work correctly."
        )
    elif validation_result["warnings"]:
        logger.info(
            f"Startup validation found {len(validation_result['warnings'])} warning(s). "
            "Server will continue with reduced functionality."
        )
    else:
        logger.info("All startup checks passed successfully")

    # Start MCP server
    logger.info("Starting MCP server...")
    mcp.run()


if __name__ == "__main__":
    main()
