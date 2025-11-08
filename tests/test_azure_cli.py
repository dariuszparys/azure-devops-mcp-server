"""Tests for Azure CLI executor."""

import json
from unittest.mock import MagicMock, patch

import pytest

from azure_devops_mcp.utils.azure_cli import AzureCliOptions, execute_azure_cli
from azure_devops_mcp.utils.errors import AzureDevOpsError


@pytest.mark.asyncio
@patch("azure_devops_mcp.utils.azure_cli.subprocess.run")
async def test_execute_azure_cli_success(mock_run):
    """Test successful Azure CLI execution."""
    mock_run.return_value = MagicMock(
        returncode=0, stdout=json.dumps({"value": [{"id": 1}]}), stderr=""
    )

    options = AzureCliOptions(
        command=["repos", "pr", "list"],
        organization="https://dev.azure.com/test",
        project="test-project",
    )

    result = await execute_azure_cli(options)

    assert result["value"][0]["id"] == 1
    mock_run.assert_called_once()


@pytest.mark.asyncio
@patch("azure_devops_mcp.utils.azure_cli.subprocess.run")
async def test_execute_azure_cli_error(mock_run):
    """Test Azure CLI execution with error."""
    mock_run.return_value = MagicMock(
        returncode=401, stdout="", stderr="ERROR: Authentication failed"
    )

    options = AzureCliOptions(command=["repos", "pr", "list"], throw_on_error=True)

    with pytest.raises(AzureDevOpsError) as exc_info:
        await execute_azure_cli(options)

    assert exc_info.value.code == "AUTHENTICATION_FAILED"


@pytest.mark.asyncio
@patch("azure_devops_mcp.utils.azure_cli.subprocess.run")
async def test_execute_azure_cli_error_no_throw(mock_run):
    """Test Azure CLI execution with error but throw_on_error=False."""
    mock_run.return_value = MagicMock(returncode=404, stdout="", stderr="Not found")

    options = AzureCliOptions(command=["repos", "pr", "show"], throw_on_error=False)

    result = await execute_azure_cli(options)

    assert result is None


@pytest.mark.asyncio
@patch("azure_devops_mcp.utils.azure_cli.subprocess.run")
async def test_execute_azure_cli_empty_output(mock_run):
    """Test Azure CLI execution with empty output."""
    mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")

    options = AzureCliOptions(command=["repos", "pr", "list"])

    result = await execute_azure_cli(options)

    assert result is None


@pytest.mark.asyncio
@patch("azure_devops_mcp.utils.azure_cli.subprocess.run")
async def test_execute_azure_cli_adds_output_json(mock_run):
    """Test that --output json is added automatically."""
    mock_run.return_value = MagicMock(returncode=0, stdout="{}", stderr="")

    options = AzureCliOptions(command=["repos", "pr", "list"])

    await execute_azure_cli(options)

    # Check that --output json was added to command
    called_cmd = mock_run.call_args[0][0]
    assert "--output" in called_cmd
    assert "json" in called_cmd


def test_azure_cli_options_validation():
    """Test AzureCliOptions Pydantic validation."""
    # Valid options
    options = AzureCliOptions(command=["repos", "pr", "list"])
    assert options.command == ["repos", "pr", "list"]

    # Invalid: empty command
    with pytest.raises(Exception):  # Pydantic ValidationError
        AzureCliOptions(command=[])
