"""Beanie document models for FPL manager transfers."""

from datetime import UTC, datetime

from beanie import Document

_EPOCH = datetime.min.replace(tzinfo=UTC)


class Transfer(Document):
    """A single FPL transfer made by a league manager."""

    id: str
    entry: int
    event: int
    element_in: int
    element_in_cost: int
    element_out: int
    element_out_cost: int
    element_in_points: int | None = None
    element_out_points: int | None = None
    time: datetime
    created_at: datetime = _EPOCH
    updated_at: datetime = _EPOCH

    class Settings:  # noqa: D106
        name = "transfers"
