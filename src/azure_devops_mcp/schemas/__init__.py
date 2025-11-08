"""Pydantic schemas for Azure DevOps MCP server."""

from azure_devops_mcp.schemas.models import (
    CancelPipelineRunInput,
    CreatePullRequestInput,
    CreateWorkItemInput,
    GetPullRequestDetailsInput,
    GetVariableGroupInput,
    GetWorkItemInput,
    ListPipelineRunsInput,
    ListPipelinesInput,
    ListPullRequestsInput,
    ListVariableGroupsInput,
    ListWorkItemsInput,
    RunPipelineInput,
    UpdateVariableGroupVariableInput,
)

__all__ = [
    # Pull Requests
    "CreatePullRequestInput",
    "ListPullRequestsInput",
    "GetPullRequestDetailsInput",
    # Work Items
    "ListWorkItemsInput",
    "GetWorkItemInput",
    "CreateWorkItemInput",
    # Pipelines
    "ListPipelinesInput",
    "RunPipelineInput",
    "ListPipelineRunsInput",
    "CancelPipelineRunInput",
    # Variable Groups
    "ListVariableGroupsInput",
    "GetVariableGroupInput",
    "UpdateVariableGroupVariableInput",
]
