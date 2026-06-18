"""Pydantic schemas for FPL transfer API responses."""

from datetime import datetime
from typing import Self

from pydantic import BaseModel, Field, computed_field, model_validator


def _check_gw_range(start: int | None, end: int | None) -> None:
    """Ensure the start gameweek does not exceed the end gameweek."""
    if start is not None and end is not None and start > end:
        raise ValueError("game_week_start cannot be greater than game_week_end")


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

    @model_validator(mode="after")
    def _validate_gw_range(self) -> Self:
        _check_gw_range(self.game_week_start, self.game_week_end)
        return self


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


class TransferDetail(BaseModel):
    """A single scored transfer with computed ROI."""

    id: str
    event: int
    element_in: PlayerSummary | None
    element_in_cost: int
    element_out: PlayerSummary | None
    element_out_cost: int
    element_in_points: int | None = None
    element_out_points: int | None = None
    time: datetime

    @computed_field  # type: ignore[prop-decorator]
    @property
    def roi(self) -> int | None:
        if self.element_in_points is None or self.element_out_points is None:
            return None
        return self.element_in_points - self.element_out_points


class AnalyticsQuery(BaseModel):
    """Query parameters for the transfer analytics endpoint."""

    entry_ids: list[int] = Field(
        ..., min_length=1, max_length=3, description="Manager entry IDs to analyse"
    )
    game_week_start: int = Field(..., ge=1, le=38, description="Start gameweek")
    game_week_end: int = Field(..., ge=1, le=38, description="End gameweek")

    @model_validator(mode="after")
    def _validate_gw_range(self) -> Self:
        _check_gw_range(self.game_week_start, self.game_week_end)
        return self


class ManagerAnalytics(BaseModel):
    """Transfer analytics for a single manager over a gameweek range."""

    manager: ManagerSummary
    transfers: list[TransferDetail]
    best_transfer: TransferDetail | None
    worst_transfer: TransferDetail | None
    total_trades: int
    avg_roi: float | None
    total_roi: int | None
    hit_rate: float | None

    @computed_field  # type: ignore[prop-decorator]
    @property
    def total_transfers(self) -> int:
        return len(self.transfers)


class EvidenceItem(BaseModel):
    """A single piece of evidence backing an LLM claim."""

    claim: str
    data_points: list[str]
    transfer_ids: list[str]


class TransferAnalyticsSummary(BaseModel):
    """LLM-generated narrative summary of transfer analytics."""

    narrative: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    evidence: list[EvidenceItem]
    managers_analysed: list[ManagerSummary]
