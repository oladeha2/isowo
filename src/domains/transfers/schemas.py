"""Pydantic schemas for FPL transfer API responses."""

from datetime import datetime

from pydantic import BaseModel, Field


class FPLTransferResponse(BaseModel):
    """Fields returned by GET /entry/{entry_id}/transfers/."""

    element_in: int
    element_in_cost: int
    element_out: int
    element_out_cost: int
    entry: int
    event: int
    time: datetime


class TransferQuery(BaseModel):
    """Query parameters for the transfers endpoint."""

    entry_id: int | None = Field(None, description="Filter by manager entry ID")
    game_week_start: int | None = Field(None, ge=1, le=38, description="Start gameweek")
    game_week_end: int | None = Field(None, ge=1, le=38, description="End gameweek")
    limit: int = Field(50, ge=1, le=200, description="Max results to return")
    offset: int = Field(0, ge=0, description="Number of results to skip")


class PlayerSummary(BaseModel):
    """Subset of player fields embedded in transfer responses."""

    model_config = {"populate_by_name": True}

    id: int = Field(validation_alias="_id")
    code: int
    first_name: str
    second_name: str
    web_name: str


class ManagerSummary(BaseModel):
    """Subset of manager fields embedded in transfer responses."""

    model_config = {"populate_by_name": True}

    id: int = Field(validation_alias="_id")
    entry: int
    player_name: str
    entry_name: str


class TransferOut(BaseModel):
    """Single transfer returned by the API."""

    id: str
    manager: ManagerSummary | None
    event: int
    element_in: PlayerSummary | None
    element_in_cost: int
    element_out: PlayerSummary | None
    element_out_cost: int
    element_in_points: int | None = None
    element_out_points: int | None = None
    time: datetime
