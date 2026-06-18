"""Unit tests for TransferService query methods and schema validation."""

from datetime import UTC, datetime
from typing import Any

import pytest

from src.domains.transfers.schemas import AnalyticsQuery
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
