# Troubleshooting Guide

Solutions for common issues with the Azure DevOps MCP Server.

## Quick Diagnostics

Before diving into specific issues, run these quick checks:

```bash
# Check Azure CLI installation and version
az --version

# Check Azure DevOps extension
az extension list | grep azure-devops

# Verify environment variables are set
echo $AZURE_DEVOPS_EXT_PAT    # Should show your PAT (keep it secret!)
echo $AZURE_DEVOPS_ORG        # Should show your org URL
echo $AZURE_DEVOPS_PROJECT    # Should show your project name

# Test basic Azure CLI connectivity
az devops project list --org $AZURE_DEVOPS_ORG

# Run unit tests
make test
```

---

## Common Errors and Solutions

### 1. Azure CLI Not Installed

**Error Message:**
```
Azure CLI is not installed
az: command not found
```

**Solution:**

Install Azure CLI for your platform:

**macOS:**
```bash
brew install azure-cli
az --version  # Verify installation
```

**Windows (PowerShell as Administrator):**
```powershell
winget install Microsoft.AzureCLI
```

**Linux (Ubuntu/Debian):**
```bash
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
```

After installation, verify:
```bash
az --version  # Should show version 2.30.0 or higher
```

---

### 2. Azure DevOps Extension Not Installed

**Error Message:**
```
Azure DevOps extension is not installed
The 'devops' extension is not installed or needs to be updated
```

**Solution:**

Install the Azure DevOps extension:

```bash
az extension add --name azure-devops
```

Verify installation:
```bash
az extension list --output table | grep azure-devops
```

If already installed but getting errors, try updating:
```bash
az extension update --name azure-devops
```

---

### 3. Authentication Failed

**Error Message:**
```
Azure DevOps PAT token not found or invalid
401 Unauthorized
Authentication failed
```

**Possible Causes:**
- PAT token not set in environment variables
- PAT token has expired
- PAT token has incorrect scopes
- Typo in environment variable name

**Solution:**

**Step 1: Check environment variable is set**
```bash
# This should output your token (be careful - it's secret!)
echo $AZURE_DEVOPS_EXT_PAT

# If empty, set it:
export AZURE_DEVOPS_EXT_PAT="your-actual-token"

# Or add to .env file:
cp .env.example .env
# Edit .env and add your PAT
```

**Step 2: Verify token hasn't expired**
1. Go to Azure DevOps → User Settings → Personal Access Tokens
2. Check the expiration date of your token
3. If expired, create a new token

**Step 3: Test the token**
```bash
az devops project list --org $AZURE_DEVOPS_ORG
```

If this fails, your token is invalid or expired.

**Step 4: Create a new PAT token**
1. Go to Azure DevOps → User Settings → Personal Access Tokens
2. Click **+ New Token**
3. Set required scopes (see below)
4. Copy the token immediately
5. Update your `.env` file or environment variable

**Required Scopes:**
- Code: Read & Write
- Work Items: Read & Write
- Build: Read & Execute
- Release: Read, Write & Execute

---

### 4. Organization or Project Not Configured

**Error Message:**
```
Azure DevOps organization not configured
Azure DevOps project not configured
ValueError: AZURE_DEVOPS_ORG environment variable not set
```

**Solution:**

**Step 1: Check environment variables**
```bash
echo $AZURE_DEVOPS_ORG       # Should be: https://dev.azure.com/your-org
echo $AZURE_DEVOPS_PROJECT   # Should be: your-project-name
```

**Step 2: Set them if missing**

Using `.env` file (recommended):
```bash
cp .env.example .env
```

Edit `.env`:
```bash
AZURE_DEVOPS_ORG=https://dev.azure.com/your-organization
AZURE_DEVOPS_PROJECT=your-project-name
```

Or export manually:
```bash
export AZURE_DEVOPS_ORG="https://dev.azure.com/your-org"
export AZURE_DEVOPS_PROJECT="your-project"
```

**Step 3: Verify organization URL format**

The organization URL must be in the format:
```
https://dev.azure.com/organization-name
```

NOT:
- ❌ `dev.azure.com/org`
- ❌ `https://organization.visualstudio.com`
- ❌ `organization-name`

---

### 5. Permission Denied / Insufficient Permissions

**Error Message:**
```
Insufficient permissions to perform this operation
403 Forbidden
Permission denied
```

**Cause:** Your PAT token doesn't have the required scopes.

**Solution:**

**Step 1: Check required scopes for the operation**

Different operations require different scopes:

| Operation | Required Scope |
|-----------|---------------|
| Pull Requests | Code: Read & Write |
| Work Items | Work Items: Read & Write |
| Pipelines (list/run) | Build: Read & Execute |
| Variable Groups | Release: Read, Write & Execute |

**Step 2: Update PAT token scopes**

1. Go to Azure DevOps → User Settings → Personal Access Tokens
2. Find your token or create a new one
3. Click **Edit** or **New Token**
4. Under **Scopes**, select **Custom defined**
5. Enable all required scopes:
   - ✅ Code: Read & Write
   - ✅ Work Items: Read & Write
   - ✅ Build: Read & Execute
   - ✅ Release: Read, Write & Execute
6. Click **Save** or **Create**
7. If creating new token, copy it immediately
8. Update your `AZURE_DEVOPS_EXT_PAT` environment variable

**Step 3: Restart the server**
```bash
# If running locally
make run

# If using Claude Desktop, restart Claude Desktop
```

---

### 6. Resource Not Found

**Error Message:**
```
Resource not found
Pull request with ID 123 not found
404 Not Found
```

**Possible Causes:**
- Wrong ID number
- Resource is in a different project
- Resource was deleted
- You don't have access to the resource

**Solution:**

**Step 1: Verify the ID**
```bash
# List pull requests to see valid IDs
az repos pr list --org $AZURE_DEVOPS_ORG --project $AZURE_DEVOPS_PROJECT

# List work items
az boards work-item show --id <id> --org $AZURE_DEVOPS_ORG --project $AZURE_DEVOPS_PROJECT

# List pipelines
az pipelines list --org $AZURE_DEVOPS_ORG --project $AZURE_DEVOPS_PROJECT
```

**Step 2: Check project name**
Make sure `AZURE_DEVOPS_PROJECT` is set to the correct project where the resource exists.

**Step 3: Verify permissions**
You may not have access to the resource. Ask your Azure DevOps admin to grant you access.

---

### 7. Rate Limit Exceeded

**Error Message:**
```
Azure DevOps rate limit exceeded
429 Too Many Requests
TF400733: The request has been rate limited
```

**Cause:** You've exceeded Azure DevOps API rate limits.

Azure DevOps limits:
- **200 TSTUs per 5-minute window** per user per organization

**Solution:**

**Immediate fix:**
Wait 5 minutes before retrying.

**Long-term fixes:**
1. Reduce frequency of API calls
2. Batch operations when possible
3. Use pagination (`top` parameter) to limit results
4. Cache results locally when appropriate
5. Add delays between bulk operations

Example with delays:
```bash
# Instead of rapid calls:
for id in 1 2 3 4 5; do
  sleep 2  # Add 2-second delay
  az repos pr show --id $id --org $ORG --project $PROJECT
done
```

---

### 8. Azure CLI Version Too Old

**Error Message:**
```
Command not recognized
Unknown argument
```

**Solution:**

Check your Azure CLI version:
```bash
az --version
```

Required version: **2.30.0 or higher**

Upgrade Azure CLI:

**macOS:**
```bash
brew upgrade azure-cli
```

**Windows:**
```powershell
az upgrade
```

**Linux:**
```bash
az upgrade
```

Verify the upgrade:
```bash
az --version  # Should show 2.30.0+
```

---

### 9. Python Version Too Old

**Error Message:**
```
SyntaxError: invalid syntax
TypeError: unsupported operand type(s)
```

**Cause:** Python version is older than 3.11.

**Solution:**

Check your Python version:
```bash
python --version
```

Required version: **3.11 or higher**

Install Python 3.11+:

**macOS:**
```bash
brew install python@3.11
```

**Windows:**
Download from [python.org](https://www.python.org/downloads/)

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3.11
```

Recreate virtual environment:
```bash
rm -rf .venv
make setup
```

---

### 10. Server Not Appearing in Claude Desktop

**Symptoms:**
- MCP server doesn't show up in Claude Desktop
- Tools not available
- No error messages

**Solution:**

**Step 1: Check configuration file**

The configuration should be in one of these locations:
- `.mcp.json` in your project root (local/project scope)
- `~/.mcp/config.json` (user scope)

Verify the configuration:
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
        "AZURE_DEVOPS_EXT_PAT": "your-token",
        "AZURE_DEVOPS_ORG": "https://dev.azure.com/your-org",
        "AZURE_DEVOPS_PROJECT": "your-project"
      }
    }
  }
}
```

**Common mistakes:**
- ❌ Relative path in `--directory`
- ❌ Missing `--directory` flag
- ❌ Wrong module name (should be `azure_devops_mcp.server`)
- ❌ Missing environment variables

**Step 2: Verify absolute path**
```bash
pwd  # While in azure-devops-mcp directory
# Use this full path in --directory
```

**Step 3: Test server manually**
```bash
cd /path/to/azure-devops-mcp
uv run python -m azure_devops_mcp.server
```

If this fails, check the error message.

**Step 4: Restart Claude Desktop**

After making configuration changes, completely quit and restart Claude Desktop.

**Step 5: Check Claude Desktop logs**

Look for MCP server connection errors in Claude Desktop's logs.

---

## Debugging Tips

### Enable Debug Logging

Add to your `.env` file:
```bash
DEBUG=1
```

Or export before running:
```bash
export DEBUG=1
make run
```

This will show detailed logs including:
- Azure CLI commands being executed
- Full error messages
- Request/response details

### Test with MCP Inspector

Use the interactive MCP Inspector to test tools:

```bash
make dev
```

This opens http://localhost:3000 with a web UI to:
- List all available tools
- Test each tool individually
- See detailed request/response
- Debug tool behavior

See [MCP Inspector Guide](mcp_inspector_guide.md) for details.

### Test Azure CLI Directly

Bypass the MCP server and test Azure CLI directly:

```bash
# Test authentication
az devops project list --org $AZURE_DEVOPS_ORG

# Test PR commands
az repos pr list --org $AZURE_DEVOPS_ORG --project $AZURE_DEVOPS_PROJECT

# Test work items
az boards query --wiql "SELECT [System.Id] FROM WorkItems" \
  --org $AZURE_DEVOPS_ORG --project $AZURE_DEVOPS_PROJECT

# Test pipelines
az pipelines list --org $AZURE_DEVOPS_ORG --project $AZURE_DEVOPS_PROJECT
```

If Azure CLI commands fail, fix those issues first before troubleshooting the MCP server.

### Check Environment Variables

Verify all required variables are set:

```bash
env | grep AZURE_DEVOPS
```

Should show:
```
AZURE_DEVOPS_EXT_PAT=your-token
AZURE_DEVOPS_ORG=https://dev.azure.com/your-org
AZURE_DEVOPS_PROJECT=your-project
```

### Validate .env File

If using `.env` file, make sure:
1. File is named exactly `.env` (not `.env.txt`)
2. File is in the project root directory
3. No extra spaces around `=`
4. Values don't have quotes unless needed
5. File is loaded (restart server after changes)

Example correct format:
```bash
AZURE_DEVOPS_EXT_PAT=abc123def456
AZURE_DEVOPS_ORG=https://dev.azure.com/contoso
AZURE_DEVOPS_PROJECT=MyProject
```

### Run Tests

Unit tests can help identify issues:

```bash
# Run all unit tests
make test

# Run specific test file
uv run pytest tests/test_formatters.py -v

# Run with verbose output
uv run pytest -vv
```

---

## Getting Help

If you're still stuck after trying these solutions:

### 1. Check the Documentation
- [Setup Guide](setup.md) - Installation instructions
- [Tool Reference](tools.md) - Tool usage and parameters
- [README](../README.md) - Project overview

### 2. Review Error Messages
Error messages include actionable guidance. Read them carefully for specific solutions.

### 3. Enable Debug Logging
Set `DEBUG=1` and review the detailed logs for clues.

### 4. Test Components Individually
1. Test Azure CLI directly
2. Test with MCP Inspector
3. Run unit tests
4. Check environment variables

### 5. Common Checklist
- ✅ Python 3.11+ installed
- ✅ Azure CLI 2.30.0+ installed
- ✅ Azure DevOps extension installed
- ✅ Valid PAT token with correct scopes
- ✅ Environment variables set correctly
- ✅ Organization and project names correct
- ✅ Virtual environment activated
- ✅ Dependencies installed (`make setup`)

---

## Known Limitations

### Azure CLI Limitations
- Some features require specific Azure CLI versions
- Windows may have path issues with long directory names
- PowerShell requires special quoting for some commands

### MCP Server Limitations
- Rate limits enforced by Azure DevOps (200 TSTUs/5min)
- Secret variable values always redacted in responses
- Some operations may be slow for large projects
- Pagination required for large result sets

### Claude Desktop Integration
- Configuration changes require restart
- Environment variables must be in config (can't use `.env`)
- Absolute paths required in configuration
- Server errors may not show in UI

---

## Prevention Best Practices

### Secure PAT Management
- Use separate PAT tokens for different purposes
- Set appropriate expiration dates
- Use minimal required scopes
- Never commit PAT tokens to version control
- Rotate tokens regularly

### Configuration Management
- Use `.env` file for local development
- Use Claude Desktop config for MCP integration
- Keep `.env` in `.gitignore`
- Document required environment variables
- Validate configuration on server startup

### Performance Optimization
- Use `top` parameter to limit results
- Cache frequently accessed data locally
- Batch operations when possible
- Add delays between bulk operations
- Monitor rate limit usage

### Error Handling
- Enable debug logging during development
- Test with MCP Inspector before Claude Desktop
- Validate inputs before making API calls
- Handle errors gracefully with retries
- Log errors for debugging

---

## Next Steps

- Return to [Setup Guide](setup.md) for installation
- Review [Tool Reference](tools.md) for tool usage
- Check project [README](../README.md) for development info
