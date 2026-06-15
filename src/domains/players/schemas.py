"""Pydantic schemas for FPL player API responses."""

from pydantic import BaseModel


class FPLPlayerResponse(BaseModel):
    """Subset of fields returned by the bootstrap-static elements array."""

    id: int
    code: int
    first_name: str
    second_name: str
    web_name: str
    team: int
