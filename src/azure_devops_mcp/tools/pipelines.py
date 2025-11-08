"""Pipeline management tools for Azure DevOps MCP server."""

import json
import logging
from typing import Any

from azure_devops_mcp.mcp_instance import mcp
from azure_devops_mcp.utils.azure_cli import AzureCliOptions, execute_azure_cli
from azure_devops_mcp.utils.context import get_context, validate_context
from azure_devops_mcp.utils.formatters import format_response

# Get logger for this module
logger = logging.getLogger("azure_devops_mcp.tools.pipelines")


async def list_pipelines_impl(
    name_filter: str | None = None,
    folder_path: str | None = None,
    top: int = 50,
) -> str:
    """List pipelines in the project.

    Args:
        name_filter: Filter by pipeline name
        folder_path: Filter by folder path
        top: Max results (1-100)

    Returns:
        Concise formatted list of pipelines
    """
    logger.info("Invoking: list_pipelines")

    # Get and validate context
    context = get_context()
    validate_context(context)

    # Build command
    command = ["pipelines", "list"]

    if name_filter:
        command.extend(["--name", name_filter])
    if folder_path:
        command.extend(["--folder-path", folder_path])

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
    return format_response(result, "concise", "pipeline_list")


@mcp.tool()
async def list_pipelines(
    name_filter: str | None = None,
    folder_path: str | None = None,
    top: int = 50,
) -> str:
    """List pipelines in the project.

    Args:
        name_filter: Filter by pipeline name
        folder_path: Filter by folder path
        top: Max results (1-100)

    Returns:
        Concise formatted list of pipelines
    """
    return await list_pipelines_impl(
        name_filter=name_filter,
        folder_path=folder_path,
        top=top,
    )


async def run_pipeline_impl(
    pipeline_id: int | None = None,
    pipeline_name: str | None = None,
    branch: str | None = None,
    commit_id: str | None = None,
    parameters: dict[str, Any] | None = None,
    variables: dict[str, Any] | None = None,
) -> str:
    """Queue and run a pipeline.

    Args:
        pipeline_id: Pipeline ID (takes precedence over name)
        pipeline_name: Pipeline name (fallback if ID not provided)
        branch: Branch to run from
        commit_id: Specific commit ID
        parameters: Pipeline parameters as key-value pairs
        variables: Pipeline variables as key-value pairs

    Returns:
        JSON string with build details (ID and URL)
    """
    logger.info("Invoking: run_pipeline")

    # Get and validate context
    context = get_context()
    validate_context(context)

    # Build command
    command = ["pipelines", "run"]

    # ID takes precedence over name
    if pipeline_id:
        command.extend(["--id", str(pipeline_id)])
    elif pipeline_name:
        command.extend(["--name", pipeline_name])

    if branch:
        command.extend(["--branch", branch])
    if commit_id:
        command.extend(["--commit-id", commit_id])

    # Convert parameters dict to key=value format
    if parameters:
        for key, value in parameters.items():
            command.extend(["--parameters", f"{key}={value}"])

    # Convert variables dict to key=value format
    if variables:
        for key, value in variables.items():
            command.extend(["--variables", f"{key}={value}"])

    # Execute command
    result = await execute_azure_cli(
        AzureCliOptions(
            command=command,
            organization=context.organization,
            project=context.project,
        )
    )

    # Return build details JSON
    return json.dumps(result, indent=2)


@mcp.tool()
async def run_pipeline(
    pipeline_id: int | None = None,
    pipeline_name: str | None = None,
    branch: str | None = None,
    commit_id: str | None = None,
    parameters: dict[str, Any] | None = None,
    variables: dict[str, Any] | None = None,
) -> str:
    """Queue and run a pipeline.

    Args:
        pipeline_id: Pipeline ID (takes precedence over name)
        pipeline_name: Pipeline name (fallback if ID not provided)
        branch: Branch to run from
        commit_id: Specific commit ID
        parameters: Pipeline parameters as key-value pairs
        variables: Pipeline variables as key-value pairs

    Returns:
        JSON string with build details (ID and URL)
    """
    return await run_pipeline_impl(
        pipeline_id=pipeline_id,
        pipeline_name=pipeline_name,
        branch=branch,
        commit_id=commit_id,
        parameters=parameters,
        variables=variables,
    )


async def list_pipeline_runs_impl(
    pipeline_ids: list[int] | None = None,
    branch: str | None = None,
    status: str = "all",
    result: str = "all",
    top: int = 25,
    reason: str = "all",
) -> str:
    """List pipeline runs with filtering.

    Args:
        pipeline_ids: Filter by pipeline IDs
        branch: Filter by branch
        status: Filter by run status (inProgress, completed, cancelling, all)
        result: Filter by run result (succeeded, failed, canceled, all)
        top: Max results (1-100)
        reason: Filter by trigger reason (manual, pullRequest, schedule, all)

    Returns:
        Concise formatted list of pipeline runs
    """
    logger.info("Invoking: list_pipeline_runs")

    # Get and validate context
    context = get_context()
    validate_context(context)

    # Build command
    command = ["pipelines", "build", "list"]

    if pipeline_ids:
        command.append("--definition-ids")
        command.extend([str(id) for id in pipeline_ids])
    if branch:
        command.extend(["--branch", branch])

    # Only add filters if they're not 'all'
    if status != "all":
        command.extend(["--status", status])
    if result != "all":
        command.extend(["--result", result])
    if reason != "all":
        command.extend(["--reason", reason])

    command.extend(["--top", str(top)])

    # Execute command
    runs = await execute_azure_cli(
        AzureCliOptions(
            command=command,
            organization=context.organization,
            project=context.project,
        )
    )

    # Return concise format for read operations
    return format_response(runs, "concise", "pipeline_run_list")


@mcp.tool()
async def list_pipeline_runs(
    pipeline_ids: list[int] | None = None,
    branch: str | None = None,
    status: str = "all",
    result: str = "all",
    top: int = 25,
    reason: str = "all",
) -> str:
    """List pipeline runs with filtering.

    Args:
        pipeline_ids: Filter by pipeline IDs
        branch: Filter by branch
        status: Filter by run status (inProgress, completed, cancelling, all)
        result: Filter by run result (succeeded, failed, canceled, all)
        top: Max results (1-100)
        reason: Filter by trigger reason (manual, pullRequest, schedule, all)

    Returns:
        Concise formatted list of pipeline runs
    """
    return await list_pipeline_runs_impl(
        pipeline_ids=pipeline_ids,
        branch=branch,
        status=status,
        result=result,
        top=top,
        reason=reason,
    )


async def cancel_pipeline_run_impl(
    build_id: int,
) -> str:
    """Cancel a running pipeline.

    Args:
        build_id: Build/run ID to cancel

    Returns:
        JSON string with cancellation confirmation
    """
    logger.info("Invoking: cancel_pipeline_run")

    # Get and validate context
    context = get_context()
    validate_context(context)

    # Execute command
    result = await execute_azure_cli(
        AzureCliOptions(
            command=["pipelines", "build", "cancel", "--build-id", str(build_id)],
            organization=context.organization,
            project=context.project,
        )
    )

    # Return cancellation confirmation
    return json.dumps(result, indent=2)


@mcp.tool()
async def cancel_pipeline_run(
    build_id: int,
) -> str:
    """Cancel a running pipeline.

    Args:
        build_id: Build/run ID to cancel

    Returns:
        JSON string with cancellation confirmation
    """
    return await cancel_pipeline_run_impl(
        build_id=build_id,
    )
