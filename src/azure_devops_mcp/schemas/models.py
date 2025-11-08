"""Pydantic models for Azure DevOps MCP server tool inputs."""

from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

# ============================================================================
# Pull Request Models
# ============================================================================


class CreatePullRequestInput(BaseModel):
    """Input schema for creating a pull request."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    # Required fields
    repository: str = Field(..., description="Name or ID of repository")
    source_branch: str = Field(..., description="Source branch name")
    title: str = Field(..., description="Pull request title")

    # Optional fields
    target_branch: Optional[str] = Field(None, description="Target branch (default: main)")
    description: Optional[str] = Field(None, description="Pull request description")
    reviewers: Optional[list[str]] = Field(None, description="List of reviewer usernames")
    work_items: Optional[list[int]] = Field(None, description="List of work item IDs to link")
    auto_complete: Optional[bool] = Field(False, description="Enable auto-complete")
    squash: Optional[bool] = Field(False, description="Squash merge")
    delete_source_branch: Optional[bool] = Field(False, description="Delete source branch on merge")


class ListPullRequestsInput(BaseModel):
    """Input schema for listing pull requests."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    repository: Optional[str] = Field(None, description="Filter by repository")
    creator: Optional[str] = Field(None, description="Filter by creator username")
    reviewer: Optional[str] = Field(None, description="Filter by reviewer username")
    source_branch: Optional[str] = Field(None, description="Filter by source branch")
    target_branch: Optional[str] = Field(None, description="Filter by target branch")
    status: Optional[Literal["active", "abandoned", "completed", "all"]] = Field(
        "active", description="Filter by PR status"
    )
    top: Optional[int] = Field(25, ge=1, le=100, description="Max results per page")
    skip: Optional[int] = Field(0, ge=0, description="Number of results to skip")


class GetPullRequestDetailsInput(BaseModel):
    """Input schema for getting pull request details."""

    model_config = ConfigDict(extra="forbid")

    pull_request_id: int = Field(..., description="Pull request ID")
    include_commits: Optional[bool] = Field(False, description="Include commit details")
    include_work_items: Optional[bool] = Field(False, description="Include linked work items")


# ============================================================================
# Work Item Models
# ============================================================================


class ListWorkItemsInput(BaseModel):
    """Input schema for querying work items."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    wiql: Optional[str] = Field(None, description="WIQL query string (takes precedence)")
    type: Optional[list[str]] = Field(None, description="Filter by work item types")
    state: Optional[list[str]] = Field(None, description="Filter by states")
    assigned_to: Optional[str] = Field(None, description="Filter by assigned user")
    area_path: Optional[str] = Field(None, description="Filter by area path")
    iteration_path: Optional[str] = Field(None, description="Filter by iteration path")
    top: Optional[int] = Field(50, ge=1, le=200, description="Max results")


class GetWorkItemInput(BaseModel):
    """Input schema for getting work item details."""

    model_config = ConfigDict(extra="forbid")

    work_item_id: int = Field(..., description="Work item ID")
    expand: Optional[Literal["all", "relations", "fields", "links", "none"]] = Field(
        "all", description="What to expand in response"
    )


class CreateWorkItemInput(BaseModel):
    """Input schema for creating a work item."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    # Required fields
    type: str = Field(..., description="Work item type (Bug, Task, User Story, etc.)")
    title: str = Field(..., description="Work item title")

    # Optional standard fields
    description: Optional[str] = Field(None, description="Work item description")
    assigned_to: Optional[str] = Field(None, description="Assigned user")
    area_path: Optional[str] = Field(None, description="Area path")
    iteration_path: Optional[str] = Field(None, description="Iteration path")
    state: Optional[str] = Field(None, description="Work item state")

    # Extensible custom fields
    fields: Optional[dict[str, Any]] = Field(None, description="Custom fields as key-value pairs")


# ============================================================================
# Pipeline Models
# ============================================================================


class ListPipelinesInput(BaseModel):
    """Input schema for listing pipelines."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name_filter: Optional[str] = Field(None, description="Filter by pipeline name")
    folder_path: Optional[str] = Field(None, description="Filter by folder path")
    top: Optional[int] = Field(50, ge=1, le=100, description="Max results")


class RunPipelineInput(BaseModel):
    """Input schema for running a pipeline."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    # Either ID or name required (ID takes precedence)
    pipeline_id: Optional[int] = Field(None, description="Pipeline ID (takes precedence)")
    pipeline_name: Optional[str] = Field(None, description="Pipeline name (fallback)")

    # Execution context
    branch: Optional[str] = Field(None, description="Branch to run from")
    commit_id: Optional[str] = Field(None, description="Specific commit ID")

    # Parameters and variables
    parameters: Optional[dict[str, Any]] = Field(
        None, description="Pipeline parameters as key-value pairs"
    )
    variables: Optional[dict[str, Any]] = Field(
        None, description="Pipeline variables as key-value pairs"
    )


class ListPipelineRunsInput(BaseModel):
    """Input schema for listing pipeline runs."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    pipeline_ids: Optional[list[int]] = Field(None, description="Filter by pipeline IDs")
    branch: Optional[str] = Field(None, description="Filter by branch")
    status: Optional[Literal["inProgress", "completed", "cancelling", "all"]] = Field(
        "all", description="Filter by run status"
    )
    result: Optional[Literal["succeeded", "failed", "canceled", "all"]] = Field(
        "all", description="Filter by run result"
    )
    top: Optional[int] = Field(25, ge=1, le=100, description="Max results")
    reason: Optional[Literal["manual", "pullRequest", "schedule", "all"]] = Field(
        "all", description="Filter by trigger reason"
    )


class CancelPipelineRunInput(BaseModel):
    """Input schema for canceling a pipeline run."""

    model_config = ConfigDict(extra="forbid")

    build_id: int = Field(..., description="Build/run ID to cancel")


# ============================================================================
# Variable Group Models
# ============================================================================


class ListVariableGroupsInput(BaseModel):
    """Input schema for listing variable groups."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    group_name: Optional[str] = Field(None, description="Filter by group name")
    action_filter: Optional[Literal["manage", "use", "none"]] = Field(
        None, description="Filter by action permission"
    )
    top: Optional[int] = Field(50, ge=1, le=100, description="Max results")


class GetVariableGroupInput(BaseModel):
    """Input schema for getting variable group details."""

    model_config = ConfigDict(extra="forbid")

    group_id: int = Field(..., description="Variable group ID")


class UpdateVariableGroupVariableInput(BaseModel):
    """Input schema for updating or creating a variable in a variable group."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    group_id: int = Field(..., description="Variable group ID")
    variable_name: str = Field(..., description="Variable name")
    variable_value: Optional[str] = Field(None, description="Variable value (None to delete)")
    is_secret: Optional[bool] = Field(False, description="Mark variable as secret")
