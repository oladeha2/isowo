"""Unit test conftest: auto-mark all tests as unit."""

import pytest


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Automatically apply the 'unit' marker to every test in this directory."""
    for item in items:
        item.add_marker(pytest.mark.unit)
