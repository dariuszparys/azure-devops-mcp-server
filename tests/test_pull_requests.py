"""Tests for pull request tools."""

from unittest.mock import patch

import pytest

import azure_devops_mcp.tools.pull_requests as pr_tools

# Extract actual functions from FastMCP FunctionTool wrappers
create_pull_request = pr_tools.create_pull_request.fn
list_pull_requests = pr_tools.list_pull_requests.fn
get_pull_request_details = pr_tools.get_pull_request_details.fn


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pull_requests.execute_azure_cli")
@patch("azure_devops_mcp.tools.pull_requests.get_context")
async def test_create_pull_request_minimal(mock_get_context, mock_execute):
    """Test create_pull_request with minimal parameters."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {"pullRequestId": 123, "title": "Test PR"}

    # Call function
    result = await create_pull_request(
        repository="my-repo", source_branch="feature", title="Test PR"
    )

    # Verify execute_azure_cli was called correctly
    mock_execute.assert_called_once()
    call_args = mock_execute.call_args[0][0]

    assert call_args.command == [
        "repos",
        "pr",
        "create",
        "--repository",
        "my-repo",
        "--source-branch",
        "feature",
        "--title",
        "Test PR",
    ]
    assert '"pullRequestId": 123' in result


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pull_requests.execute_azure_cli")
@patch("azure_devops_mcp.tools.pull_requests.get_context")
async def test_create_pull_request_full(mock_get_context, mock_execute):
    """Test create_pull_request with all parameters."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {"pullRequestId": 456}

    # Call function
    await create_pull_request(
        repository="my-repo",
        source_branch="feature",
        title="Test PR",
        target_branch="main",
        description="Test description",
        reviewers=["user1", "user2"],
        work_items=[1, 2, 3],
        auto_complete=True,
        squash=True,
        delete_source_branch=True,
    )

    # Verify command includes all optional params
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert "--target-branch" in command
    assert "--description" in command
    assert "--reviewers" in command
    assert "user1" in command
    assert "user2" in command
    assert "--work-items" in command
    assert "1" in command
    assert "--auto-complete" in command
    assert "--squash" in command
    assert "--delete-source-branch" in command


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pull_requests.execute_azure_cli")
@patch("azure_devops_mcp.tools.pull_requests.get_context")
async def test_list_pull_requests_minimal(mock_get_context, mock_execute):
    """Test list_pull_requests with default parameters."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = [
        {"pullRequestId": 1, "title": "PR 1"},
        {"pullRequestId": 2, "title": "PR 2"},
    ]

    # Call function
    result = await list_pull_requests()

    # Verify command
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert command[:3] == ["repos", "pr", "list"]
    assert "--status" in command
    assert "active" in command
    assert "--top" in command
    assert "25" in command
    assert "## Pull Requests (2)" in result


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pull_requests.execute_azure_cli")
@patch("azure_devops_mcp.tools.pull_requests.get_context")
async def test_list_pull_requests_with_filters(mock_get_context, mock_execute):
    """Test list_pull_requests with all filters."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = []

    # Call function
    await list_pull_requests(
        repository="repo1",
        creator="user1",
        reviewer="user2",
        source_branch="feature",
        target_branch="main",
        status="completed",
        top=50,
        skip=10,
    )

    # Verify command includes all filters
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert "--repository" in command
    assert "repo1" in command
    assert "--creator" in command
    assert "user1" in command
    assert "--reviewer" in command
    assert "user2" in command
    assert "--source-branch" in command
    assert "feature" in command
    assert "--target-branch" in command
    assert "main" in command
    assert "--status" in command
    assert "completed" in command
    assert "--top" in command
    assert "50" in command
    assert "--skip" in command
    assert "10" in command


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pull_requests.execute_azure_cli")
@patch("azure_devops_mcp.tools.pull_requests.get_context")
async def test_get_pull_request_details_basic(mock_get_context, mock_execute):
    """Test get_pull_request_details without optional includes."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {"pullRequestId": 123, "title": "Test PR"}

    # Call function
    result = await get_pull_request_details(pull_request_id=123)

    # Verify only one call made (no work items)
    assert mock_execute.call_count == 1
    call_args = mock_execute.call_args[0][0]

    assert call_args.command == ["repos", "pr", "show", "--id", "123"]
    assert '"pullRequestId": 123' in result


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pull_requests.execute_azure_cli")
@patch("azure_devops_mcp.tools.pull_requests.get_context")
async def test_get_pull_request_details_with_work_items(mock_get_context, mock_execute):
    """Test get_pull_request_details with work items included."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    # Mock returns for two calls
    mock_execute.side_effect = [
        {"pullRequestId": 123, "title": "Test PR"},
        [{"id": 1, "title": "Work Item 1"}],
    ]

    # Call function
    result = await get_pull_request_details(pull_request_id=123, include_work_items=True)

    # Verify two calls made
    assert mock_execute.call_count == 2

    # Check first call (PR details)
    first_call = mock_execute.call_args_list[0][0][0]
    assert first_call.command == ["repos", "pr", "show", "--id", "123"]

    # Check second call (work items)
    second_call = mock_execute.call_args_list[1][0][0]
    assert second_call.command == ["repos", "pr", "work-item", "list", "--id", "123"]

    # Verify work items added to result
    assert '"workItems"' in result


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pull_requests.get_context")
async def test_create_pull_request_missing_auth(mock_get_context):
    """Test create_pull_request fails with missing auth."""
    # Setup mock with no auth
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = False

    # Call should raise ValueError
    with pytest.raises(ValueError, match="PAT token not found"):
        await create_pull_request(repository="my-repo", source_branch="feature", title="Test PR")
