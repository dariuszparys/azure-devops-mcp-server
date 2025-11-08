"""Azure CLI execution utilities for Azure DevOps MCP server."""

import json
import logging
import os
import subprocess
import sys
from typing import Any, Optional

from pydantic import BaseModel, Field

# Configure logging to stderr only (MCP protocol requirement)
# Read log level from DEBUG environment variable
log_level = logging.DEBUG if os.getenv("DEBUG") else logging.WARNING

logging.basicConfig(
    stream=sys.stderr,
    level=log_level,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("azure_devops_mcp.azure_cli")


class AzureCliOptions(BaseModel):
    """Options for executing Azure CLI commands.

    Attributes:
        command: List of command arguments (e.g., ["repos", "pr", "list"])
        organization: Azure DevOps organization URL
        project: Azure DevOps project name
        throw_on_error: Whether to raise exception on non-zero return code
    """

    command: list[str] = Field(..., min_length=1, description="Azure CLI command arguments")
    organization: Optional[str] = Field(None, description="Azure DevOps organization URL")
    project: Optional[str] = Field(None, description="Azure DevOps project name")
    throw_on_error: bool = Field(True, description="Raise exception on error")


async def execute_azure_cli(options: AzureCliOptions) -> Any:
    """Execute Azure CLI command and return parsed JSON output.

    Args:
        options: Azure CLI execution options

    Returns:
        Parsed JSON output from Azure CLI, or None if command returns empty output

    Raises:
        AzureDevOpsError: If command fails and throw_on_error is True
    """
    # Import here to avoid circular dependency
    from ..utils.errors import AzureDevOpsError

    # Build full command with org/project context
    cmd = ["az"] + options.command

    # Add output format (always JSON)
    cmd.extend(["--output", "json"])

    # Add org/project if provided
    if options.organization:
        cmd.extend(["--org", options.organization])
    if options.project:
        cmd.extend(["--project", options.project])

    # Log command (security: never log PAT tokens)
    logger.debug(f"Executing: {' '.join(cmd)}")

    # Execute command
    # Security: Use list args only, never shell=True
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        check=False,  # Manual error handling
    )

    # Log execution details
    logger.debug(f"Return code: {result.returncode}")
    if result.stderr:
        logger.debug(f"stderr: {result.stderr}")

    # Handle errors
    if result.returncode != 0:
        if options.throw_on_error:
            raise AzureDevOpsError(result.stderr, result.returncode)
        return None

    # Parse and return JSON
    if result.stdout.strip():
        try:
            return json.loads(result.stdout)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON output: {e}")
            if options.throw_on_error:
                raise AzureDevOpsError(f"Invalid JSON response: {e}", result.returncode)
            return None

    return None
