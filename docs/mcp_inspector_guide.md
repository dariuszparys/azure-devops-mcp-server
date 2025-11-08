# MCP Inspector Testing Guide

This guide walks you through testing the Azure DevOps MCP Server using the MCP Inspector tool, which provides an interactive web interface for testing MCP servers.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Launching MCP Inspector](#launching-mcp-inspector)
- [Testing Pull Request Tools](#testing-pull-request-tools)
- [Testing Work Item Tools](#testing-work-item-tools)
- [Testing Pipeline Tools](#testing-pipeline-tools)
- [Testing Variable Group Tools](#testing-variable-group-tools)
- [Common Error Scenarios](#common-error-scenarios)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before you begin testing with MCP Inspector, ensure you have:

1. **Azure DevOps Setup**:
   - A valid Azure DevOps organization and project
   - A Personal Access Token (PAT) with required scopes:
     - Code: Read & Write
     - Work Items: Read & Write
     - Build: Read & Execute
     - Release: Read, Write & Execute

2. **Environment Variables**:
   ```bash
   export AZURE_DEVOPS_EXT_PAT="your-pat-token"
   export AZURE_DEVOPS_ORG="https://dev.azure.com/your-org"
   export AZURE_DEVOPS_PROJECT="your-project"
   ```

3. **Azure CLI**:
   ```bash
   # Check Azure CLI is installed
   az --version

   # Install DevOps extension if needed
   az extension add --name azure-devops
   ```

4. **Project Setup**:
   ```bash
   # Install dependencies
   make setup

   # Verify tests pass
   make test
   ```

---

## Launching MCP Inspector

MCP Inspector provides a web-based interface for testing MCP tools interactively.

### Start the Inspector

```bash
# Using Makefile (recommended)
make dev

# Or directly
uv run mcp dev src/azure_devops_mcp/server.py
```

This will:
1. Start the MCP server
2. Launch MCP Inspector in your default browser
3. Automatically connect to the server

### Inspector Interface Overview

The MCP Inspector interface has three main sections:

1. **Tools Panel** (left): Lists all 13 available tools
2. **Request Panel** (center): Configure tool parameters
3. **Response Panel** (right): View tool output

---

## Testing Pull Request Tools

### 1. list_pull_requests

**Purpose**: List pull requests with filtering options

**Test Steps**:

1. Select `list_pull_requests` from the Tools panel
2. Configure parameters:
   ```json
   {
     "status": "active",
     "top": 10
   }
   ```
3. Click "Run Tool"
4. Verify response shows concise PR list format:
   ```
   Found 2 pull request(s):

   123. Add new feature
      Created by: John Doe
      main ← feature/new-feature

   124. Fix bug
      Created by: Jane Smith
      main ← bugfix/issue-456
   ```

**Variations to Test**:
- Filter by repository: `{"repository": "your-repo", "status": "all"}`
- Filter by creator: `{"creator": "john.doe@example.com"}`
- Filter by source branch: `{"source_branch": "feature/new-feature"}`
- Different statuses: `"active"`, `"completed"`, `"abandoned"`, `"all"`

### 2. create_pull_request

**Purpose**: Create a new pull request

**Test Steps**:

1. Select `create_pull_request` from the Tools panel
2. Configure parameters:
   ```json
   {
     "repository": "your-repo",
     "source_branch": "feature/test-branch",
     "target_branch": "main",
     "title": "MCP Inspector Test PR",
     "description": "Test PR created via MCP Inspector - safe to close"
   }
   ```
3. Click "Run Tool"
4. Verify response contains full JSON with:
   - `pullRequestId`
   - `status`: "active"
   - `createdBy`
   - `sourceRefName` and `targetRefName`

**Optional Parameters to Test**:
```json
{
  "repository": "your-repo",
  "source_branch": "feature/test",
  "title": "Test PR",
  "reviewers": ["reviewer1@example.com", "reviewer2@example.com"],
  "work_items": [123, 456],
  "auto_complete": true,
  "squash": true
}
```

**Cleanup**: After testing, abandon or complete the test PR in Azure DevOps web UI.

### 3. get_pull_request_details

**Purpose**: Get detailed information about a specific PR

**Test Steps**:

1. Use `list_pull_requests` to find a PR ID (or use the ID from the PR you just created)
2. Select `get_pull_request_details`
3. Configure parameters:
   ```json
   {
     "pull_request_id": 123
   }
   ```
4. Verify response shows full JSON with comprehensive details

**With Work Items**:
```json
{
  "pull_request_id": 123,
  "include_work_items": true
}
```
Verify response includes `workItems` array.

---

## Testing Work Item Tools

### 1. list_work_items

**Purpose**: Query work items with filtering

**Test Steps**:

1. Select `list_work_items`
2. Basic query (all active bugs):
   ```json
   {
     "work_item_type": "Bug",
     "state": "Active",
     "top": 25
   }
   ```
3. Verify response shows concise format:
   ```
   Found 3 work item(s):

   - #123 [Bug] Login page crashes (Active) - Assigned to: John Doe
   - #124 [Bug] API timeout (Active) - Assigned to: Jane Smith
   - #125 [Bug] UI glitch (New) - Assigned to: Unassigned
   ```

**Advanced Queries to Test**:

- Custom WIQL:
  ```json
  {
    "wiql": "SELECT [System.Id], [System.Title] FROM WorkItems WHERE [System.WorkItemType] = 'User Story' AND [System.State] = 'Active' ORDER BY [System.ChangedDate] DESC"
  }
  ```

- Filter by area:
  ```json
  {
    "work_item_type": "Task",
    "area_path": "YourProject\\Team1",
    "top": 50
   }
  ```

- Filter by assigned to:
  ```json
  {
    "assigned_to": "john.doe@example.com",
    "top": 100
  }
  ```

### 2. create_work_item

**Purpose**: Create a new work item

**Test Steps**:

1. Select `create_work_item`
2. Create a simple task:
   ```json
   {
     "work_item_type": "Task",
     "title": "MCP Inspector Test Task",
     "description": "Test work item created via MCP Inspector - safe to delete"
   }
   ```
3. Verify response contains full JSON with `id` and `fields`

**Advanced Creation**:
```json
{
  "work_item_type": "Bug",
  "title": "Test Bug",
  "description": "Detailed description of the bug",
  "assigned_to": "john.doe@example.com",
  "area_path": "YourProject\\Team1",
  "iteration_path": "YourProject\\Sprint 1",
  "priority": 1,
  "tags": "testing,mcp-inspector"
}
```

**Cleanup**: Delete test work items in Azure DevOps web UI or use Azure CLI:
```bash
az boards work-item delete --id <work-item-id> --yes
```

### 3. get_work_item

**Purpose**: Get detailed work item information

**Test Steps**:

1. Use `list_work_items` to find a work item ID
2. Select `get_work_item`
3. Basic query:
   ```json
   {
     "work_item_id": 123
   }
   ```
4. Verify response shows full JSON

**With Expansion**:
```json
{
  "work_item_id": 123,
  "expand": "all"
}
```
Verify response includes relations, links, and other expanded data.

---

## Testing Pipeline Tools

### 1. list_pipelines

**Purpose**: List pipelines in the project

**Test Steps**:

1. Select `list_pipelines`
2. List all pipelines:
   ```json
   {
     "top": 25
   }
   ```
3. Verify response shows concise format:
   ```
   Found 3 pipeline(s):

   - [1] Build Pipeline
   - [2] Release Pipeline (Folder: /releases)
   - [3] Test Pipeline
   ```

**Filter by Name**:
```json
{
  "pipeline_name": "Build",
  "top": 10
}
```

**Filter by Folder**:
```json
{
  "folder_path": "/releases"
}
```

### 2. run_pipeline

**Purpose**: Trigger a pipeline run

**⚠️ Warning**: This will actually run the pipeline. Use a safe test pipeline only!

**Test Steps**:

1. Select `run_pipeline`
2. Basic run:
   ```json
   {
     "pipeline_name_or_id": "your-test-pipeline"
   }
   ```
3. Verify response shows run details with `id` and `state`

**With Parameters**:
```json
{
  "pipeline_name_or_id": "your-test-pipeline",
  "branch": "develop",
  "parameters": {
    "param1": "value1",
    "param2": "value2"
  }
}
```

**With Variables**:
```json
{
  "pipeline_name_or_id": "your-test-pipeline",
  "variables": {
    "buildConfig": "Debug",
    "runTests": "false"
  }
}
```

### 3. list_pipeline_runs

**Purpose**: List recent pipeline runs

**Test Steps**:

1. Select `list_pipeline_runs`
2. List recent runs:
   ```json
   {
     "top": 10
   }
   ```

**Filter by Pipeline**:
```json
{
  "pipeline_ids": [1, 2],
  "top": 25
}
```

**Filter by Status**:
```json
{
  "status_filter": "inProgress",
  "top": 10
}
```

**Filter by Result**:
```json
{
  "result_filter": "succeeded",
  "top": 50
}
```

### 4. cancel_pipeline_run

**Purpose**: Cancel a running pipeline build

**Test Steps**:

1. Use `run_pipeline` to start a pipeline (or use `list_pipeline_runs` to find a running build)
2. Select `cancel_pipeline_run`
3. Cancel the run:
   ```json
   {
     "build_id": 12345
   }
   ```
4. Verify response confirms cancellation

---

## Testing Variable Group Tools

### 1. list_variable_groups

**Purpose**: List variable groups in the project

**Test Steps**:

1. Select `list_variable_groups`
2. List all groups:
   ```json
   {
     "top": 50
   }
   ```
3. Verify response shows concise format:
   ```
   Found 2 variable group(s):

   - [1] Production Variables (5 variable(s))
   - [2] Test Variables (3 variable(s))
   ```

**Filter by Name**:
```json
{
  "group_name": "Production",
  "top": 10
}
```

### 2. get_variable_group

**Purpose**: Get detailed variable group information

**Test Steps**:

1. Use `list_variable_groups` to find a group ID
2. Select `get_variable_group`
3. Get group details:
   ```json
   {
     "group_id": 1
   }
   ```
4. Verify response shows full JSON with `variables` object
5. **Verify secret variables are redacted**: Values should show `***REDACTED***` for secret variables

### 3. update_variable_group_variable

**Purpose**: Update or create a variable in a group

**Test Steps**:

1. Select `update_variable_group_variable`
2. Update a variable:
   ```json
   {
     "group_id": 1,
     "variable_name": "test_var",
     "variable_value": "test_value_123",
     "is_secret": false
   }
   ```
3. Verify response confirms update
4. Use `get_variable_group` to verify the change

**Create Secret Variable**:
```json
{
  "group_id": 1,
  "variable_name": "api_key",
  "variable_value": "secret-key-value",
  "is_secret": true
}
```
Verify the response redacts the value.

**Cleanup**: Delete test variables in Azure DevOps web UI or use Azure CLI:
```bash
az pipelines variable-group variable delete \
  --group-id <group-id> \
  --name test_var \
  --yes
```

---

## Common Error Scenarios

Test error handling by intentionally triggering errors:

### 1. Authentication Failed

**Test**: Use invalid PAT token

```bash
# Temporarily set invalid PAT
export AZURE_DEVOPS_EXT_PAT="invalid-token-12345"

# Restart MCP Inspector
make dev
```

Try any tool and verify you get:
- Error code: `AUTHENTICATION_FAILED`
- Actionable message: "Set AZURE_DEVOPS_EXT_PAT environment variable..."

**Restore**: Set your valid PAT again

### 2. Resource Not Found

**Test**: Request non-existent resource

Try `get_pull_request_details` with invalid ID:
```json
{
  "pull_request_id": 999999
}
```

Verify you get:
- Error code: `RESOURCE_NOT_FOUND`
- Actionable message: "Verify the ID is correct..."

### 3. Missing Organization

**Test**: Remove AZURE_DEVOPS_ORG

```bash
# Temporarily remove org
unset AZURE_DEVOPS_ORG

# Restart MCP Inspector
make dev
```

Try any tool and verify you get:
- ValueError with message about AZURE_DEVOPS_ORG

**Restore**: Set your organization again

---

## Troubleshooting

### MCP Inspector Won't Start

**Problem**: `make dev` fails or MCP Inspector doesn't open

**Solutions**:
1. Check Azure CLI is installed:
   ```bash
   az --version
   ```

2. Verify environment variables are set:
   ```bash
   echo $AZURE_DEVOPS_EXT_PAT  # Should show your token
   echo $AZURE_DEVOPS_ORG       # Should show your org URL
   echo $AZURE_DEVOPS_PROJECT   # Should show your project
   ```

3. Check server starts manually:
   ```bash
   uv run python -m azure_devops_mcp.server
   ```

4. Check port 3000 is not in use:
   ```bash
   lsof -i :3000
   ```

### Tools Return Empty Results

**Problem**: Tools run but return "No X found"

**Solutions**:
1. Verify your project has the resources (PRs, work items, pipelines, etc.)
2. Check your PAT token has the right scopes
3. Try with `status="all"` or broader filters

### Permission Denied Errors

**Problem**: Error code `PERMISSION_DENIED`

**Solutions**:
1. Verify your PAT token has required scopes:
   - Code: Read & Write
   - Work Items: Read & Write
   - Build: Read & Execute
   - Release: Read, Write & Execute

2. Create a new PAT with correct scopes at:
   https://dev.azure.com/your-org/_usersSettings/tokens

### JSON Parse Errors

**Problem**: "Invalid JSON response" errors

**Solutions**:
1. Enable debug logging:
   ```bash
   export DEBUG=1
   make dev
   ```

2. Check stderr output for Azure CLI errors

3. Verify Azure CLI DevOps extension is installed:
   ```bash
   az extension show --name azure-devops
   ```

### Response Format Issues

**Problem**: Responses are unreadable or malformed

**Solutions**:
1. Check if tool returns JSON (create operations) vs concise (list operations)
2. Verify concise formatters in `src/azure_devops_mcp/utils/formatters.py`
3. Test with different `top` values if lists are too long

---

## Best Practices

1. **Start Simple**: Test basic list operations first before trying complex queries
2. **Use Test Data**: Create dedicated test work items/PRs for testing
3. **Clean Up**: Delete test resources after testing
4. **Document Findings**: Keep notes of any unexpected behavior or errors
5. **Test Edge Cases**: Try empty filters, large result sets, invalid IDs
6. **Verify Formats**: Check both concise (list) and JSON (create) response formats
7. **Check Security**: Verify secret variables are redacted in responses

---

## Next Steps

After manual testing with MCP Inspector:

1. Review automated E2E tests: `tests/test_e2e.py`
2. Run E2E tests: `E2E=1 make test-e2e`
3. Document any Azure CLI quirks or edge cases found
4. Update error messages if needed based on real error scenarios
5. Optimize response formats based on testing feedback

---

## Appendix: Quick Reference

### Environment Setup

```bash
export AZURE_DEVOPS_EXT_PAT="your-pat"
export AZURE_DEVOPS_ORG="https://dev.azure.com/your-org"
export AZURE_DEVOPS_PROJECT="your-project"
```

### Launch Commands

```bash
make dev              # Launch MCP Inspector
make test             # Run unit tests
E2E=1 make test-e2e   # Run E2E tests
```

### Cleanup Commands

```bash
# Delete work item
az boards work-item delete --id <id> --yes

# Abandon pull request
az repos pr update --id <id> --status abandoned

# Delete variable
az pipelines variable-group variable delete --group-id <id> --name <name> --yes
```
