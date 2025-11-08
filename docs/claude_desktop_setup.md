# Claude Desktop Setup Guide

This guide will help you integrate the Azure DevOps MCP Server with Claude Desktop application.

## Prerequisites

Before you begin, ensure you have:

1. **Claude Desktop** installed ([Download here](https://claude.ai/download))
2. **Python 3.11+** installed
3. **uv** package manager installed ([Installation guide](https://docs.astral.sh/uv/))
4. **Azure CLI** with DevOps extension (see [main setup guide](setup.md))
5. **Azure DevOps PAT token** with required permissions (see [main setup guide](setup.md))

## Quick Start

### Step 1: Install the Server

First, clone and set up the server:

```bash
# Clone the repository
git clone <your-repo-url>
cd azure-devops-mcp-server

# Bootstrap the project
make setup
```

### Step 2: Configure Claude Desktop

Claude Desktop uses a configuration file to manage MCP servers. The location varies by operating system:

- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

#### Option 1: Using uvx (Recommended)

If you publish this package to PyPI or install it locally, you can use `uvx`:

1. Install the package locally:
```bash
# From the project directory
uv pip install -e .
```

2. Open Claude Desktop Settings:
   - Click the **Settings** icon (gear icon)
   - Navigate to the **Developer** tab
   - Click **Edit Config**

3. Add this configuration to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "azure-devops": {
      "command": "uvx",
      "args": ["azure-devops-mcp"],
      "env": {
        "AZURE_DEVOPS_EXT_PAT": "your-pat-token-here",
        "AZURE_DEVOPS_ORG": "https://dev.azure.com/your-org",
        "AZURE_DEVOPS_PROJECT": "your-project-name"
      }
    }
  }
}
```

#### Option 2: Using uv run (Local Development)

For local development without publishing to PyPI:

1. Open Claude Desktop Settings:
   - Click the **Settings** icon (gear icon)
   - Navigate to the **Developer** tab
   - Click **Edit Config**

2. Add this configuration to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "azure-devops": {
      "command": "uv",
      "args": [
        "--directory",
        "/absolute/path/to/azure-devops-mcp-server",
        "run",
        "azure-devops-mcp"
      ],
      "env": {
        "AZURE_DEVOPS_EXT_PAT": "your-pat-token-here",
        "AZURE_DEVOPS_ORG": "https://dev.azure.com/your-org",
        "AZURE_DEVOPS_PROJECT": "your-project-name"
      }
    }
  }
}
```

**Important**: Replace `/absolute/path/to/azure-devops-mcp-server` with the actual absolute path to your cloned repository.

**To find your absolute path:**
- **macOS/Linux**: Run `pwd` in the project directory
- **Windows**: Run `cd` in the project directory

#### Example Configuration

Here's a complete example with actual values:

```json
{
  "mcpServers": {
    "azure-devops": {
      "command": "uv",
      "args": [
        "--directory",
        "/Users/john/projects/azure-devops-mcp-server",
        "run",
        "azure-devops-mcp"
      ],
      "env": {
        "AZURE_DEVOPS_EXT_PAT": "abcd1234efgh5678ijkl",
        "AZURE_DEVOPS_ORG": "https://dev.azure.com/mycompany",
        "AZURE_DEVOPS_PROJECT": "MyProject"
      }
    }
  }
}
```

### Step 3: Restart Claude Desktop

After saving the configuration file:

1. **Completely quit** Claude Desktop (don't just close the window)
   - **macOS**: Press `Cmd+Q` or right-click the icon in the Dock and select **Quit**
   - **Windows**: Right-click the system tray icon and select **Exit**

2. **Restart** Claude Desktop

### Step 4: Verify Installation

After restarting Claude Desktop:

1. Look for the **MCP server indicator** in the bottom-right corner of the chat input box
2. You should see a small icon indicating that MCP servers are connected

3. Test the integration by asking Claude:
```
What Azure DevOps tools are available?
```

You should see **13 tools** across 4 categories:
- **Pull Requests** (3 tools): create, list, get details
- **Work Items** (3 tools): query, get, create
- **Pipelines** (4 tools): list, run, check status, cancel
- **Variable Groups** (3 tools): list, get, update variables

## Configuration Options

### Environment Variables

The server requires these environment variables:

| Variable | Description | Example |
|----------|-------------|---------|
| `AZURE_DEVOPS_EXT_PAT` | Personal Access Token | `abcd1234...` |
| `AZURE_DEVOPS_ORG` | Organization URL | `https://dev.azure.com/myorg` |
| `AZURE_DEVOPS_PROJECT` | Project name | `MyProject` |

### Creating a PAT Token

If you don't have a PAT token yet:

1. Go to Azure DevOps and click your **profile icon** (top right)
2. Select **Personal Access Tokens**
3. Click **+ New Token**
4. Configure with these scopes:
   - **Code**: Read & Write
   - **Work Items**: Read & Write
   - **Build**: Read & Execute
   - **Release**: Read, Write & Execute
5. Click **Create** and **copy the token** (you won't see it again!)

See the [main setup guide](setup.md) for detailed PAT creation instructions.

### Using .env File (Alternative)

Instead of putting credentials in the Claude Desktop config, you can use a `.env` file:

1. Create `.env` in the project root:
```bash
cd /path/to/azure-devops-mcp-server
cp .env.example .env
```

2. Edit `.env`:
```bash
AZURE_DEVOPS_EXT_PAT=your-pat-token-here
AZURE_DEVOPS_ORG=https://dev.azure.com/your-org
AZURE_DEVOPS_PROJECT=your-project-name
```

3. Update Claude Desktop config to use the .env file (remove the `env` section):
```json
{
  "mcpServers": {
    "azure-devops": {
      "command": "uv",
      "args": [
        "--directory",
        "/absolute/path/to/azure-devops-mcp-server",
        "run",
        "azure-devops-mcp"
      ]
    }
  }
}
```

The server will automatically load variables from `.env` if present.

## Troubleshooting

### Server Not Appearing in Claude Desktop

**Problem**: MCP server indicator doesn't show up after restart.

**Solutions**:
1. Verify the config file is valid JSON (use a JSON validator)
2. Check that the absolute path is correct
3. Ensure `uv` is in your system PATH:
   ```bash
   which uv  # macOS/Linux
   where uv  # Windows
   ```
4. Try running the server manually to check for errors:
   ```bash
   cd /path/to/azure-devops-mcp-server
   uv run azure-devops-mcp
   ```

### Authentication Errors

**Problem**: Tools fail with authentication errors.

**Solutions**:
1. Verify your PAT token is valid and not expired
2. Check that the token has the required scopes (see above)
3. Ensure the organization URL is correct (include `https://` and use full URL)
4. Verify the project name matches exactly (case-sensitive)

### Command Not Found: uv

**Problem**: Claude Desktop can't find the `uv` command.

**Solutions**:
1. Install `uv` following the [official guide](https://docs.astral.sh/uv/)
2. After installation, verify it's in your PATH:
   ```bash
   which uv  # Should show a path like /usr/local/bin/uv
   ```
3. If using macOS, you may need to use the full path to uv:
   ```json
   {
     "mcpServers": {
       "azure-devops": {
         "command": "/Users/yourname/.local/bin/uv",
         "args": ["--directory", "...", "run", "azure-devops-mcp"]
       }
     }
   }
   ```

### Tools Return Errors

**Problem**: Tools execute but return error messages.

**Solutions**:
1. Verify Azure CLI is installed and accessible:
   ```bash
   az --version
   ```
2. Check that the Azure DevOps extension is installed:
   ```bash
   az extension list | grep azure-devops
   ```
3. Test Azure CLI commands manually:
   ```bash
   export AZURE_DEVOPS_EXT_PAT=your-token
   az devops project list --org https://dev.azure.com/your-org
   ```
4. Enable debug logging by adding to the `env` section:
   ```json
   "env": {
     "DEBUG": "1",
     ...
   }
   ```

### Where to Find Logs

Claude Desktop logs can help diagnose issues:

- **macOS**: `~/Library/Logs/Claude/`
- **Windows**: `%APPDATA%\Claude\logs\`

Look for error messages related to MCP servers or the azure-devops server.

## Advanced Configuration

### Multiple Organizations/Projects

To work with multiple Azure DevOps organizations or projects, you can configure multiple server instances:

```json
{
  "mcpServers": {
    "azure-devops-org1": {
      "command": "uv",
      "args": ["--directory", "/path/to/server", "run", "azure-devops-mcp"],
      "env": {
        "AZURE_DEVOPS_EXT_PAT": "token-for-org1",
        "AZURE_DEVOPS_ORG": "https://dev.azure.com/org1",
        "AZURE_DEVOPS_PROJECT": "Project1"
      }
    },
    "azure-devops-org2": {
      "command": "uv",
      "args": ["--directory", "/path/to/server", "run", "azure-devops-mcp"],
      "env": {
        "AZURE_DEVOPS_EXT_PAT": "token-for-org2",
        "AZURE_DEVOPS_ORG": "https://dev.azure.com/org2",
        "AZURE_DEVOPS_PROJECT": "Project2"
      }
    }
  }
}
```

### Using with Other MCP Servers

You can run multiple MCP servers simultaneously. Here's an example combining Azure DevOps with the filesystem server:

```json
{
  "mcpServers": {
    "azure-devops": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/azure-devops-mcp-server",
        "run",
        "azure-devops-mcp"
      ],
      "env": {
        "AZURE_DEVOPS_EXT_PAT": "your-token",
        "AZURE_DEVOPS_ORG": "https://dev.azure.com/your-org",
        "AZURE_DEVOPS_PROJECT": "your-project"
      }
    },
    "filesystem": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "/Users/yourname/Documents"
      ]
    }
  }
}
```

## Next Steps

Now that you have Claude Desktop configured:

1. Read the [Tool Reference](tools.md) to learn about all 13 available tools
2. Check the [Troubleshooting Guide](troubleshooting.md) for common issues
3. Try asking Claude to help with your Azure DevOps workflows!

## Example Usage

Here are some things you can ask Claude to do:

```
List all open pull requests in my Azure DevOps project
```

```
Create a new bug work item titled "Login page not responsive" with priority 2
```

```
Show me the status of the latest pipeline run
```

```
List all variable groups in my project
```

## Support

If you encounter issues not covered in this guide:

1. Check the [Troubleshooting Guide](troubleshooting.md)
2. Review Claude Desktop logs for error messages
3. Test the server manually using `make dev` to launch MCP Inspector
4. Open an issue on the project repository with:
   - Your OS and version
   - Claude Desktop version
   - Error messages from logs
   - Your configuration (with credentials redacted)
