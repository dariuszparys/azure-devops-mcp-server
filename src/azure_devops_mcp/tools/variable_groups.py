"""Variable group management tools for Azure DevOps MCP server."""

import json
import logging

from azure_devops_mcp.mcp_instance import mcp
from azure_devops_mcp.utils.azure_cli import AzureCliOptions, execute_azure_cli
from azure_devops_mcp.utils.context import get_context, validate_context
from azure_devops_mcp.utils.errors import AzureDevOpsError
from azure_devops_mcp.utils.formatters import format_response, redact_secret_value

# Get logger for this module
logger = logging.getLogger("azure_devops_mcp.tools.variable_groups")


async def list_variable_groups_impl(
    group_name: str | None = None,
    action_filter: str | None = None,
    top: int = 50,
) -> str:
    """List variable groups in the project.

    Args:
        group_name: Filter by group name
        action_filter: Filter by action permission (manage, use, none)
        top: Max results (1-100)

    Returns:
        Concise formatted list of variable groups
    """
    logger.info("Invoking: list_variable_groups")

    # Get and validate context
    context = get_context()
    validate_context(context)

    # Build command
    command = ["pipelines", "variable-group", "list"]

    if group_name:
        command.extend(["--group-name", group_name])
    if action_filter:
        command.extend(["--action-filter", action_filter])

    command.extend(["--top", str(top)])

    # Execute command
    result = await execute_azure_cli(
        AzureCliOptions(
            command=command,
            organization=context.organization,
            project=context.project,
        )
    )

    # Return concise format for read operations
    return format_response(result, "concise", "variable_group_list")


@mcp.tool()
async def list_variable_groups(
    group_name: str | None = None,
    action_filter: str | None = None,
    top: int = 50,
) -> str:
    """List variable groups in the project.

    Args:
        group_name: Filter by group name
        action_filter: Filter by action permission (manage, use, none)
        top: Max results (1-100)

    Returns:
        Concise formatted list of variable groups
    """
    return await list_variable_groups_impl(
        group_name=group_name,
        action_filter=action_filter,
        top=top,
    )


async def get_variable_group_impl(
    group_id: int,
) -> str:
    """Get detailed information about a variable group.

    Args:
        group_id: Variable group ID

    Returns:
        JSON string with all variables (secret values are redacted)
    """
    logger.info("Invoking: get_variable_group")

    # Get and validate context
    context = get_context()
    validate_context(context)

    # Execute command
    result = await execute_azure_cli(
        AzureCliOptions(
            command=["pipelines", "variable-group", "show", "--group-id", str(group_id)],
            organization=context.organization,
            project=context.project,
        )
    )

    # Redact secret variable values
    if result and "variables" in result:
        for var_name, var_data in result["variables"].items():
            if isinstance(var_data, dict) and var_data.get("isSecret"):
                result["variables"][var_name]["value"] = redact_secret_value(
                    var_data.get("value", "")
                )

    # Return full JSON with redacted secrets
    return json.dumps(result, indent=2)


@mcp.tool()
async def get_variable_group(
    group_id: int,
) -> str:
    """Get detailed information about a variable group.

    Args:
        group_id: Variable group ID

    Returns:
        JSON string with all variables (secret values are redacted)
    """
    return await get_variable_group_impl(
        group_id=group_id,
    )


async def create_variable_group_impl(
    name: str,
    variables: dict[str, str],
    description: str | None = None,
    authorize: bool = False,
) -> str:
    """Create a new variable group.

    Args:
        name: Name of the variable group
        variables: Variables as key-value pairs
        description: Description of the variable group
        authorize: Whether the variable group should be accessible by all pipelines

    Returns:
        JSON string with created variable group details
    """
    logger.info("Invoking: create_variable_group")

    # Get and validate context
    context = get_context()
    validate_context(context)

    # Build command
    command = ["pipelines", "variable-group", "create", "--name", name]

    # Add variables in key=value format
    if variables:
        command.append("--variables")
        for key, value in variables.items():
            command.append(f"{key}={value}")

    if description:
        command.extend(["--description", description])

    if authorize:
        command.extend(["--authorize", "true"])

    # Execute command
    result = await execute_azure_cli(
        AzureCliOptions(
            command=command,
            organization=context.organization,
            project=context.project,
        )
    )

    # Return created variable group JSON
    return json.dumps(result, indent=2)


@mcp.tool()
async def create_variable_group(
    name: str,
    variables: dict[str, str],
    description: str | None = None,
    authorize: bool = False,
) -> str:
    """Create a new variable group.

    Args:
        name: Name of the variable group
        variables: Variables as key-value pairs
        description: Description of the variable group
        authorize: Whether the variable group should be accessible by all pipelines

    Returns:
        JSON string with created variable group details
    """
    return await create_variable_group_impl(
        name=name,
        variables=variables,
        description=description,
        authorize=authorize,
    )


async def update_variable_group_variable_impl(
    group_id: int,
    variable_name: str,
    variable_value: str | None = None,
    is_secret: bool = False,
) -> str:
    """Update or create a variable in a variable group.

    Args:
        group_id: Variable group ID
        variable_name: Variable name
        variable_value: Variable value (None to delete)
        is_secret: Mark variable as secret

    Returns:
        JSON string with updated/created variable details (secret values are redacted)
    """
    logger.info("Invoking: update_variable_group_variable")

    # Get and validate context
    context = get_context()
    validate_context(context)

    # Try update first, if fails (doesn't exist), create
    result = None
    try:
        # Try to update the variable
        result = await execute_azure_cli(
            AzureCliOptions(
                command=[
                    "pipelines",
                    "variable-group",
                    "variable",
                    "update",
                    "--group-id",
                    str(group_id),
                    "--name",
                    variable_name,
                    "--value",
                    variable_value or "",
                    "--secret",
                    str(is_secret).lower(),
                ],
                organization=context.organization,
                project=context.project,
                throw_on_error=True,
            )
        )
    except AzureDevOpsError as e:
        # If variable doesn't exist, create it
        if e.code == "RESOURCE_NOT_FOUND":
            result = await execute_azure_cli(
                AzureCliOptions(
                    command=[
                        "pipelines",
                        "variable-group",
                        "variable",
                        "create",
                        "--group-id",
                        str(group_id),
                        "--name",
                        variable_name,
                        "--value",
                        variable_value or "",
                        "--secret",
                        str(is_secret).lower(),
                    ],
                    organization=context.organization,
                    project=context.project,
                )
            )
        else:
            # Re-raise if it's a different error
            # But redact the value if it's secret
            if is_secret:
                logger.error(f"Failed to update variable {variable_name}: {e.code}")
            raise

    # Redact secret value in response
    if result and is_secret:
        if isinstance(result, dict) and "value" in result:
            result["value"] = redact_secret_value(result["value"])

    # Return updated/created variable details
    return json.dumps(result, indent=2)


@mcp.tool()
async def update_variable_group_variable(
    group_id: int,
    variable_name: str,
    variable_value: str | None = None,
    is_secret: bool = False,
) -> str:
    """Update or create a variable in a variable group.

    Args:
        group_id: Variable group ID
        variable_name: Variable name
        variable_value: Variable value (None to delete)
        is_secret: Mark variable as secret

    Returns:
        JSON string with updated/created variable details (secret values are redacted)
    """
    return await update_variable_group_variable_impl(
        group_id=group_id,
        variable_name=variable_name,
        variable_value=variable_value,
        is_secret=is_secret,
    )
