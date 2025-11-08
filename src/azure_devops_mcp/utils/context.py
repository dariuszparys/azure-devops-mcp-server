"""Context management for Azure DevOps MCP server."""

import logging
import os

from pydantic import BaseModel, Field

logger = logging.getLogger("azure_devops_mcp.context")


class AzureDevOpsContext(BaseModel):
    """Azure DevOps context from environment variables.

    Attributes:
        organization: Azure DevOps organization URL
        project: Azure DevOps project name
        authenticated: Whether PAT token is present
    """

    organization: str = Field("", description="Azure DevOps organization URL")
    project: str = Field("", description="Azure DevOps project name")
    authenticated: bool = Field(False, description="PAT token present")


def get_context() -> AzureDevOpsContext:
    """Get Azure DevOps context from environment variables.

    Reads the following environment variables:
    - AZURE_DEVOPS_EXT_PAT: Personal Access Token (for authentication check)
    - AZURE_DEVOPS_ORG: Organization URL
    - AZURE_DEVOPS_PROJECT: Project name

    Returns:
        AzureDevOpsContext with values from environment
    """
    pat = os.getenv("AZURE_DEVOPS_EXT_PAT", "")
    org = os.getenv("AZURE_DEVOPS_ORG", "")
    project = os.getenv("AZURE_DEVOPS_PROJECT", "")

    return AzureDevOpsContext(
        organization=org,
        project=project,
        authenticated=bool(pat),  # Don't store PAT, just check presence
    )


def validate_context(context: AzureDevOpsContext, require_project: bool = True) -> None:
    """Validate Azure DevOps context.

    Args:
        context: Context to validate
        require_project: Whether project is required (some operations don't need it)

    Raises:
        ValueError: If context is invalid with actionable error message
    """
    logger.debug(
        f"Validating context: org={bool(context.organization)}, "
        f"project={bool(context.project)}, authenticated={context.authenticated}"
    )

    # Check authentication
    if not context.authenticated:
        logger.error("PAT token not found in environment")
        raise ValueError(
            "Azure DevOps PAT token not found. "
            "Set AZURE_DEVOPS_EXT_PAT environment variable with a valid "
            "Personal Access Token"
        )

    # Check organization
    if not context.organization:
        logger.error("Organization not configured")
        raise ValueError(
            "Azure DevOps organization not configured. "
            "Set AZURE_DEVOPS_ORG environment variable to "
            "https://dev.azure.com/your-org"
        )

    # Check project (if required)
    if require_project and not context.project:
        logger.error("Project not configured")
        raise ValueError(
            "Azure DevOps project not configured. "
            "Set AZURE_DEVOPS_PROJECT environment variable to your project name"
        )

    logger.debug("Context validation passed")
