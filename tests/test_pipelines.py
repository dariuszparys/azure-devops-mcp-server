"""Tests for pipeline tools."""

from unittest.mock import patch

import pytest

import azure_devops_mcp.tools.pipelines as pipeline_tools

# Extract actual functions from FastMCP FunctionTool wrappers
list_pipelines = pipeline_tools.list_pipelines.fn
run_pipeline = pipeline_tools.run_pipeline.fn
list_pipeline_runs = pipeline_tools.list_pipeline_runs.fn
cancel_pipeline_run = pipeline_tools.cancel_pipeline_run.fn


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pipelines.execute_azure_cli")
@patch("azure_devops_mcp.tools.pipelines.get_context")
async def test_list_pipelines_minimal(mock_get_context, mock_execute):
    """Test list_pipelines with default parameters."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = [{"id": 1, "name": "Pipeline 1"}]

    # Call function
    result = await list_pipelines()

    # Verify command
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert command[:2] == ["pipelines", "list"]
    assert "--top" in command
    assert "50" in command
    assert "## Pipelines (1)" in result


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pipelines.execute_azure_cli")
@patch("azure_devops_mcp.tools.pipelines.get_context")
async def test_list_pipelines_with_filters(mock_get_context, mock_execute):
    """Test list_pipelines with filters."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = []

    # Call function
    await list_pipelines(name_filter="CI", folder_path="/builds", top=100)

    # Verify command includes filters
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert "--name" in command
    assert "CI" in command
    assert "--folder-path" in command
    assert "/builds" in command
    assert "--top" in command
    assert "100" in command


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pipelines.execute_azure_cli")
@patch("azure_devops_mcp.tools.pipelines.get_context")
async def test_run_pipeline_with_id(mock_get_context, mock_execute):
    """Test run_pipeline using pipeline ID."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {"id": 123, "buildNumber": "20230101.1"}

    # Call function with ID
    result = await run_pipeline(pipeline_id=42)

    # Verify command uses ID
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert "--id" in command
    assert "42" in command
    assert "--name" not in command
    assert '"id": 123' in result


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pipelines.execute_azure_cli")
@patch("azure_devops_mcp.tools.pipelines.get_context")
async def test_run_pipeline_with_name(mock_get_context, mock_execute):
    """Test run_pipeline using pipeline name."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {"id": 456}

    # Call function with name only
    await run_pipeline(pipeline_name="CI-Pipeline")

    # Verify command uses name
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert "--name" in command
    assert "CI-Pipeline" in command
    assert "--id" not in command


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pipelines.execute_azure_cli")
@patch("azure_devops_mcp.tools.pipelines.get_context")
async def test_run_pipeline_id_takes_precedence(mock_get_context, mock_execute):
    """Test run_pipeline ID takes precedence over name."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {"id": 789}

    # Call function with both ID and name
    await run_pipeline(pipeline_id=42, pipeline_name="CI-Pipeline")

    # Verify command uses ID, not name
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert "--id" in command
    assert "42" in command
    assert "--name" not in command


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pipelines.execute_azure_cli")
@patch("azure_devops_mcp.tools.pipelines.get_context")
async def test_run_pipeline_with_parameters(mock_get_context, mock_execute):
    """Test run_pipeline with parameters dict."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {"id": 999}

    # Call function with parameters
    await run_pipeline(pipeline_id=42, parameters={"environment": "prod", "version": "1.0.0"})

    # Verify parameters converted to key=value format
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    # Find all --parameters arguments
    param_values = []
    for i, arg in enumerate(command):
        if arg == "--parameters" and i + 1 < len(command):
            param_values.append(command[i + 1])

    assert "environment=prod" in param_values
    assert "version=1.0.0" in param_values


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pipelines.execute_azure_cli")
@patch("azure_devops_mcp.tools.pipelines.get_context")
async def test_run_pipeline_with_variables(mock_get_context, mock_execute):
    """Test run_pipeline with variables dict."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {"id": 888}

    # Call function with variables
    await run_pipeline(pipeline_id=42, variables={"DEBUG": "true", "TIMEOUT": "300"})

    # Verify variables converted to key=value format
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    # Find all --variables arguments
    var_values = []
    for i, arg in enumerate(command):
        if arg == "--variables" and i + 1 < len(command):
            var_values.append(command[i + 1])

    assert "DEBUG=true" in var_values
    assert "TIMEOUT=300" in var_values


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pipelines.execute_azure_cli")
@patch("azure_devops_mcp.tools.pipelines.get_context")
async def test_run_pipeline_full(mock_get_context, mock_execute):
    """Test run_pipeline with all parameters."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {"id": 777}

    # Call function with all parameters
    await run_pipeline(
        pipeline_id=42,
        branch="main",
        commit_id="abc123",
        parameters={"param1": "value1"},
        variables={"var1": "val1"},
    )

    # Verify command includes all parameters
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert "--branch" in command
    assert "main" in command
    assert "--commit-id" in command
    assert "abc123" in command


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pipelines.execute_azure_cli")
@patch("azure_devops_mcp.tools.pipelines.get_context")
async def test_list_pipeline_runs_minimal(mock_get_context, mock_execute):
    """Test list_pipeline_runs with default parameters."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = []

    # Call function
    await list_pipeline_runs()

    # Verify command
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert command[:3] == ["pipelines", "runs", "list"]
    assert "--status" in command
    assert "all" in command
    assert "--top" in command
    assert "25" in command


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pipelines.execute_azure_cli")
@patch("azure_devops_mcp.tools.pipelines.get_context")
async def test_list_pipeline_runs_with_filters(mock_get_context, mock_execute):
    """Test list_pipeline_runs with all filters."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = []

    # Call function
    await list_pipeline_runs(
        pipeline_ids=[1, 2, 3],
        branch="main",
        status="completed",
        result="succeeded",
        top=50,
        reason="pullRequest",
    )

    # Verify command includes all filters
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert "--pipeline-ids" in command
    assert "1" in command
    assert "2" in command
    assert "3" in command
    assert "--branch" in command
    assert "main" in command
    assert "--status" in command
    assert "completed" in command
    assert "--result" in command
    assert "succeeded" in command
    assert "--top" in command
    assert "50" in command
    assert "--reason" in command
    assert "pullRequest" in command


@pytest.mark.asyncio
@patch("azure_devops_mcp.tools.pipelines.execute_azure_cli")
@patch("azure_devops_mcp.tools.pipelines.get_context")
async def test_cancel_pipeline_run(mock_get_context, mock_execute):
    """Test cancel_pipeline_run."""
    # Setup mocks
    mock_get_context.return_value.organization = "https://dev.azure.com/test"
    mock_get_context.return_value.project = "test-project"
    mock_get_context.return_value.authenticated = True

    mock_execute.return_value = {"id": 123, "status": "cancelling"}

    # Call function
    result = await cancel_pipeline_run(build_id=123)

    # Verify command
    call_args = mock_execute.call_args[0][0]
    command = call_args.command

    assert command == ["pipelines", "build", "cancel", "--build-id", "123"]
    assert '"id": 123' in result
    assert '"status": "cancelling"' in result
