"""Integration test conftest: auto-mark all tests as integration."""

import pytest


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Automatically apply the 'integration' marker to every test."""
    for item in items:
        item.add_marker(pytest.mark.integration)
