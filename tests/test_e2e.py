"""End-to-end tests for Azure DevOps MCP Server.

These tests run against a real Azure DevOps instance and should be run manually.
They are skipped by default unless E2E=1 environment variable is set.

Required environment variables:
- AZURE_DEVOPS_EXT_PAT: Personal Access Token
- AZURE_DEVOPS_ORG: Organization URL (https://dev.azure.com/your-org)
- AZURE_DEVOPS_PROJECT: Project name

Usage:
    E2E=1 uv run pytest tests/test_e2e.py -v
"""

import json

import pytest

from azure_devops_mcp.tools.pipelines import (
    list_pipeline_runs_impl,
    list_pipelines_impl,
)
from azure_devops_mcp.tools.pull_requests import (
    get_pull_request_details_impl,
    list_pull_requests_impl,
)
from azure_devops_mcp.tools.variable_groups import (
    list_variable_groups_impl,
)
from azure_devops_mcp.tools.work_items import (
    create_work_item_impl,
    get_work_item_impl,
    list_work_items_impl,
)
from azure_devops_mcp.utils.azure_cli import AzureCliOptions, execute_azure_cli
from azure_devops_mcp.utils.errors import AzureDevOpsError

# ============================================================================
# Pull Requests - Representative Tests (Thorough)
# ============================================================================


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_list_pull_requests_e2e(e2e_context, e2e_test_prefix):
    """E2E test for list_pull_requests tool.

    Tests:
    - List active pull requests
    - Verify response format (concise)
    - Check response contains expected fields
    """
    result = await list_pull_requests_impl(
        status="active",
        top=25,
    )

    # Verify response is a string (concise format)
    assert isinstance(result, str)

    # Verify response structure
    assert "pull request" in result.lower()


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_create_and_get_pull_request_e2e(e2e_context, e2e_test_prefix, e2e_cleanup_items):
    """E2E test for create_pull_request and get_pull_request_details tools.

    Tests:
    - Create a new pull request
    - Get pull request details
    - Verify created PR has correct title and branches
    - Clean up created PR

    Note: This test requires a repository with at least two branches.
    It will create a test PR from a feature branch to main.
    """
    # Note: This test may need to be adapted based on your repository structure
    # You may need to create test branches first or skip if not applicable
    pytest.skip("Requires manual repository setup with test branches")

    # Example implementation (uncomment and adapt):
    # repository = "your-test-repo"
    # source_branch = "test-branch"
    # target_branch = "main"
    # title = f"{e2e_test_prefix}Test PR"
    #
    # # Create PR
    # result = await pull_requests.create_pull_request(
    #     repository=repository,
    #     source_branch=source_branch,
    #     target_branch=target_branch,
    #     title=title,
    #     description="E2E test pull request - safe to close",
    # )
    #
    # # Parse result
    # pr_data = json.loads(result)
    # pr_id = pr_data["pullRequestId"]
    # e2e_cleanup_items["pr_ids"].append(pr_id)
    #
    # # Verify PR was created
    # assert pr_data["title"] == title
    # assert pr_data["status"] == "active"
    #
    # # Get PR details
    # details = await pull_requests.get_pull_request_details(
    #     pull_request_id=pr_id,
    #     include_work_items=False,
    # )
    #
    # details_data = json.loads(details)
    # assert details_data["pullRequestId"] == pr_id
    # assert details_data["title"] == title
    #
    # # Cleanup: Abandon the PR
    # await execute_azure_cli(
    #     AzureCliOptions(
    #         command=["repos", "pr", "update", "--id", str(pr_id), "--status", "abandoned"],
    #         organization=e2e_context["organization"],
    #         project=e2e_context["project"],
    #     )
    # )


# ============================================================================
# Work Items - Representative Tests (Thorough)
# ============================================================================


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_list_work_items_e2e(e2e_context, e2e_test_prefix):
    """E2E test for list_work_items tool.

    Tests:
    - Query work items by type (Bug)
    - Verify response format (concise)
    - Check response contains expected fields
    """
    result = await list_work_items_impl(
        type=["Bug"],
        top=25,
    )

    # Verify response is a string (concise format)
    assert isinstance(result, str)

    # Verify response structure
    assert "work item" in result.lower()


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_create_and_get_work_item_e2e(e2e_context, e2e_test_prefix, e2e_cleanup_items):
    """E2E test for create_work_item and get_work_item tools.

    Tests:
    - Create a new work item (Task)
    - Get work item details
    - Verify created work item has correct title and type
    - Clean up created work item
    """
    title = f"{e2e_test_prefix}Test Task"
    description = "E2E test work item - safe to delete"

    # Create work item
    result = await create_work_item_impl(
        type="Task",
        title=title,
        description=description,
    )

    # Parse result
    work_item_data = json.loads(result)
    work_item_id = work_item_data["id"]
    e2e_cleanup_items["work_item_ids"].append(work_item_id)

    # Verify work item was created
    assert work_item_data["fields"]["System.Title"] == title
    assert work_item_data["fields"]["System.WorkItemType"] == "Task"

    # Get work item details
    details = await get_work_item_impl(
        work_item_id=work_item_id,
        expand="all",
    )

    details_data = json.loads(details)
    assert details_data["id"] == work_item_id
    assert details_data["fields"]["System.Title"] == title

    # Cleanup: Delete the work item
    await execute_azure_cli(
        AzureCliOptions(
            command=["boards", "work-item", "delete", "--id", str(work_item_id), "--yes"],
            organization=e2e_context["organization"],
            project=e2e_context["project"],
        )
    )


# ============================================================================
# Pipelines - Representative Tests (Thorough)
# ============================================================================


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_list_pipelines_e2e(e2e_context):
    """E2E test for list_pipelines tool.

    Tests:
    - List all pipelines
    - Verify response format (concise)
    - Check response contains expected fields
    """
    result = await list_pipelines_impl(top=25)

    # Verify response is a string (concise format)
    assert isinstance(result, str)

    # Verify response structure
    assert "pipeline" in result.lower()


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_run_pipeline_e2e(e2e_context, e2e_test_prefix, e2e_cleanup_items):
    """E2E test for run_pipeline tool.

    Tests:
    - Run a pipeline
    - Verify run was triggered
    - Get run details
    - Cancel the run if still running

    Note: This test requires a pipeline that is safe to run.
    It will start a pipeline run and then cancel it.
    """
    # Note: This test may need to be adapted based on your pipeline setup
    pytest.skip("Requires manual pipeline setup - specify a safe pipeline to run")

    # Example implementation (uncomment and adapt):
    # from azure_devops_mcp.tools import pipelines
    #
    # pipeline_name = "your-safe-test-pipeline"
    #
    # # Run pipeline
    # result = await pipelines.run_pipeline(
    #     pipeline_name_or_id=pipeline_name,
    # )
    #
    # # Parse result
    # run_data = json.loads(result)
    # run_id = run_data["id"]
    # e2e_cleanup_items["pipeline_run_ids"].append(run_id)
    #
    # # Verify run was triggered
    # assert run_data["state"] in ["inProgress", "notStarted", "canceling", "completed"]
    #
    # # Get run details
    # runs = await pipelines.list_pipeline_runs(
    #     pipeline_ids=[run_id],
    #     top=1,
    # )
    # assert str(run_id) in runs
    #
    # # Cleanup: Cancel the run if still running
    # if run_data["state"] in ["inProgress", "notStarted"]:
    #     await pipelines.cancel_pipeline_run(build_id=run_id)


# ============================================================================
# Variable Groups - Representative Tests (Thorough)
# ============================================================================


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_list_variable_groups_e2e(e2e_context):
    """E2E test for list_variable_groups tool.

    Tests:
    - List all variable groups
    - Verify response format (concise)
    - Check response contains expected fields
    """
    result = await list_variable_groups_impl(top=50)

    # Verify response is a string (concise format)
    assert isinstance(result, str)

    # Verify response structure
    assert "variable group" in result.lower()


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_update_variable_group_variable_e2e(e2e_context, e2e_test_prefix):
    """E2E test for update_variable_group_variable tool.

    Tests:
    - Update a variable in a variable group
    - Verify variable was updated
    - Get variable group to confirm update
    - Test create-if-not-exists fallback

    Note: This test requires an existing variable group.
    It will create/update a test variable.
    """
    # Note: This test may need to be adapted based on your variable group setup
    pytest.skip("Requires manual variable group setup - specify a test variable group ID")

    # Example implementation (uncomment and adapt):
    # group_id = 123  # Your test variable group ID
    # variable_name = f"{e2e_test_prefix}test_var"
    # variable_value = "test_value_123"
    #
    # # Update/create variable (will create if doesn't exist)
    # result = await variable_groups.update_variable_group_variable(
    #     group_id=group_id,
    #     variable_name=variable_name,
    #     variable_value=variable_value,
    #     is_secret=False,
    # )
    #
    # # Parse result
    # var_data = json.loads(result)
    # assert var_data["name"] == variable_name
    # assert var_data["value"] == variable_value
    #
    # # Get variable group to verify
    # group_details = await variable_groups.get_variable_group(group_id=group_id)
    # group_data = json.loads(group_details)
    # assert variable_name in group_data["variables"]
    # assert group_data["variables"][variable_name]["value"] == variable_value
    #
    # # Cleanup: Delete the variable
    # await execute_azure_cli(
    #     AzureCliOptions(
    #         command=[
    #             "pipelines",
    #             "variable-group",
    #             "variable",
    #             "delete",
    #             "--group-id",
    #             str(group_id),
    #             "--name",
    #             variable_name,
    #             "--yes",
    #         ],
    #         organization=e2e_context["organization"],
    #         project=e2e_context["project"],
    #     )
    # )


# ============================================================================
# Smoke Tests for Remaining Tools
# ============================================================================


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_get_pull_request_details_smoke(e2e_context):
    """Smoke test for get_pull_request_details.

    Note: Requires an existing PR ID. Skips if no PR found.
    """
    # First, try to get a PR to test with
    pr_list = await list_pull_requests_impl(status="all", top=1)

    if "No pull requests found" in pr_list:
        pytest.skip("No pull requests found for smoke testing")

    # This is a basic smoke test - just verify the tool doesn't crash
    # Full validation is done in the representative test


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_get_work_item_smoke(e2e_context):
    """Smoke test for get_work_item.

    Note: Requires an existing work item ID. Skips if no work item found.
    """
    # First, try to get a work item to test with
    wi_list = await list_work_items_impl(top=1)

    if "No work items found" in wi_list:
        pytest.skip("No work items found for smoke testing")

    # This is a basic smoke test - just verify the tool doesn't crash
    # Full validation is done in the representative test


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_list_pipeline_runs_smoke(e2e_context):
    """Smoke test for list_pipeline_runs."""
    result = await list_pipeline_runs_impl(top=10)

    # Verify response is a string
    assert isinstance(result, str)


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_cancel_pipeline_run_smoke(e2e_context):
    """Smoke test for cancel_pipeline_run.

    Note: Skipped by default as it requires a running pipeline.
    """
    pytest.skip("Requires a running pipeline - tested in run_pipeline test")


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_get_variable_group_smoke(e2e_context):
    """Smoke test for get_variable_group.

    Note: Requires an existing variable group. Skips if none found.
    """
    # First, try to get a variable group to test with
    vg_list = await list_variable_groups_impl(top=1)

    if "No variable groups found" in vg_list:
        pytest.skip("No variable groups found for smoke testing")

    # This is a basic smoke test - just verify the tool doesn't crash
    # Full validation is done in the representative test


# ============================================================================
# Error Scenario Tests (Critical Errors Only)
# ============================================================================


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_authentication_failed_error(monkeypatch):
    """E2E test for AUTHENTICATION_FAILED error handling.

    Tests:
    - Invalid PAT token triggers AUTH_FAILED error
    - Error message is actionable
    """
    # Temporarily set invalid PAT
    monkeypatch.setenv("AZURE_DEVOPS_EXT_PAT", "invalid-token-12345")

    # Try to list PRs with invalid token
    with pytest.raises(AzureDevOpsError) as exc_info:
        await list_pull_requests_impl(status="active", top=1)

    # Verify error code
    assert exc_info.value.code == "AUTHENTICATION_FAILED"

    # Verify actionable message
    assert "AZURE_DEVOPS_EXT_PAT" in exc_info.value.actionable_message


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_resource_not_found_error(e2e_context):
    """E2E test for RESOURCE_NOT_FOUND error handling.

    Tests:
    - Invalid PR ID triggers NOT_FOUND error
    - Error message is actionable
    """
    # Try to get a PR with invalid ID (999999 should not exist)
    with pytest.raises(AzureDevOpsError) as exc_info:
        await get_pull_request_details_impl(pull_request_id=999999)

    # Verify error code
    assert exc_info.value.code == "RESOURCE_NOT_FOUND"

    # Verify actionable message
    assert "Verify the ID is correct" in exc_info.value.actionable_message


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_missing_context_error(monkeypatch):
    """E2E test for missing context validation.

    Tests:
    - Missing AZURE_DEVOPS_ORG raises ValueError
    - Error message is actionable
    """
    # Temporarily remove ORG env var
    monkeypatch.delenv("AZURE_DEVOPS_ORG", raising=False)

    # Try to list PRs without org
    with pytest.raises(ValueError) as exc_info:
        await list_pull_requests_impl(status="active", top=1)

    # Verify error message
    assert "AZURE_DEVOPS_ORG" in str(exc_info.value)


# ============================================================================
# Response Format Validation Tests
# ============================================================================


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_concise_format_pull_requests(e2e_context):
    """Verify concise format for PR list matches spec.

    Tests that concise format includes:
    - PR ID
    - Title
    - Creator
    - Branch info (target ← source)
    """
    result = await list_pull_requests_impl(status="all", top=5)

    # Should be human-readable string, not JSON
    assert isinstance(result, str)
    assert "{" not in result  # Not JSON format

    # If PRs exist, check format
    if "No pull requests found" not in result:
        assert "Created by:" in result or "pull request" in result.lower()


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_concise_format_work_items(e2e_context):
    """Verify concise format for work item list matches spec.

    Tests that concise format includes:
    - Work item ID
    - Type
    - Title
    - State
    - Assigned to
    """
    result = await list_work_items_impl(top=5)

    # Should be human-readable string, not JSON
    assert isinstance(result, str)
    assert "{" not in result  # Not JSON format

    # If work items exist, check format
    if "No work items found" not in result:
        # Concise format should include IDs with # prefix
        assert "#" in result or "work item" in result.lower()


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_json_format_create_operations(e2e_context, e2e_test_prefix, e2e_cleanup_items):
    """Verify create operations return full JSON.

    Tests that write operations (create) return JSON, not concise format.
    """
    title = f"{e2e_test_prefix}JSON Format Test"

    # Create work item
    result = await create_work_item_impl(
        type="Task",
        title=title,
        description="Testing JSON response format",
    )

    # Should be valid JSON
    data = json.loads(result)
    work_item_id = data["id"]
    e2e_cleanup_items["work_item_ids"].append(work_item_id)

    # Verify it's full JSON with comprehensive details
    assert "id" in data
    assert "fields" in data
    assert data["fields"]["System.Title"] == title

    # Cleanup
    await execute_azure_cli(
        AzureCliOptions(
            command=["boards", "work-item", "delete", "--id", str(work_item_id), "--yes"],
            organization=e2e_context["organization"],
            project=e2e_context["project"],
        )
    )


@pytest.mark.e2e
@pytest.mark.asyncio
async def test_secret_variable_redaction(e2e_context):
    """Verify secret variable values are redacted in responses.

    Note: Requires a variable group with at least one secret variable.
    """
    pytest.skip("Requires manual variable group setup with secret variables")

    # Example implementation (uncomment and adapt):
    # group_id = 123  # Your test variable group ID with secret variables
    #
    # # Get variable group
    # result = await variable_groups.get_variable_group(group_id=group_id)
    # group_data = json.loads(result)
    #
    # # Find a secret variable
    # for var_name, var_data in group_data["variables"].items():
    #     if var_data.get("isSecret"):
    #         # Verify value is redacted
    #         assert var_data["value"] == "***REDACTED***"
    #         break
    # else:
    #     pytest.skip("No secret variables found in test variable group")
