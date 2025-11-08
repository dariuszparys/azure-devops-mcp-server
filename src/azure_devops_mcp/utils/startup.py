"""Startup validation for Azure DevOps MCP server."""

import json
import logging
import subprocess
from typing import Any

logger = logging.getLogger("azure_devops_mcp.startup")


async def validate_startup() -> dict[str, Any]:
    """Validate Azure CLI and DevOps extension on startup.

    This function performs non-blocking validation checks and logs warnings
    for any issues found. It does not fail the server startup.

    Returns:
        Dict with keys:
            - cli_installed: bool
            - cli_version: str | None
            - extension_installed: bool
            - warnings: list[str]
            - errors: list[str]
    """
    result = {
        "cli_installed": False,
        "cli_version": None,
        "extension_installed": False,
        "warnings": [],
        "errors": [],
    }

    # Check Azure CLI installation
    logger.info("Checking Azure CLI installation...")
    try:
        cli_result = subprocess.run(
            ["az", "--version"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )

        if cli_result.returncode == 0:
            result["cli_installed"] = True
            # Parse version from output (first line usually contains "azure-cli X.Y.Z")
            version_line = cli_result.stdout.split("\n")[0]
            if "azure-cli" in version_line:
                version = version_line.split()[-1] if version_line.split() else "unknown"
                result["cli_version"] = version
                logger.info(f"Azure CLI version: {version}")
        else:
            result["errors"].append("Azure CLI command failed")
            logger.error(
                "Azure CLI command failed. "
                "Install from https://learn.microsoft.com/cli/azure/install-azure-cli"
            )

    except FileNotFoundError:
        result["errors"].append("Azure CLI not found")
        logger.error(
            "Azure CLI not installed. "
            "Install from https://learn.microsoft.com/cli/azure/install-azure-cli"
        )
    except subprocess.TimeoutExpired:
        result["warnings"].append("Azure CLI check timed out")
        logger.warning("Azure CLI check timed out after 5 seconds")
    except Exception as e:
        result["errors"].append(f"Azure CLI check failed: {e}")
        logger.error(f"Unexpected error checking Azure CLI: {e}")

    # Check Azure DevOps extension (only if CLI is installed)
    if result["cli_installed"]:
        logger.info("Checking Azure DevOps extension...")
        try:
            ext_result = subprocess.run(
                ["az", "extension", "list", "--output", "json"],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )

            if ext_result.returncode == 0:
                try:
                    extensions = json.loads(ext_result.stdout)
                    devops_ext = any(ext.get("name") == "azure-devops" for ext in extensions)

                    if devops_ext:
                        result["extension_installed"] = True
                        logger.info("Azure DevOps extension: installed")
                    else:
                        result["warnings"].append("Azure DevOps extension not installed")
                        logger.warning(
                            "Azure DevOps extension not installed. "
                            "Install with: az extension add --name azure-devops"
                        )
                except json.JSONDecodeError:
                    result["warnings"].append("Could not parse extension list")
                    logger.warning("Could not parse Azure CLI extension list")
            else:
                result["warnings"].append("Could not list extensions")
                logger.warning(
                    f"Could not list Azure CLI extensions (exit code {ext_result.returncode})"
                )

        except subprocess.TimeoutExpired:
            result["warnings"].append("Extension check timed out")
            logger.warning("Extension check timed out after 5 seconds")
        except Exception as e:
            result["warnings"].append(f"Extension check failed: {e}")
            logger.warning(f"Unexpected error checking extensions: {e}")

    # Log summary
    if result["errors"]:
        logger.error(f"Startup validation completed with {len(result['errors'])} error(s)")
    elif result["warnings"]:
        logger.warning(f"Startup validation completed with {len(result['warnings'])} warning(s)")
    else:
        logger.info("Startup validation completed successfully")

    return result
