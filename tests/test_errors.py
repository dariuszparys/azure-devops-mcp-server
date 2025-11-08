"""Tests for error handling."""

from azure_devops_mcp.utils.errors import AzureDevOpsError, parse_azure_cli_error


def test_parse_authentication_error():
    """Test parsing authentication error."""
    stderr = "ERROR: Authentication failed. Check your credentials."
    result = parse_azure_cli_error(stderr, 401)

    assert result["code"] == "AUTHENTICATION_FAILED"
    assert "PAT" in result["actionable_message"]


def test_parse_permission_error():
    """Test parsing permission denied error."""
    stderr = "ERROR: 403 Forbidden - insufficient permissions"
    result = parse_azure_cli_error(stderr, 403)

    assert result["code"] == "PERMISSION_DENIED"
    assert "scopes" in result["actionable_message"]


def test_parse_not_found_error():
    """Test parsing resource not found error."""
    stderr = "ERROR: Resource not found. The specified resource does not exist."
    result = parse_azure_cli_error(stderr, 404)

    assert result["code"] == "RESOURCE_NOT_FOUND"
    assert "Verify" in result["actionable_message"]


def test_parse_rate_limit_error():
    """Test parsing rate limit error."""
    stderr = "ERROR: Rate limit exceeded. Too many requests."
    result = parse_azure_cli_error(stderr, 429)

    assert result["code"] == "RATE_LIMIT_EXCEEDED"
    assert "Wait" in result["actionable_message"]


def test_parse_unknown_error():
    """Test parsing unknown error."""
    stderr = "ERROR: Something unexpected happened"
    result = parse_azure_cli_error(stderr, 1)

    assert result["code"] == "UNKNOWN_ERROR"
    assert result["details"] == stderr


def test_azure_devops_error_initialization():
    """Test AzureDevOpsError initialization."""
    stderr = "ERROR: Authentication failed"
    error = AzureDevOpsError(stderr, 401)

    assert error.code == "AUTHENTICATION_FAILED"
    assert error.message
    assert error.actionable_message
    assert error.returncode == 401
    assert "AUTHENTICATION_FAILED" in str(error)


def test_azure_devops_error_to_dict():
    """Test converting error to dictionary."""
    stderr = "ERROR: Not found"
    error = AzureDevOpsError(stderr, 404)

    error_dict = error.to_dict()

    assert error_dict["error"] is True
    assert error_dict["code"] == "RESOURCE_NOT_FOUND"
    assert "message" in error_dict
    assert "action" in error_dict


def test_parse_cli_not_installed_error():
    """Test parsing CLI not installed error."""
    stderr = "bash: az: command not found"
    result = parse_azure_cli_error(stderr, 127)

    assert result["code"] == "CLI_NOT_INSTALLED"
    assert "Install Azure CLI" in result["actionable_message"]
    assert "https://learn.microsoft.com" in result["actionable_message"]


def test_parse_cli_not_installed_windows():
    """Test parsing CLI not installed error on Windows."""
    stderr = "'az' is not recognized as an internal or external command"
    result = parse_azure_cli_error(stderr, 1)

    assert result["code"] == "CLI_NOT_INSTALLED"
    assert "Install Azure CLI" in result["actionable_message"]


def test_parse_extension_not_installed_error():
    """Test parsing extension not installed error."""
    stderr = (
        "The extension 'azure-devops' is not installed. Run 'az extension add --name azure-devops'"
    )
    result = parse_azure_cli_error(stderr, 2)

    assert result["code"] == "EXTENSION_NOT_INSTALLED"
    assert "az extension add" in result["actionable_message"]


def test_parse_extension_not_installed_multiple_keywords():
    """Test extension error detection with multiple keywords."""
    stderr = "ERROR: az devops extension not installed"
    result = parse_azure_cli_error(stderr, 1)

    assert result["code"] == "EXTENSION_NOT_INSTALLED"
    assert "extension" in result["message"].lower()


def test_parse_extension_not_false_positive():
    """Test that extension detection doesn't trigger on unrelated errors."""
    # Only has 1 keyword (extension), should not match
    stderr = "ERROR: File extension is wrong"
    result = parse_azure_cli_error(stderr, 1)

    assert result["code"] != "EXTENSION_NOT_INSTALLED"
