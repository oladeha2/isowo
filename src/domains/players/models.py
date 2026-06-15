"""Beanie document models for FPL players."""

from datetime import UTC, datetime

from beanie import Document

_EPOCH = datetime.min.replace(tzinfo=UTC)


class Player(Document):
    """An FPL player synced from the bootstrap-static endpoint."""

    id: int
    code: int
    first_name: str
    second_name: str
    web_name: str
    team: int
    created_at: datetime = _EPOCH
    updated_at: datetime = _EPOCH

    class Settings:  # noqa: D106
        name = "players"
