"""Tests for response formatters."""

import json
from datetime import datetime, timedelta, timezone

from azure_devops_mcp.utils.formatters import (
    format_pipeline_list_concise,
    format_pipeline_run_concise,
    format_pr_list_concise,
    format_response,
    format_variable_group_list_concise,
    format_work_item_list_concise,
)
from azure_devops_mcp.utils.formatting_helpers import get_relative_time


def test_get_relative_time():
    """Test relative time formatting."""
    # Test days ago (flexible assertion to avoid timing race conditions)
    past = datetime.now(timezone.utc) - timedelta(days=2, hours=12)
    result = get_relative_time(past.isoformat())
    assert "day" in result and "ago" in result

    # Test hours ago
    past = datetime.now(timezone.utc) - timedelta(hours=3, minutes=30)
    result = get_relative_time(past.isoformat())
    assert "hour" in result and "ago" in result

    # Test minutes ago
    past = datetime.now(timezone.utc) - timedelta(minutes=5, seconds=30)
    result = get_relative_time(past.isoformat())
    assert "minute" in result and "ago" in result

    # Test just now
    past = datetime.now(timezone.utc) - timedelta(seconds=30)
    result = get_relative_time(past.isoformat())
    assert "just now" in result

    # Test invalid input (fallback)
    result = get_relative_time("invalid-date")
    assert result == "invalid-date"


def test_format_response_json():
    """Test JSON format response."""
    data = {"key": "value", "number": 123}
    result = format_response(data, "json", "unknown")

    assert json.loads(result) == data


def test_format_pr_list_concise():
    """Test formatting PR list in concise mode with markdown."""
    created = (datetime.now(timezone.utc) - timedelta(days=2, hours=12)).isoformat()
    prs = [
        {
            "pullRequestId": 123,
            "title": "Add feature",
            "createdBy": {"displayName": "Alice"},
            "creationDate": created,
            "sourceRefName": "refs/heads/feature",
            "targetRefName": "refs/heads/main",
        }
    ]

    result = format_pr_list_concise(prs)

    assert "## Pull Requests" in result
    assert "**#123" in result
    assert "Add feature" in result
    assert "Alice" in result
    assert "main ← feature" in result
    assert "day" in result and "ago" in result


def test_format_pr_list_empty():
    """Test formatting empty PR list."""
    result = format_pr_list_concise([])
    assert "No pull requests found" in result


def test_format_work_item_list_concise():
    """Test formatting work item list in concise mode with markdown."""
    items = [
        {
            "id": 456,
            "fields": {
                "System.WorkItemType": "Bug",
                "System.Title": "Fix login",
                "System.State": "Active",
                "System.AssignedTo": {"displayName": "Bob"},
            },
        }
    ]

    result = format_work_item_list_concise(items)

    assert "## Work Items" in result
    assert "**#456**" in result
    assert "Bug" in result
    assert "Fix login" in result
    assert "Active" in result
    assert "Bob" in result


def test_format_work_item_list_empty():
    """Test formatting empty work item list."""
    result = format_work_item_list_concise([])
    assert "No work items found" in result


def test_format_pipeline_list_concise():
    """Test formatting pipeline list in concise mode with markdown."""
    pipelines = [{"id": 789, "name": "CI-Build", "folder": "/Production"}]

    result = format_pipeline_list_concise(pipelines)

    assert "## Pipelines" in result
    assert "**[789]**" in result
    assert "CI-Build" in result
    assert "Production" in result


def test_format_pipeline_list_empty():
    """Test formatting empty pipeline list."""
    result = format_pipeline_list_concise([])
    assert "No pipelines found" in result


def test_format_variable_group_list_concise():
    """Test formatting variable group list in concise mode with markdown."""
    groups = [
        {
            "id": 101,
            "name": "Prod-Config",
            "variables": {"VAR1": "val1", "VAR2": "val2"},
        }
    ]

    result = format_variable_group_list_concise(groups)

    assert "## Variable Groups" in result
    assert "**[101]**" in result
    assert "Prod-Config" in result
    assert "2 variable(s)" in result


def test_format_variable_group_list_empty():
    """Test formatting empty variable group list."""
    result = format_variable_group_list_concise([])
    assert "No variable groups found" in result


def test_format_pipeline_run_concise():
    """Test formatting pipeline run list in concise mode with markdown."""
    created = (datetime.now(timezone.utc) - timedelta(hours=2, minutes=30)).isoformat()
    runs = [
        {
            "id": 12345,
            "pipeline": {"name": "CI-Build"},
            "status": "completed",
            "result": "succeeded",
            "createdDate": created,
        }
    ]

    result = format_pipeline_run_concise(runs)

    assert "## Pipeline Runs" in result
    assert "**Run #12345**" in result
    assert "CI-Build" in result
    assert "completed" in result
    assert "succeeded" in result
    assert "hour" in result and "ago" in result


def test_format_pipeline_run_empty():
    """Test formatting empty pipeline run list."""
    result = format_pipeline_run_concise([])
    assert "No pipeline runs found" in result
