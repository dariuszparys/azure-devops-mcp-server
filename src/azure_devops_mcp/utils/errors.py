"""Error handling for Azure DevOps MCP server."""

from typing import Any


def parse_azure_cli_error(stderr: str, returncode: int) -> dict[str, str]:
    """Parse Azure CLI stderr and categorize error.

    Args:
        stderr: Error output from Azure CLI
        returncode: Process return code

    Returns:
        Dict with keys: code, message, actionable_message, details
    """
    stderr_lower = stderr.lower()

    # Azure CLI not installed
    if any(
        phrase in stderr_lower
        for phrase in [
            "az: command not found",
            "az: not found",
            "'az' is not recognized",
            "no such file or directory",
            "cannot find the path specified",
        ]
    ):
        return {
            "code": "CLI_NOT_INSTALLED",
            "message": "Azure CLI is not installed",
            "actionable_message": (
                "Install Azure CLI from "
                "https://learn.microsoft.com/cli/azure/install-azure-cli\n"
                "After installation, install the DevOps extension: "
                "az extension add --name azure-devops"
            ),
            "details": stderr,
        }

    # Azure DevOps extension not installed
    # Check for at least 2 of the 3 keywords to avoid false positives
    has_extension = "extension" in stderr_lower
    has_devops = "devops" in stderr_lower or "azure-devops" in stderr_lower
    has_not_installed = "not installed" in stderr_lower or "install" in stderr_lower
    keyword_count = sum([has_extension, has_devops, has_not_installed])

    if keyword_count >= 2:
        return {
            "code": "EXTENSION_NOT_INSTALLED",
            "message": "Azure DevOps extension is not installed",
            "actionable_message": "Install the extension: az extension add --name azure-devops",
            "details": stderr,
        }

    # Authentication errors
    if any(
        word in stderr_lower
        for word in ["authentication", "token", "unauthorized", "401", "not authorized"]
    ):
        return {
            "code": "AUTHENTICATION_FAILED",
            "message": "Azure DevOps PAT token not found or invalid",
            "actionable_message": (
                "Set AZURE_DEVOPS_EXT_PAT environment variable with a valid Personal Access Token"
            ),
            "details": stderr,
        }

    # Permission denied errors
    if "403" in stderr or "permission" in stderr_lower or "forbidden" in stderr_lower:
        return {
            "code": "PERMISSION_DENIED",
            "message": "Insufficient permissions to perform this operation",
            "actionable_message": (
                "Ensure your PAT has the required scopes: "
                "Code (Read & Write), Work Items (Read & Write), "
                "Build (Read & Execute), Release (Read, Write & Execute)"
            ),
            "details": stderr,
        }

    # Resource not found errors
    if any(
        word in stderr_lower
        for word in ["not found", "404", "does not exist", "could not be found"]
    ):
        return {
            "code": "RESOURCE_NOT_FOUND",
            "message": "Resource not found",
            "actionable_message": "Verify the ID is correct and you have access to the resource",
            "details": stderr,
        }

    # Rate limiting errors
    if any(
        word in stderr_lower
        for word in ["rate limit", "429", "too many requests", "exceeding usage"]
    ):
        return {
            "code": "RATE_LIMIT_EXCEEDED",
            "message": "Azure DevOps rate limit exceeded",
            "actionable_message": (
                "Wait before retrying. Azure DevOps limits: 200 TSTUs per 5-minute window"
            ),
            "details": stderr,
        }

    # Unknown error
    return {
        "code": "UNKNOWN_ERROR",
        "message": f"Azure CLI command failed with return code {returncode}",
        "actionable_message": "Check the error message above. Enable DEBUG=1 for more details",
        "details": stderr,
    }


class AzureDevOpsError(Exception):
    """Exception raised when Azure CLI command fails.

    Attributes:
        code: Error code (e.g., AUTHENTICATION_FAILED)
        message: Human-readable error message
        actionable_message: Guidance on how to fix the error
        details: Full stderr output from Azure CLI
        returncode: Process return code
    """

    def __init__(self, stderr: str, returncode: int = 1):
        """Initialize AzureDevOpsError from Azure CLI stderr.

        Args:
            stderr: Error output from Azure CLI
            returncode: Process return code
        """
        parsed = parse_azure_cli_error(stderr, returncode)
        self.code = parsed["code"]
        self.message = parsed["message"]
        self.actionable_message = parsed["actionable_message"]
        self.details = parsed["details"]
        self.returncode = returncode

        # Set exception message
        super().__init__(f"{self.code}: {self.message}\n{self.actionable_message}")

    def to_dict(self) -> dict[str, Any]:
        """Convert error to dictionary format.

        Returns:
            Error as dict with error, code, message, action, details keys
        """
        return {
            "error": True,
            "code": self.code,
            "message": self.message,
            "action": self.actionable_message,
            "details": self.details,
        }
