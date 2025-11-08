"""Tests for work item tools."""

from unittest.mock import patch

import pytest

import azure_devops_mcp.tools.work_items as wi_tools

# Extract actual functions from FastMCP FunctionTool wrappers
list_work_items = wi_tools.list_work_items.fn
get_work_item = wi_tools.get_work_item.fn
create_work_item = wi_tools.create_work_item.fn


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.work_items.execute_azure_cli")
@patch("azure_devops_mcp.tools.work_items.get_context")
async def test_list_work_items_with_wiql(mock_get_context, mock_execute):
    """Test list_work_items with custom WIQL query."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = [{"id": 1, "fields": {"System.Title": "Test"}}]

    # Call function with WIQL
    custom_wiql = "SELECT [System.Id] FROM WorkItems WHERE [System.Id] = 123"
    await list_work_items(wiql=custom_wiql)

    # Verify WIQL was used directly
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert command[:3] == ["boards", "query", "--wiql"]
    assert custom_wiql in command


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.work_items.execute_azure_cli")
@patch("azure_devops_mcp.tools.work_items.get_context")
async def test_list_work_items_build_wiql_single_type(mock_get_context, mock_execute):
    """Test list_work_items builds WIQL from single type filter."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = []

    # Call function with type filter
    await list_work_items(type=["Bug"])

    # Verify WIQL was built correctly
    call_args = mock_execute.call_args[0][0]
    wiql = call_args.command[-1]

    assert "[System.WorkItemType] = 'Bug'" in wiql
    assert "WHERE" in wiql
    assert "ORDER BY [System.Id] DESC" in wiql


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.work_items.execute_azure_cli")
@patch("azure_devops_mcp.tools.work_items.get_context")
async def test_list_work_items_build_wiql_multiple_types(mock_get_context, mock_execute):
    """Test list_work_items builds WIQL with multiple types."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = []

    # Call function with multiple types
    await list_work_items(type=["Bug", "Task", "User Story"])

    # Verify WIQL has OR conditions for types
    call_args = mock_execute.call_args[0][0]
    wiql = call_args.command[-1]

    assert "[System.WorkItemType] = 'Bug'" in wiql
    assert "[System.WorkItemType] = 'Task'" in wiql
    assert "[System.WorkItemType] = 'User Story'" in wiql
    assert " OR " in wiql


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.work_items.execute_azure_cli")
@patch("azure_devops_mcp.tools.work_items.get_context")
async def test_list_work_items_build_wiql_all_filters(mock_get_context, mock_execute):
    """Test list_work_items builds WIQL with all filter types."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = []

    # Call function with all filters
    await list_work_items(
        type=["Bug", "Task"],
        state=["Active", "New"],
        assigned_to="user@example.com",
        area_path="Project\\Area",
        iteration_path="Project\\Sprint 1",
        top=100,
    )

    # Verify WIQL has all conditions
    call_args = mock_execute.call_args[0][0]
    wiql = call_args.command[-1]

    # Type conditions
    assert "[System.WorkItemType] = 'Bug'" in wiql
    assert "[System.WorkItemType] = 'Task'" in wiql

    # State conditions
    assert "[System.State] = 'Active'" in wiql
    assert "[System.State] = 'New'" in wiql

    # Other filters
    assert "[System.AssignedTo] = 'user@example.com'" in wiql
    assert "[System.AreaPath] = 'Project\\Area'" in wiql
    assert "[System.IterationPath] = 'Project\\Sprint 1'" in wiql

    # AND operator between different filter types
    assert " AND " in wiql


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.work_items.execute_azure_cli")
@patch("azure_devops_mcp.tools.work_items.get_context")
async def test_list_work_items_no_filters(mock_get_context, mock_execute):
    """Test list_work_items with no filters builds basic WIQL."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = []

    # Call function with no filters
    await list_work_items()

    # Verify basic WIQL was built
    call_args = mock_execute.call_args[0][0]
    wiql = call_args.command[-1]

    assert "SELECT [System.Id], [System.Title], [System.State] FROM WorkItems" in wiql
    assert "WHERE" not in wiql
    assert "ORDER BY [System.Id] DESC" in wiql


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.work_items.execute_azure_cli")
@patch("azure_devops_mcp.tools.work_items.get_context")
async def test_get_work_item(mock_get_context, mock_execute):
    """Test get_work_item."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {"id": 123, "fields": {"System.Title": "Test Work Item"}}

    # Call function
    result = await get_work_item(work_item_id=123, expand="all")

    # Verify command
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert command == ["boards", "work-item", "show", "--id", "123", "--expand", "all"]
    assert '"id": 123' in result


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.work_items.execute_azure_cli")
@patch("azure_devops_mcp.tools.work_items.get_context")
async def test_create_work_item_minimal(mock_get_context, mock_execute):
    """Test create_work_item with minimal parameters."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {"id": 456, "fields": {}}

    # Call function
    result = await create_work_item(type="Bug", title="Test Bug")

    # Verify command
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert command[:5] == ["boards", "work-item", "create", "--title", "Test Bug"]
    assert "--type" in command
    assert "Bug" in command
    assert '"id": 456' in result


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.work_items.execute_azure_cli")
@patch("azure_devops_mcp.tools.work_items.get_context")
async def test_create_work_item_with_custom_fields(mock_get_context, mock_execute):
    """Test create_work_item with custom fields."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {"id": 789}

    # Call function with custom fields
    await create_work_item(
        type="Task",
        title="Test Task",
        description="Description",
        assigned_to="user@example.com",
        area_path="Project\\Area",
        iteration_path="Project\\Sprint 1",
        state="Active",
        fields={"Custom.Field1": "Value1", "Custom.Field2": "Value2"},
    )

    # Verify command includes all standard fields
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert "--description" in command
    assert "Description" in command
    assert "--assigned-to" in command
    assert "user@example.com" in command
    assert "--area" in command
    assert "Project\\Area" in command
    assert "--iteration" in command
    assert "Project\\Sprint 1" in command
    assert "--state" in command
    assert "Active" in command

    # Verify custom fields are included
    assert "--fields" in command
    # Find all --fields arguments
    fields_values = []
    for i, arg in enumerate(command):
        if arg == "--fields" and i + 1 < len(command):
            fields_values.append(command[i + 1])

    assert "Custom.Field1=Value1" in fields_values
    assert "Custom.Field2=Value2" in fields_values
