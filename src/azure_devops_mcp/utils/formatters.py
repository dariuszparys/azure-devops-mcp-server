"""Response formatters for Azure DevOps MCP server."""

import json
from typing import Any, Literal

from azure_devops_mcp.utils.formatting_helpers import format_list_header, get_relative_time

ResponseFormat = Literal["json", "concise"]


def redact_secret_value(value: str) -> str:
    """Redact a secret value for security.

    Args:
        value: Secret value to redact

    Returns:
        Redacted string
    """
    return "***REDACTED***"


def format_response(data: Any, format_type: ResponseFormat, response_type: str) -> str:
    """Format response data based on format type.

    Args:
        data: Data to format (typically from Azure CLI JSON output)
        format_type: Output format ("json" or "concise")
        response_type: Type of response for concise formatting

    Returns:
        Formatted string response
    """
    if format_type == "json":
        return json.dumps(data, indent=2)

    # Concise formatting by type
    if response_type == "pull_request_list":
        return format_pr_list_concise(data)
    elif response_type == "work_item_list":
        return format_work_item_list_concise(data)
    elif response_type == "pipeline_list":
        return format_pipeline_list_concise(data)
    elif response_type == "pipeline_run_list":
        return format_pipeline_run_concise(data)
    elif response_type == "variable_group_list":
        return format_variable_group_list_concise(data)

    # Default: return JSON
    return json.dumps(data, indent=2)


def format_pr_list_concise(prs: list[dict]) -> str:
    """Format pull request list in concise, human-readable format with markdown.

    Args:
        prs: List of pull request dicts from Azure CLI

    Returns:
        Concise formatted string with markdown
    """
    header = format_list_header("Pull Requests", len(prs), "No pull requests found")
    if len(prs) == 0:
        return header

    output = header

    for pr in prs:
        pr_id = pr.get("pullRequestId", "?")
        title = pr.get("title", "No title")
        creator = pr.get("createdBy", {}).get("displayName", "Unknown")
        created_date = pr.get("creationDate")
        source_ref = pr.get("sourceRefName", "?").replace("refs/heads/", "")
        target_ref = pr.get("targetRefName", "?").replace("refs/heads/", "")

        output += f"**#{pr_id}: {title}**\n"
        output += f"  Created by {creator}"
        if created_date:
            output += f" ({get_relative_time(created_date)})"
        output += "\n"
        output += f"  {target_ref} ← {source_ref}\n\n"

    return output.rstrip()


def format_work_item_list_concise(items: list[dict]) -> str:
    """Format work item list in concise, human-readable format with markdown.

    Args:
        items: List of work item dicts from Azure CLI

    Returns:
        Concise formatted string with markdown
    """
    header = format_list_header("Work Items", len(items), "No work items found")
    if len(items) == 0:
        return header

    output = header

    for item in items:
        # Work items can have different structures depending on query
        item_id = item.get("id", "?")
        fields = item.get("fields", {})

        # Extract fields
        work_item_type = fields.get("System.WorkItemType", "Unknown")
        title = fields.get("System.Title", "No title")
        state = fields.get("System.State", "Unknown")
        assigned_to = fields.get("System.AssignedTo", {})

        # Handle assigned_to (can be dict or None)
        if isinstance(assigned_to, dict):
            assigned_name = assigned_to.get("displayName", "Unassigned")
        else:
            assigned_name = "Unassigned"

        output += f"- **#{item_id}** [{work_item_type}] {title} ({state})"
        output += f" - Assigned to: {assigned_name}\n"

    return output.rstrip()


def format_pipeline_list_concise(pipelines: list[dict]) -> str:
    """Format pipeline list in concise, human-readable format with markdown.

    Args:
        pipelines: List of pipeline dicts from Azure CLI

    Returns:
        Concise formatted string with markdown
    """
    header = format_list_header("Pipelines", len(pipelines), "No pipelines found")
    if len(pipelines) == 0:
        return header

    output = header

    for pipeline in pipelines:
        pipeline_id = pipeline.get("id", "?")
        name = pipeline.get("name", "No name")
        folder = pipeline.get("folder", "/")

        output += f"- **[{pipeline_id}]** {name}"
        if folder and folder != "/":
            output += f" (Folder: {folder})"
        output += "\n"

    return output.rstrip()


def format_variable_group_list_concise(groups: list[dict]) -> str:
    """Format variable group list in concise, human-readable format with markdown.

    Args:
        groups: List of variable group dicts from Azure CLI

    Returns:
        Concise formatted string with markdown
    """
    header = format_list_header("Variable Groups", len(groups), "No variable groups found")
    if len(groups) == 0:
        return header

    output = header

    for group in groups:
        group_id = group.get("id", "?")
        name = group.get("name", "No name")
        var_count = len(group.get("variables", {}))

        output += f"- **[{group_id}]** {name} ({var_count} variable(s))\n"

    return output.rstrip()


def format_pipeline_run_concise(runs: list[dict]) -> str:
    """Format pipeline run list in concise, human-readable format with markdown.

    Args:
        runs: List of pipeline run dicts from Azure CLI

    Returns:
        Concise formatted string with markdown
    """
    header = format_list_header("Pipeline Runs", len(runs), "No pipeline runs found")
    if len(runs) == 0:
        return header

    output = header

    for run in runs:
        run_id = run.get("id", "?")
        pipeline_name = run.get("definition", {}).get("name", "Unknown")
        status = run.get("status", "Unknown")
        result = run.get("result", "N/A")
        created_date = run.get("createdDate")

        output += f"**Run #{run_id}**: {pipeline_name}\n"
        output += f"  Status: {status} | Result: {result}"
        if created_date:
            output += f" | Started {get_relative_time(created_date)}"
        output += "\n\n"

    return output.rstrip()
