"""Work item management tools for Azure DevOps MCP server."""

import json
import logging
from typing import Any

from azure_devops_mcp.mcp_instance import mcp
from azure_devops_mcp.utils.azure_cli import AzureCliOptions, execute_azure_cli
from azure_devops_mcp.utils.context import get_context, validate_context
from azure_devops_mcp.utils.formatters import format_response

# Get logger for this module
logger = logging.getLogger("azure_devops_mcp.tools.work_items")


async def list_work_items_impl(
    wiql: str | None = None,
    type: list[str] | None = None,
    state: list[str] | None = None,
    assigned_to: str | None = None,
    area_path: str | None = None,
    iteration_path: str | None = None,
    top: int = 50,
) -> str:
    """Query work items using WIQL or filters.

    Args:
        wiql: WIQL query string (takes precedence over filters)
        type: Filter by work item types (Bug, Task, User Story, etc.)
        state: Filter by states (New, Active, Closed, etc.)
        assigned_to: Filter by assigned user
        area_path: Filter by area path
        iteration_path: Filter by iteration path
        top: Max results (1-200)

    Returns:
        Concise formatted list of work items
    """
    logger.info("Invoking: list_work_items")

    # Get and validate context
    context = get_context()
    validate_context(context)

    # Use provided WIQL or build from filters
    if wiql:
        query = wiql
    else:
        # Build WIQL query from filters
        conditions = []

        if type:
            type_conditions = " OR ".join([f"[System.WorkItemType] = '{t}'" for t in type])
            conditions.append(f"({type_conditions})")

        if state:
            state_conditions = " OR ".join([f"[System.State] = '{s}'" for s in state])
            conditions.append(f"({state_conditions})")

        if assigned_to:
            conditions.append(f"[System.AssignedTo] = '{assigned_to}'")

        if area_path:
            conditions.append(f"[System.AreaPath] = '{area_path}'")

        if iteration_path:
            conditions.append(f"[System.IterationPath] = '{iteration_path}'")

        # Build final WIQL query (WIQL doesn't support TOP keyword)
        query = (
            "SELECT [System.Id], [System.WorkItemType], [System.Title], "
            "[System.State], [System.AssignedTo] FROM WorkItems"
        )
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY [System.Id] DESC"

    # Execute query
    result = await execute_azure_cli(
        AzureCliOptions(
            command=["boards", "query", "--wiql", query],
            organization=context.organization,
            project=context.project,
        )
    )

    # Limit results to top N items
    if isinstance(result, list) and len(result) > top:
        result = result[:top]

    # Return concise format for read operations
    return format_response(result, "concise", "work_item_list")


@mcp.tool()
async def list_work_items(
    wiql: str | None = None,
    type: list[str] | None = None,
    state: list[str] | None = None,
    assigned_to: str | None = None,
    area_path: str | None = None,
    iteration_path: str | None = None,
    top: int = 50,
) -> str:
    """Query work items using WIQL or filters.

    Args:
        wiql: WIQL query string (takes precedence over filters)
        type: Filter by work item types (Bug, Task, User Story, etc.)
        state: Filter by states (New, Active, Closed, etc.)
        assigned_to: Filter by assigned user
        area_path: Filter by area path
        iteration_path: Filter by iteration path
        top: Max results (1-200)

    Returns:
        Concise formatted list of work items
    """
    return await list_work_items_impl(
        wiql=wiql,
        type=type,
        state=state,
        assigned_to=assigned_to,
        area_path=area_path,
        iteration_path=iteration_path,
        top=top,
    )


async def get_work_item_impl(
    work_item_id: int,
    expand: str = "all",
) -> str:
    """Get detailed information about a work item.

    Args:
        work_item_id: Work item ID
        expand: What to expand in response (all, relations, fields, links, none)

    Returns:
        JSON string with all work item details
    """
    logger.info("Invoking: get_work_item")

    # Get and validate context
    context = get_context()
    validate_context(context)

    # Execute command
    result = await execute_azure_cli(
        AzureCliOptions(
            command=[
                "boards",
                "work-item",
                "show",
                "--id",
                str(work_item_id),
                "--expand",
                expand,
            ],
            organization=context.organization,
            project=context.project,
        )
    )

    # Return full JSON with all details
    return json.dumps(result, indent=2)


@mcp.tool()
async def get_work_item(
    work_item_id: int,
    expand: str = "all",
) -> str:
    """Get detailed information about a work item.

    Args:
        work_item_id: Work item ID
        expand: What to expand in response (all, relations, fields, links, none)

    Returns:
        JSON string with all work item details
    """
    return await get_work_item_impl(
        work_item_id=work_item_id,
        expand=expand,
    )


async def create_work_item_impl(
    type: str,
    title: str,
    description: str | None = None,
    assigned_to: str | None = None,
    area_path: str | None = None,
    iteration_path: str | None = None,
    state: str | None = None,
    fields: dict[str, Any] | None = None,
) -> str:
    """Create a new work item.

    Args:
        type: Work item type (Bug, Task, User Story, etc.)
        title: Work item title
        description: Work item description
        assigned_to: Assigned user
        area_path: Area path
        iteration_path: Iteration path
        state: Work item state
        fields: Custom fields as key-value pairs

    Returns:
        JSON string with created work item details
    """
    logger.info("Invoking: create_work_item")

    # Get and validate context
    context = get_context()
    validate_context(context)

    # Build command
    command = [
        "boards",
        "work-item",
        "create",
        "--title",
        title,
        "--type",
        type,
    ]

    if description:
        command.extend(["--description", description])
    if assigned_to:
        command.extend(["--assigned-to", assigned_to])
    if area_path:
        command.extend(["--area", area_path])
    if iteration_path:
        command.extend(["--iteration", iteration_path])
    if state:
        command.extend(["--state", state])

    # Add custom fields
    if fields:
        for key, value in fields.items():
            command.extend(["--fields", f"{key}={value}"])

    # Execute command
    result = await execute_azure_cli(
        AzureCliOptions(
            command=command,
            organization=context.organization,
            project=context.project,
        )
    )

    # Return created work item JSON
    return json.dumps(result, indent=2)


@mcp.tool()
async def create_work_item(
    type: str,
    title: str,
    description: str | None = None,
    assigned_to: str | None = None,
    area_path: str | None = None,
    iteration_path: str | None = None,
    state: str | None = None,
    fields: dict[str, Any] | None = None,
) -> str:
    """Create a new work item.

    Args:
        type: Work item type (Bug, Task, User Story, etc.)
        title: Work item title
        description: Work item description
        assigned_to: Assigned user
        area_path: Area path
        iteration_path: Iteration path
        state: Work item state
        fields: Custom fields as key-value pairs

    Returns:
        JSON string with created work item details
    """
    return await create_work_item_impl(
        type=type,
        title=title,
        description=description,
        assigned_to=assigned_to,
        area_path=area_path,
        iteration_path=iteration_path,
        state=state,
        fields=fields,
    )
