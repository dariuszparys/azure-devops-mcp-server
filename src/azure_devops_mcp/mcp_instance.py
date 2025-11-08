"""FastMCP instance for Azure DevOps MCP server.

This module provides the singleton FastMCP instance used throughout the application.
By separating the instance creation from server.py, we avoid circular imports
when tool modules need to access the mcp instance.
"""

from fastmcp import FastMCP

# Initialize FastMCP server instance
mcp = FastMCP("azure-devops")
