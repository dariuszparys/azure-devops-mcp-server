"""Tests for variable group tools."""

from unittest.mock import patch

import pytest

import azure_devops_mcp.tools.variable_groups as vg_tools
from azure_devops_mcp.utils.errors import AzureDevOpsError

# Extract actual functions from FastMCP FunctionTool wrappers
list_variable_groups = vg_tools.list_variable_groups.fn
get_variable_group = vg_tools.get_variable_group.fn
update_variable_group_variable = vg_tools.update_variable_group_variable.fn


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.variable_groups.execute_azure_cli")
@patch("azure_devops_mcp.tools.variable_groups.get_context")
async def test_list_variable_groups_minimal(mock_get_context, mock_execute):
    """Test list_variable_groups with default parameters."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = [
        {"id": 1, "name": "Group 1", "variables": {}},
        {"id": 2, "name": "Group 2", "variables": {"var1": {}}},
    ]

    # Call function
    result = await list_variable_groups()

    # Verify command
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert command[:3] == ["pipelines", "variable-group", "list"]
    assert "--top" in command
    assert "50" in command
    assert "## Variable Groups (2)" in result


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.variable_groups.execute_azure_cli")
@patch("azure_devops_mcp.tools.variable_groups.get_context")
async def test_list_variable_groups_with_filters(mock_get_context, mock_execute):
    """Test list_variable_groups with filters."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = []

    # Call function
    await list_variable_groups(group_name="MyGroup", action_filter="manage", top=100)

    # Verify command includes filters
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert "--group-name" in command
    assert "MyGroup" in command
    assert "--action-filter" in command
    assert "manage" in command
    assert "--top" in command
    assert "100" in command


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.variable_groups.execute_azure_cli")
@patch("azure_devops_mcp.tools.variable_groups.get_context")
async def test_get_variable_group_no_secrets(mock_get_context, mock_execute):
    """Test get_variable_group with non-secret variables."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {
        "id": 123,
        "name": "MyGroup",
        "variables": {
            "var1": {"value": "value1", "isSecret": False},
            "var2": {"value": "value2", "isSecret": False},
        },
    }

    # Call function
    result = await get_variable_group(group_id=123)

    # Verify non-secret values are NOT redacted
    assert '"value": "value1"' in result
    assert '"value": "value2"' in result
    assert "***REDACTED***" not in result


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.variable_groups.execute_azure_cli")
@patch("azure_devops_mcp.tools.variable_groups.get_context")
async def test_get_variable_group_with_secrets(mock_get_context, mock_execute):
    """Test get_variable_group redacts secret variables."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {
        "id": 123,
        "name": "MyGroup",
        "variables": {
            "publicVar": {"value": "publicValue", "isSecret": False},
            "secretVar": {"value": "secretValue", "isSecret": True},
            "anotherSecret": {"value": "anotherSecretValue", "isSecret": True},
        },
    }

    # Call function
    result = await get_variable_group(group_id=123)

    # Verify public values are not redacted
    assert '"value": "publicValue"' in result

    # Verify secret values ARE redacted
    assert "***REDACTED***" in result
    assert '"value": "secretValue"' not in result
    assert '"value": "anotherSecretValue"' not in result


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.variable_groups.execute_azure_cli")
@patch("azure_devops_mcp.tools.variable_groups.get_context")
async def test_update_variable_group_variable_update_success(mock_get_context, mock_execute):
    """Test update_variable_group_variable updates existing variable."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    # Update succeeds
    mock_execute.return_value = {"name": "myVar", "value": "newValue", "isSecret": False}

    # Call function
    result = await update_variable_group_variable(
        group_id=123, variable_name="myVar", variable_value="newValue", is_secret=False
    )

    # Verify update was called (not create)
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert "update" in command
    assert "create" not in command
    assert "--group-id" in command
    assert "123" in command
    assert "--name" in command
    assert "myVar" in command
    assert "--value" in command
    assert "newValue" in command
    assert '"value": "newValue"' in result


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.variable_groups.execute_azure_cli")
@patch("azure_devops_mcp.tools.variable_groups.get_context")
async def test_update_variable_group_variable_create_on_not_found(mock_get_context, mock_execute):
    """Test update_variable_group_variable creates when variable doesn't exist."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    # First call (update) fails with RESOURCE_NOT_FOUND
    # Second call (create) succeeds
    mock_execute.side_effect = [
        AzureDevOpsError("Variable not found", 404),
        {"name": "newVar", "value": "value", "isSecret": False},
    ]

    # Call function
    result = await update_variable_group_variable(
        group_id=123, variable_name="newVar", variable_value="value", is_secret=False
    )

    # Verify both update and create were attempted
    assert mock_execute.call_count == 2

    # First call should be update
    first_call = mock_execute.call_args_list[0][0][0]
    assert "update" in first_call.command

    # Second call should be create
    second_call = mock_execute.call_args_list[1][0][0]
    assert "create" in second_call.command
    assert '"value": "value"' in result


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.variable_groups.execute_azure_cli")
@patch("azure_devops_mcp.tools.variable_groups.get_context")
async def test_update_variable_group_variable_secret_redacted(mock_get_context, mock_execute):
    """Test update_variable_group_variable redacts secret values in response."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    # Update succeeds with secret value
    mock_execute.return_value = {
        "name": "secretVar",
        "value": "actualSecretValue",
        "isSecret": True,
    }

    # Call function with is_secret=True
    result = await update_variable_group_variable(
        group_id=123, variable_name="secretVar", variable_value="actualSecretValue", is_secret=True
    )

    # Verify secret value is redacted in response
    assert "***REDACTED***" in result
    assert '"value": "actualSecretValue"' not in result


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.variable_groups.execute_azure_cli")
@patch("azure_devops_mcp.tools.variable_groups.get_context")
async def test_update_variable_group_variable_other_error_raised(mock_get_context, mock_execute):
    """Test update_variable_group_variable raises non-RESOURCE_NOT_FOUND errors."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    # Update fails with PERMISSION_DENIED (not RESOURCE_NOT_FOUND)
    permission_error = AzureDevOpsError("Permission denied", 403)
    permission_error.code = "PERMISSION_DENIED"
    mock_execute.side_effect = permission_error

    # Call function should raise the error
    with pytest.raises(AzureDevOpsError) as exc_info:
        await update_variable_group_variable(
            group_id=123, variable_name="myVar", variable_value="value", is_secret=False
        )

    assert exc_info.value.code == "PERMISSION_DENIED"

    # Verify create was NOT attempted
    assert mock_execute.call_count == 1


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.variable_groups.execute_azure_cli")
@patch("azure_devops_mcp.tools.variable_groups.get_context")
async def test_update_variable_group_variable_secret_flag_passed(mock_get_context, mock_execute):
    """Test update_variable_group_variable passes secret flag correctly."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {"name": "var", "value": "val"}

    # Call with is_secret=True
    await update_variable_group_variable(
        group_id=123, variable_name="var", variable_value="val", is_secret=True
    )

    # Verify --secret true is in command
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert "--secret" in command
    assert "true" in command

    # Reset mock
    mock_execute.reset_mock()
    mock_execute.return_value = {"name": "var", "value": "val"}

    # Call with is_secret=False
    await update_variable_group_variable(
        group_id=123, variable_name="var", variable_value="val", is_secret=False
    )

    # Verify --secret false is in command
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert "--secret" in command
    assert "false" in command
