"""Player HTTP routes."""

from fastapi import APIRouter

from src.domains.players.models import Player
from src.domains.players.service import PlayerService

router = APIRouter(prefix="/players", tags=["players"])

player_service = PlayerService()


@router.get("/")
async def get_players() -> list[Player]:
    """Return all synced FPL players."""
    return await player_service.get_all()
