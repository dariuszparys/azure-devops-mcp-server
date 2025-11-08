"""Tests for startup validation."""

from unittest.mock import Mock, patch

import pytest

from azure_devops_mcp.utils.startup import validate_startup


@pytest.mark.asyncio
@patch("subprocess.run")
async def test_validate_startup_success(mock_run):
    """Test successful startup validation."""
    # Mock Azure CLI version check
    cli_result = Mock()
    cli_result.returncode = 0
    cli_result.stdout = "azure-cli 2.50.0\n"

    # Mock extension list check
    ext_result = Mock()
    ext_result.returncode = 0
    ext_result.stdout = '[{"name": "azure-devops", "version": "0.26.0"}]'

    mock_run.side_effect = [cli_result, ext_result]

    result = await validate_startup()

    assert result["cli_installed"] is True
    assert result["cli_version"] == "2.50.0"
    assert result["extension_installed"] is True
    assert len(result["errors"]) == 0
    assert len(result["warnings"]) == 0


@pytest.mark.asyncio
@patch("subprocess.run")
async def test_validate_startup_cli_not_installed(mock_run):
    """Test startup validation when CLI is not installed."""
    mock_run.side_effect = FileNotFoundError("az: command not found")

    result = await validate_startup()

    assert result["cli_installed"] is False
    assert result["cli_version"] is None
    assert result["extension_installed"] is False
    assert len(result["errors"]) == 1
    assert "not found" in result["errors"][0].lower()


@pytest.mark.asyncio
@patch("subprocess.run")
async def test_validate_startup_extension_not_installed(mock_run):
    """Test startup validation when extension is not installed."""
    # Mock Azure CLI version check (success)
    cli_result = Mock()
    cli_result.returncode = 0
    cli_result.stdout = "azure-cli 2.50.0\n"

    # Mock extension list check (no azure-devops extension)
    ext_result = Mock()
    ext_result.returncode = 0
    ext_result.stdout = '[{"name": "other-extension", "version": "1.0.0"}]'

    mock_run.side_effect = [cli_result, ext_result]

    result = await validate_startup()

    assert result["cli_installed"] is True
    assert result["extension_installed"] is False
    assert len(result["warnings"]) >= 1
    assert any("extension" in w.lower() for w in result["warnings"])


@pytest.mark.asyncio
@patch("subprocess.run")
async def test_validate_startup_cli_command_failed(mock_run):
    """Test startup validation when CLI command fails."""
    cli_result = Mock()
    cli_result.returncode = 1
    cli_result.stdout = ""

    mock_run.return_value = cli_result

    result = await validate_startup()

    assert result["cli_installed"] is False
    assert len(result["errors"]) == 1
    assert "failed" in result["errors"][0].lower()


@pytest.mark.asyncio
@patch("subprocess.run")
async def test_validate_startup_cli_timeout(mock_run):
    """Test startup validation when CLI check times out."""
    import subprocess

    mock_run.side_effect = subprocess.TimeoutExpired(cmd="az --version", timeout=5)

    result = await validate_startup()

    assert result["cli_installed"] is False
    assert len(result["warnings"]) >= 1
    assert any("timed out" in w.lower() for w in result["warnings"])


@pytest.mark.asyncio
@patch("subprocess.run")
async def test_validate_startup_extension_list_timeout(mock_run):
    """Test startup validation when extension check times out."""
    import subprocess

    # Mock Azure CLI version check (success)
    cli_result = Mock()
    cli_result.returncode = 0
    cli_result.stdout = "azure-cli 2.50.0\n"

    # Mock extension list timeout
    mock_run.side_effect = [
        cli_result,
        subprocess.TimeoutExpired(cmd="az extension list", timeout=5),
    ]

    result = await validate_startup()

    assert result["cli_installed"] is True
    assert result["extension_installed"] is False
    assert len(result["warnings"]) >= 1
    assert any("timed out" in w.lower() for w in result["warnings"])


@pytest.mark.asyncio
@patch("subprocess.run")
async def test_validate_startup_extension_invalid_json(mock_run):
    """Test startup validation when extension list returns invalid JSON."""
    # Mock Azure CLI version check (success)
    cli_result = Mock()
    cli_result.returncode = 0
    cli_result.stdout = "azure-cli 2.50.0\n"

    # Mock extension list check (invalid JSON)
    ext_result = Mock()
    ext_result.returncode = 0
    ext_result.stdout = "not valid json"

    mock_run.side_effect = [cli_result, ext_result]

    result = await validate_startup()

    assert result["cli_installed"] is True
    assert result["extension_installed"] is False
    assert len(result["warnings"]) >= 1
    assert any("parse" in w.lower() for w in result["warnings"])
