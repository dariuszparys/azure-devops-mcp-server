# Setup Guide

Complete installation and configuration guide for the Azure DevOps MCP Server.

## Prerequisites

### 1. Python 3.11 or Higher

Check your Python version:
```bash
python --version  # Should be 3.11 or higher
```

If you need to install Python:
- **macOS**: `brew install python@3.11`
- **Windows**: Download from [python.org](https://www.python.org/downloads/)
- **Linux**: `sudo apt install python3.11` (Ubuntu/Debian)

### 2. Azure CLI 2.30.0 or Higher

Check if Azure CLI is installed:
```bash
az --version
```

Install Azure CLI if needed:

**macOS:**
```bash
brew install azure-cli
```

**Windows (PowerShell):**
```powershell
winget install Microsoft.AzureCLI
```

**Linux:**
```bash
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
```

### 3. Azure DevOps Extension

The Azure DevOps extension for Azure CLI will auto-install on first use:
```bash
az devops --help  # Triggers auto-installation
```

Or install manually:
```bash
az extension add --name azure-devops
```

### 4. Azure DevOps Personal Access Token (PAT)

You need a PAT token with the following scopes:

- **Code**: Read & Write
- **Work Items**: Read & Write
- **Build**: Read & Execute
- **Release**: Read, Write & Execute

#### Creating a PAT Token:

1. Go to Azure DevOps and click your profile icon (top right)
2. Select **Personal Access Tokens**
3. Click **+ New Token**
4. Configure the token:
   - **Name**: `MCP Server` (or any name you prefer)
   - **Organization**: Select your organization
   - **Expiration**: Choose an expiration period
   - **Scopes**: Select **Custom defined** and enable:
     - Code: Read & Write
     - Work Items: Read & Write
     - Build: Read & Execute
     - Release: Read, Write & Execute
5. Click **Create**
6. **Important**: Copy the token immediately - you won't be able to see it again!

## Installation

### Step 1: Clone the Repository

```bash
git clone <repo-url>
cd azure-devops-mcp
```

### Step 2: Bootstrap the Project

```bash
make setup
```

This will:
- Create a virtual environment in `.venv`
- Install all dependencies using `uv`
- Set up development tools (ruff, pytest)

### Step 3: Configure Environment Variables

Create a `.env` file from the template:

```bash
cp .env.example .env
```

Edit `.env` and fill in your values:

```bash
# Required: Your Personal Access Token
AZURE_DEVOPS_EXT_PAT=your-actual-pat-token-here

# Required: Your Azure DevOps organization URL
AZURE_DEVOPS_ORG=https://dev.azure.com/your-organization

# Required: Your project name
AZURE_DEVOPS_PROJECT=your-project-name

# Optional: Enable debug logging
# DEBUG=1
```

**Alternative**: Export variables manually (not recommended for development):

```bash
export AZURE_DEVOPS_EXT_PAT="your-pat-token"
export AZURE_DEVOPS_ORG="https://dev.azure.com/your-org"
export AZURE_DEVOPS_PROJECT="your-project"
```

### Step 4: Verify Installation

Run the test suite to verify everything is working:

```bash
make test
```

If tests pass, your installation is complete!

## Claude Desktop Configuration

To use this MCP server with Claude Desktop, you need to configure it in your MCP settings.

### Method 1: Using Claude CLI (Recommended)

```bash
# Add to Claude Desktop with environment variables
claude mcp add --transport stdio azure-devops \
  --env AZURE_DEVOPS_EXT_PAT=your-pat-token \
  --env AZURE_DEVOPS_ORG=https://dev.azure.com/your-org \
  --env AZURE_DEVOPS_PROJECT=your-project \
  -- uv --directory /absolute/path/to/azure-devops-mcp run python -m azure_devops_mcp.server
```

**Important**: Replace `/absolute/path/to/azure-devops-mcp` with the actual absolute path where you cloned this repository.

### Method 2: Manual Configuration

Create or edit `.mcp.json` in your project root:

```json
{
  "mcpServers": {
    "azure-devops": {
      "command": "uv",
      "args": [
        "--directory",
        "/absolute/path/to/azure-devops-mcp",
        "run",
        "python",
        "-m",
        "azure_devops_mcp.server"
      ],
      "env": {
        "AZURE_DEVOPS_EXT_PAT": "your-pat-token",
        "AZURE_DEVOPS_ORG": "https://dev.azure.com/your-org",
        "AZURE_DEVOPS_PROJECT": "your-project"
      }
    }
  }
}
```

**Important**: Update the `--directory` path to point to the absolute path where you cloned this repository.

### Scope Options

When using the Claude CLI, you can specify different scopes:

- **Local scope** (default): Server only available in current project
- **Project scope** (`--scope project`): Share server via `.mcp.json` in version control
- **User scope** (`--scope user`): Server available across all your projects

Example with user scope:
```bash
claude mcp add --scope user --transport stdio azure-devops \
  --env AZURE_DEVOPS_EXT_PAT=your-pat-token \
  --env AZURE_DEVOPS_ORG=https://dev.azure.com/your-org \
  --env AZURE_DEVOPS_PROJECT=your-project \
  -- uv --directory /absolute/path/to/azure-devops-mcp run python -m azure_devops_mcp.server
```

### Verification

After installation:

1. Restart Claude Desktop
2. Verify the server appears in your MCP servers list
3. You should see **13 available tools** across Pull Requests, Work Items, Pipelines, and Variable Groups

Try asking Claude:
```
List all available Azure DevOps tools
```

## Development Setup

If you're developing or contributing to this project:

### 1. Install Dev Dependencies

Already done if you ran `make setup`, but to ensure all dev tools are installed:

```bash
uv sync --all-extras
```

### 2. Enable Debug Logging

Add to your `.env` file:
```bash
DEBUG=1
```

Or export before running:
```bash
export DEBUG=1
make run
```

### 3. Use MCP Inspector for Testing

Launch the interactive MCP Inspector:

```bash
make dev
```

This opens a web UI at http://localhost:3000 where you can test all 13 tools interactively.

See [MCP Inspector Guide](mcp_inspector_guide.md) for detailed testing instructions.

### 4. Run Tests

```bash
# Unit tests only (fast)
make test

# End-to-end tests (requires Azure DevOps connection)
make test-e2e

# Lint and format code
make lint
```

## Upgrading

To update to the latest version:

```bash
git pull origin main
make setup  # Re-sync dependencies
make test   # Verify everything works
```

## Uninstalling

### Remove from Claude Desktop

If installed via Claude CLI:
```bash
claude mcp remove azure-devops
```

If configured manually, remove the `azure-devops` entry from `.mcp.json`.

### Remove Local Installation

```bash
cd azure-devops-mcp
rm -rf .venv
cd ..
rm -rf azure-devops-mcp
```

## Next Steps

- Read the [Tool Reference](tools.md) to learn about all 13 tools
- Check the [Troubleshooting Guide](troubleshooting.md) if you encounter issues
- Review the project structure in the main [README](../README.md)
