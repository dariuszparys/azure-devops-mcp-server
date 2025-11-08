"""Pull request management tools for Azure DevOps MCP server."""

import json
import logging

from azure_devops_mcp.mcp_instance import mcp
from azure_devops_mcp.utils.azure_cli import AzureCliOptions, execute_azure_cli
from azure_devops_mcp.utils.context import get_context, validate_context
from azure_devops_mcp.utils.formatters import format_response

# Get logger for this module
logger = logging.getLogger("azure_devops_mcp.tools.pull_requests")


async def create_pull_request_impl(
    repository: str,
    source_branch: str,
    title: str,
    target_branch: str | None = None,
    description: str | None = None,
    reviewers: list[str] | None = None,
    work_items: list[int] | None = None,
    auto_complete: bool = False,
    squash: bool = False,
    delete_source_branch: bool = False,
) -> str:
    """Create a new pull request in Azure DevOps.

    Args:
        repository: Name or ID of repository
        source_branch: Source branch name
        title: Pull request title
        target_branch: Target branch (default: main)
        description: Pull request description
        reviewers: List of reviewer usernames
        work_items: List of work item IDs to link
        auto_complete: Enable auto-complete
        squash: Squash merge
        delete_source_branch: Delete source branch on merge

    Returns:
        JSON string with created pull request details
    """
    logger.info("Invoking: create_pull_request")

    # Get and validate context
    context = get_context()
    validate_context(context)

    # Build command
    command = [
        "repos",
        "pr",
        "create",
        "--repository",
        repository,
        "--source-branch",
        source_branch,
        "--title",
        title,
    ]

    if target_branch:
        command.extend(["--target-branch", target_branch])
    if description:
        command.extend(["--description", description])
    if reviewers:
        command.append("--reviewers")
        command.extend(reviewers)
    if work_items:
        command.append("--work-items")
        command.extend([str(id) for id in work_items])
    if auto_complete:
        command.append("--auto-complete")
    if squash:
        command.append("--squash")
    if delete_source_branch:
        command.append("--delete-source-branch")

    # Execute command
    result = await execute_azure_cli(
        AzureCliOptions(
            command=command,
            organization=context.organization,
            project=context.project,
        )
    )

    # Return full JSON for write operations
    return json.dumps(result, indent=2)


@mcp.tool()
async def create_pull_request(
    repository: str,
    source_branch: str,
    title: str,
    target_branch: str | None = None,
    description: str | None = None,
    reviewers: list[str] | None = None,
    work_items: list[int] | None = None,
    auto_complete: bool = False,
    squash: bool = False,
    delete_source_branch: bool = False,
) -> str:
    """Create a new pull request in Azure DevOps.

    Args:
        repository: Name or ID of repository
        source_branch: Source branch name
        title: Pull request title
        target_branch: Target branch (default: main)
        description: Pull request description
        reviewers: List of reviewer usernames
        work_items: List of work item IDs to link
        auto_complete: Enable auto-complete
        squash: Squash merge
        delete_source_branch: Delete source branch on merge

    Returns:
        JSON string with created pull request details
    """
    return await create_pull_request_impl(
        repository=repository,
        source_branch=source_branch,
        title=title,
        target_branch=target_branch,
        description=description,
        reviewers=reviewers,
        work_items=work_items,
        auto_complete=auto_complete,
        squash=squash,
        delete_source_branch=delete_source_branch,
    )


async def list_pull_requests_impl(
    repository: str | None = None,
    creator: str | None = None,
    reviewer: str | None = None,
    source_branch: str | None = None,
    target_branch: str | None = None,
    status: str = "active",
    top: int = 25,
    skip: int = 0,
) -> str:
    """List pull requests with filtering options.

    Args:
        repository: Filter by repository
        creator: Filter by creator username
        reviewer: Filter by reviewer username
        source_branch: Filter by source branch
        target_branch: Filter by target branch
        status: Filter by PR status (active, abandoned, completed, all)
        top: Max results per page (1-100)
        skip: Number of results to skip

    Returns:
        Concise formatted list of pull requests
    """
    logger.info("Invoking: list_pull_requests")

    # Get and validate context
    context = get_context()
    validate_context(context)

    # Build command
    command = ["repos", "pr", "list"]

    if repository:
        command.extend(["--repository", repository])
    if creator:
        command.extend(["--creator", creator])
    if reviewer:
        command.extend(["--reviewer", reviewer])
    if source_branch:
        command.extend(["--source-branch", source_branch])
    if target_branch:
        command.extend(["--target-branch", target_branch])

    command.extend(["--status", status])
    command.extend(["--top", str(top)])

    if skip:
        command.extend(["--skip", str(skip)])

    # Execute command
    result = await execute_azure_cli(
        AzureCliOptions(
            command=command,
            organization=context.organization,
            project=context.project,
        )
    )

    # Return concise format for read operations
    return format_response(result, "concise", "pull_request_list")


@mcp.tool()
async def list_pull_requests(
    repository: str | None = None,
    creator: str | None = None,
    reviewer: str | None = None,
    source_branch: str | None = None,
    target_branch: str | None = None,
    status: str = "active",
    top: int = 25,
    skip: int = 0,
) -> str:
    """List pull requests with filtering options.

    Args:
        repository: Filter by repository
        creator: Filter by creator username
        reviewer: Filter by reviewer username
        source_branch: Filter by source branch
        target_branch: Filter by target branch
        status: Filter by PR status (active, abandoned, completed, all)
        top: Max results per page (1-100)
        skip: Number of results to skip

    Returns:
        Concise formatted list of pull requests
    """
    return await list_pull_requests_impl(
        repository=repository,
        creator=creator,
        reviewer=reviewer,
        source_branch=source_branch,
        target_branch=target_branch,
        status=status,
        top=top,
        skip=skip,
    )


async def get_pull_request_details_impl(
    pull_request_id: int,
    include_work_items: bool = False,
) -> str:
    """Get detailed information about a specific pull request.

    Args:
        pull_request_id: Pull request ID
        include_work_items: Include linked work items

    Returns:
        JSON string with comprehensive pull request details
    """
    logger.info("Invoking: get_pull_request_details")

    # Get and validate context
    context = get_context()
    validate_context(context)

    # Get basic PR info
    result = await execute_azure_cli(
        AzureCliOptions(
            command=["repos", "pr", "show", "--id", str(pull_request_id)],
            organization=context.organization,
            project=context.project,
        )
    )

    # Optionally include work items
    if include_work_items:
        work_items = await execute_azure_cli(
            AzureCliOptions(
                command=["repos", "pr", "work-item", "list", "--id", str(pull_request_id)],
                organization=context.organization,
                project=context.project,
            )
        )
        result["workItems"] = work_items

    # Return full JSON with comprehensive details
    return json.dumps(result, indent=2)


@mcp.tool()
async def get_pull_request_details(
    pull_request_id: int,
    include_work_items: bool = False,
) -> str:
    """Get detailed information about a specific pull request.

    Args:
        pull_request_id: Pull request ID
        include_work_items: Include linked work items

    Returns:
        JSON string with comprehensive pull request details
    """
    return await get_pull_request_details_impl(
        pull_request_id=pull_request_id,
        include_work_items=include_work_items,
    )
