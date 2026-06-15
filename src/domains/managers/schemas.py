"""Pydantic schemas for FPL league standings responses."""

from pydantic import BaseModel


class FPLManagerStandingResponse(BaseModel):
    """Subset of fields from a league standings result entry."""

    id: int
    entry: int
    player_name: str
    entry_name: str
