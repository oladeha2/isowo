"""Transfer HTTP routes."""

from fastapi import APIRouter, Depends, Query

from src.domains.transfers.schemas import (
    AnalyticsQuery,
    ManagerAnalytics,
    TransferAnalyticsSummary,
    TransferOut,
    TransferQuery,
)
from src.domains.transfers.service import TransferService

router = APIRouter(prefix="/transfers", tags=["transfers"])


@router.get("/")
async def get_transfers(
    query: TransferQuery = Depends(TransferQuery),
) -> list[TransferOut]:
    """Return transfers with optional filtering by entry and gameweek range."""
    return await TransferService.get_transfers(query)


@router.get("/analytics/summary")
async def get_transfer_analytics_summary(
    entry_ids: list[int] = Query(..., min_length=1, max_length=3),
    game_week_start: int = Query(..., ge=1, le=38),
    game_week_end: int = Query(..., ge=1, le=38),
) -> TransferAnalyticsSummary:
    """Return an LLM-generated narrative summary of transfer analytics."""
    query = AnalyticsQuery(
        entry_ids=entry_ids,
        game_week_start=game_week_start,
        game_week_end=game_week_end,
    )
    return await TransferService.get_transfer_summary(query)


@router.get("/analytics")
async def get_transfer_analytics(
    entry_ids: list[int] = Query(..., min_length=1, max_length=3),
    game_week_start: int = Query(..., ge=1, le=38),
    game_week_end: int = Query(..., ge=1, le=38),
) -> list[ManagerAnalytics]:
    """Return transfer analytics for up to 3 managers over a gameweek range."""
    query = AnalyticsQuery(
        entry_ids=entry_ids,
        game_week_start=game_week_start,
        game_week_end=game_week_end,
    )
    return await TransferService.get_transfer_analytics(query)
