"""Tests for context manager."""

import pytest

from azure_devops_mcp.utils.context import get_context, validate_context


def test_get_context_with_all_vars(mock_env_vars):
    """Test getting context with all environment variables set."""
    context = get_context()

    assert context.organization == "https://dev.azure.com/test-org"
    assert context.project == "test-project"
    assert context.authenticated is True


def test_get_context_without_pat(monkeypatch, mock_env_vars):
    """Test getting context without PAT token."""
    monkeypatch.delenv("AZURE_DEVOPS_EXT_PAT")

    context = get_context()

    assert context.organization == "https://dev.azure.com/test-org"
    assert context.project == "test-project"
    assert context.authenticated is False


def test_get_context_empty_env(mock_empty_env):
    """Test getting context with no environment variables."""
    context = get_context()

    assert context.organization == ""
    assert context.project == ""
    assert context.authenticated is False


def test_validate_context_success(mock_env_vars):
    """Test validating a valid context."""
    context = get_context()
    validate_context(context)  # Should not raise


def test_validate_context_missing_pat(monkeypatch, mock_env_vars):
    """Test validation fails without PAT token."""
    monkeypatch.delenv("AZURE_DEVOPS_EXT_PAT")
    context = get_context()

    with pytest.raises(ValueError, match="PAT token not found"):
        validate_context(context)


def test_validate_context_missing_org(monkeypatch, mock_env_vars):
    """Test validation fails without organization."""
    monkeypatch.delenv("AZURE_DEVOPS_ORG")
    context = get_context()

    with pytest.raises(ValueError, match="organization not configured"):
        validate_context(context)


def test_validate_context_missing_project(monkeypatch, mock_env_vars):
    """Test validation fails without project."""
    monkeypatch.delenv("AZURE_DEVOPS_PROJECT")
    context = get_context()

    with pytest.raises(ValueError, match="project not configured"):
        validate_context(context)


def test_validate_context_without_project_requirement(monkeypatch, mock_env_vars):
    """Test validation succeeds without project when not required."""
    monkeypatch.delenv("AZURE_DEVOPS_PROJECT")
    context = get_context()

    validate_context(context, require_project=False)  # Should not raise
