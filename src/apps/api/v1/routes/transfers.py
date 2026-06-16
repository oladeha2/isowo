"""Transfer HTTP routes."""

from fastapi import APIRouter, Depends

from src.domains.transfers.schemas import TransferOut, TransferQuery
from src.domains.transfers.service import TransferService

router = APIRouter(prefix="/transfers", tags=["transfers"])


@router.get("/")
async def get_transfers(
    query: TransferQuery = Depends(TransferQuery),
) -> list[TransferOut]:
    """Return transfers with optional filtering by entry and gameweek range."""
    return await TransferService.get_transfers(query)
