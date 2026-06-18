"""Unit tests for TransferService query methods and schema validation."""

from datetime import UTC, datetime
from typing import Any

import pytest
from pydantic import ValidationError

from src.domains.transfers.schemas import AnalyticsQuery, TransferQuery
from src.domains.transfers.service import TransferService

pytestmark = pytest.mark.unit

_TIME = datetime(2024, 1, 1, tzinfo=UTC)


def _transfer_doc(**overrides: Any) -> dict[str, Any]:
    """Build a post-aggregation transfer document with sensible defaults."""
    doc: dict[str, Any] = {
        "_id": "1:5:100:200",
        "entry": 1,
        "event": 5,
        "element_in_cost": 75,
        "element_out_cost": 70,
        "element_in_points": 12,
        "element_out_points": 4,
        "time": _TIME,
        "manager": {
            "_id": 1,
            "entry": 1,
            "player_name": "Ada Lovelace",
            "entry_name": "Team Ada",
        },
        "element_in_player": {
            "_id": 100,
            "code": 111,
            "first_name": "Mohamed",
            "second_name": "Salah",
            "web_name": "Salah",
        },
        "element_out_player": {
            "_id": 200,
            "code": 222,
            "first_name": "Harry",
            "second_name": "Kane",
            "web_name": "Kane",
        },
    }
    doc.update(overrides)
    return doc


def _match_stage(pipeline: list[dict[str, Any]]) -> dict[str, Any] | None:
    for stage in pipeline:
        if "$match" in stage:
            return stage["$match"]
    return None


@pytest.mark.parametrize(
    ("query", "expected_match"),
    [
        (TransferQuery(), None),
        (TransferQuery(entry_id=7), {"entry": 7}),
        (
            TransferQuery(game_week_start=3, game_week_end=6),
            {"event": {"$gte": 3, "$lte": 6}},
        ),
        (
            TransferQuery(entry_id=2, game_week_start=4),
            {"entry": 2, "event": {"$gte": 4}},
        ),
    ],
)
async def test_get_transfers_builds_match_stage(
    fake_transfer_collection: Any,
    query: TransferQuery,
    expected_match: dict[str, Any] | None,
) -> None:
    collection = fake_transfer_collection([])

    await TransferService.get_transfers(query)

    assert _match_stage(collection.pipelines[0]) == expected_match


async def test_get_transfers_applies_pagination(fake_transfer_collection: Any) -> None:
    collection = fake_transfer_collection([])

    await TransferService.get_transfers(TransferQuery(limit=10, offset=20))

    pipeline = collection.pipelines[0]
    assert {"$skip": 20} in pipeline
    assert {"$limit": 10} in pipeline


async def test_get_transfers_maps_documents(fake_transfer_collection: Any) -> None:
    fake_transfer_collection([_transfer_doc(), _transfer_doc(_id="2:5:100:200", manager=None)])

    result = await TransferService.get_transfers(TransferQuery())

    assert len(result) == 2

    full = result[0]
    assert full.id == "1:5:100:200"
    assert full.manager is not None
    assert full.manager.entry == 1
    assert full.element_in is not None
    assert full.element_in.web_name == "Salah"
    assert full.element_in_points == 12

    partial = result[1]
    assert partial.manager is None


async def test_get_transfer_analytics_computes_stats(
    fake_transfer_collection: Any,
) -> None:
    fake_transfer_collection(
        [
            _transfer_doc(_id="1:5", element_in_points=12, element_out_points=4),
            _transfer_doc(_id="1:6", event=6, element_in_points=2, element_out_points=9),
        ]
    )

    result = await TransferService.get_transfer_analytics(
        AnalyticsQuery(entry_ids=[1], game_week_start=1, game_week_end=10)
    )

    assert len(result) == 1
    analytics = result[0]
    assert analytics.manager.entry == 1
    assert analytics.total_trades == 2
    assert analytics.total_roi == 1  # (12-4) + (2-9)
    assert analytics.avg_roi == 0.5
    assert analytics.hit_rate == 0.5
    assert analytics.best_transfer is not None
    assert analytics.best_transfer.roi == 8
    assert analytics.worst_transfer is not None
    assert analytics.worst_transfer.roi == -7


@pytest.mark.parametrize(
    ("schema", "kwargs"),
    [
        (TransferQuery, {"game_week_start": 6, "game_week_end": 3}),
        (AnalyticsQuery, {"entry_ids": [1], "game_week_start": 6, "game_week_end": 3}),
    ],
)
def test_gameweek_range_rejects_start_after_end(schema: type, kwargs: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        schema(**kwargs)


@pytest.mark.parametrize(
    ("schema", "kwargs"),
    [
        (TransferQuery, {"game_week_start": 3, "game_week_end": 6}),
        (TransferQuery, {"game_week_start": 5, "game_week_end": 5}),
        (TransferQuery, {}),
        (AnalyticsQuery, {"entry_ids": [1], "game_week_start": 3, "game_week_end": 6}),
        (AnalyticsQuery, {"entry_ids": [1], "game_week_start": 5, "game_week_end": 5}),
    ],
)
def test_gameweek_range_accepts_valid(schema: type, kwargs: dict[str, Any]) -> None:
    schema(**kwargs)
