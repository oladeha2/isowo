"""Shared fixtures for the unit test suite."""

from collections.abc import Iterator
from typing import Any
from unittest.mock import patch

import pytest


class _FakeCursor:
    """Minimal async cursor returning canned documents."""

    def __init__(self, docs: list[dict[str, Any]]) -> None:
        self._docs = docs

    async def to_list(self, length: int | None = None) -> list[dict[str, Any]]:
        return self._docs


class FakeCollection:
    """Stand-in for a pymongo collection that records pipelines."""

    def __init__(self, docs: list[dict[str, Any]]) -> None:
        self._docs = docs
        self.pipelines: list[list[dict[str, Any]]] = []

    async def aggregate(self, pipeline: list[dict[str, Any]]) -> _FakeCursor:
        self.pipelines.append(pipeline)
        return _FakeCursor(self._docs)


@pytest.fixture
def fake_transfer_collection() -> Iterator[Any]:
    """Patch Transfer.get_pymongo_collection with a fake collection factory."""

    def _install(docs: list[dict[str, Any]] | None = None) -> FakeCollection:
        collection = FakeCollection(docs or [])
        patch(
            "src.domains.transfers.service.Transfer.get_pymongo_collection",
            return_value=collection,
        ).start()
        return collection

    yield _install
    patch.stopall()
