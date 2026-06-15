"""Beanie document models for FPL league managers."""

from datetime import UTC, datetime

from beanie import Document

_EPOCH = datetime.min.replace(tzinfo=UTC)


class Manager(Document):
    """A manager (league member) synced from the FPL standings endpoint."""

    id: int
    entry: int
    league_id: int
    player_name: str
    entry_name: str
    created_at: datetime = _EPOCH
    updated_at: datetime = _EPOCH

    class Settings:  # noqa: D106
        name = "managers"
