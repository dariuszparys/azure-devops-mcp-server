"""Pytest configuration and shared fixtures."""

import os

import pytest


@pytest.fixture
def mock_env_vars(monkeypatch):
    """Set up mock environment variables for testing."""
    monkeypatch.setenv("AZURE_DEVOPS_EXT_PAT", "test-pat-token")
    monkeypatch.setenv("AZURE_DEVOPS_ORG", "https://dev.azure.com/test-org")
    monkeypatch.setenv("AZURE_DEVOPS_PROJECT", "test-project")


@pytest.fixture
def mock_empty_env(monkeypatch):
    """Clear all Azure DevOps environment variables."""
    monkeypatch.delenv("AZURE_DEVOPS_EXT_PAT", raising=False)
    monkeypatch.delenv("AZURE_DEVOPS_ORG", raising=False)
    monkeypatch.delenv("AZURE_DEVOPS_PROJECT", raising=False)


# E2E Test Fixtures


def pytest_configure(config):
    """Configure pytest with E2E test setup."""
    # Skip E2E tests unless E2E=1 environment variable is set
    if not os.getenv("E2E"):
        config.option.markexpr = "not e2e"


@pytest.fixture(scope="session")
def e2e_context():
    """Get real Azure DevOps context for E2E tests.

    Requires environment variables:
    - AZURE_DEVOPS_EXT_PAT
    - AZURE_DEVOPS_ORG
    - AZURE_DEVOPS_PROJECT

    Raises:
        pytest.skip: If any required environment variable is missing
    """
    pat = os.getenv("AZURE_DEVOPS_EXT_PAT")
    org = os.getenv("AZURE_DEVOPS_ORG")
    project = os.getenv("AZURE_DEVOPS_PROJECT")

    if not pat or not org or not project:
        pytest.skip(
            "E2E tests require AZURE_DEVOPS_EXT_PAT, AZURE_DEVOPS_ORG, "
            "and AZURE_DEVOPS_PROJECT environment variables"
        )

    return {
        "organization": org,
        "project": project,
        "authenticated": True,
    }


@pytest.fixture
def e2e_test_prefix():
    """Get prefix for E2E test data to identify and clean up."""
    return "e2e-test-"


@pytest.fixture
def e2e_cleanup_items():
    """Track items created during E2E tests for cleanup.

    Returns:
        dict: Tracking dict with keys: pr_ids, work_item_ids, pipeline_run_ids
    """
    items = {
        "pr_ids": [],
        "work_item_ids": [],
        "pipeline_run_ids": [],
    }
    yield items
    # Cleanup happens in individual test teardown
