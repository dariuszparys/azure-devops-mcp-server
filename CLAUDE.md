# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

MCP server for Azure DevOps using Python + FastMCP framework. Wraps Azure CLI to provide 13 tools across 4 categories: Pull Requests (3), Work Items (3), Pipelines (4), and Variable Groups (3).

## Development Workflow

**Tools:** `uv` (package manager), `ruff` (linting/formatting), `pytest` (testing), `fastmcp` (MCP Inspector)

**Critical Rules:**
- Always use `uv run` prefix for commands - never activate venv manually
- Run `make lint` before committing - zero tolerance for lint errors
- Tests must pass: `make test-unit` for quick checks, `make test` for full suite
- Use `make dev` to test tools interactively with MCP Inspector

### Common Commands

```bash
# Initial setup
make setup              # Creates venv + installs all dependencies

# Development
make dev                # Launch MCP Inspector for interactive testing
make run                # Run server directly
make lint               # Lint and format code (auto-fixes issues)

# Testing
make test-unit          # Unit tests only (fast, no Azure DevOps required)
make test-e2e           # End-to-end tests (requires Azure DevOps connection)
make test               # All tests (default: unit only, respects E2E=1)

# CI
make ci                 # Lint check (no --fix) + unit tests

# Individual commands
uv run ruff check --fix .        # Lint and auto-fix
uv run ruff format .             # Format code
uv run pytest -q                 # Run all tests quietly
uv run pytest tests/test_foo.py  # Run single test file
uv run pytest -k test_name       # Run tests matching name
```

### E2E Testing Setup

E2E tests require Azure DevOps credentials. Create `.env` in project root:

```bash
AZURE_DEVOPS_EXT_PAT=your-pat-token
AZURE_DEVOPS_ORG=https://dev.azure.com/your-org
AZURE_DEVOPS_PROJECT=your-project
```

Run with: `make test-e2e` or `E2E=1 uv run pytest tests/test_e2e.py -v`

## Architecture

**Execution Flow:**
1. Server startup (`server.py`) loads `.env` if present, runs startup validation, then starts FastMCP
2. Tool invocation (`tools/*.py`) validates context → builds Azure CLI command → executes → formats response
3. FastMCP decorator pattern: tools are registered by importing tool modules in `server.py`

**Core Components:**

- **`mcp_instance.py`**: Singleton FastMCP instance (imported first to avoid circular deps)
- **`server.py`**: Entry point, imports all tool modules, runs startup validation
- **`utils/azure_cli.py`**: Subprocess executor for `az` commands
  - Auto-appends `--output json`, `--org`, `--project` to commands
  - Executes with list args only (never `shell=True` for security)
  - Returns parsed JSON or None
- **`utils/context.py`**: Reads environment vars (`AZURE_DEVOPS_EXT_PAT`, `AZURE_DEVOPS_ORG`, `AZURE_DEVOPS_PROJECT`)
  - `get_context()`: Returns current config
  - `validate_context()`: Raises ValueError with actionable message if invalid
- **`utils/errors.py`**: Parses Azure CLI stderr into categorized errors (auth, permissions, rate limits, etc.)
- **`utils/formatters.py`**: Converts JSON to concise markdown format
  - List operations: concise with headers
  - Create/update operations: full JSON
  - Secret values: always redacted
- **`utils/startup.py`**: Non-blocking validation checks (Azure CLI installed, DevOps extension present)
- **`schemas/models.py`**: Pydantic v2 models for input validation (all tools have corresponding schemas)
- **`tools/*.py`**: 13 FastMCP tools organized by category

**Tool Implementation Pattern:**

```python
from azure_devops_mcp.mcp_instance import mcp
from azure_devops_mcp.utils.azure_cli import AzureCliOptions, execute_azure_cli
from azure_devops_mcp.utils.context import get_context, validate_context
from azure_devops_mcp.utils.formatters import format_response

@mcp.tool()
async def tool_name(param1: str, param2: int | None = None) -> str:
    """Tool description shown to AI."""
    # 1. Get and validate context
    context = get_context()
    validate_context(context)

    # 2. Build Azure CLI command (list args only)
    command = ["repos", "pr", "list", "--param", param1]
    if param2:
        command.extend(["--other", str(param2)])

    # 3. Execute (org/project auto-appended)
    result = await execute_azure_cli(AzureCliOptions(
        command=command,
        organization=context.organization,
        project=context.project
    ))

    # 4. Format and return
    return format_response(result, "concise", "pull_request_list")
```

## Key Implementation Details

**Azure CLI Integration:**
- All commands use subprocess with list arguments (no shell injection risk)
- PAT authentication via `AZURE_DEVOPS_EXT_PAT` environment variable (never logged)
- Commands auto-formatted: `az <command> --output json --org <org> --project <project>`

**Environment Variables:**
- Loaded from `.env` if present (via `python-dotenv` in dev dependencies)
- Server checks for presence but doesn't fail startup if missing
- Tools validate on each invocation and provide actionable error messages

**Response Formatting:**
- Read/list operations: `format_response(data, "concise", "type_name")` for markdown output
- Write operations: `format_response(data, "json", "type_name")` for full details
- Secret variables: always redacted in output via `redact_secret_value()`

**Error Handling:**
- `AzureDevOpsError` parses stderr and categorizes errors (CLI_NOT_INSTALLED, AUTHENTICATION_FAILED, etc.)
- Each error includes: code, message, actionable_message, details
- Validation errors use `ValueError` with user-friendly instructions

**WIQL Queries (Work Items):**
- Build from filters: `[System.WorkItemType] = 'Bug' AND [System.State] = 'Active'`
- Combine conditions with AND operators
- Passed to `az boards query --wiql` as raw SQL-like syntax

**Variable Groups:**
- Update pattern: try update first, create if doesn't exist
- Secret variables: flagged with `is_secret=True`, values always redacted

## Testing Strategy

**Unit Tests:** Mock Azure CLI responses, test formatting/parsing logic
**E2E Tests:** Marked with `@pytest.mark.e2e`, skipped unless `E2E=1` env var set
**Test Structure:** `conftest.py` contains shared fixtures, each tool category has own test file

## Security Considerations

- PAT tokens never logged (logging configured to stderr with DEBUG env var)
- All tool inputs validated via Pydantic models
- Subprocess calls use list args only (no shell injection)
- Secret variables always redacted in responses

## Dependencies

- Python 3.11+ required
- FastMCP >=2.13.0 (MCP server framework)
- Pydantic >=2.0.0 (input validation)
- Azure CLI 2.30.0+ with DevOps extension (`az extension add --name azure-devops`)

## PAT Token Scopes

Required Azure DevOps PAT permissions:
- Code: Read & Write (PRs)
- Work Items: Read & Write
- Build: Read & Execute (Pipelines)
- Release: Read, Write & Execute (Variable Groups)
