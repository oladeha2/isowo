"""V1 API router — aggregates all v1 route modules."""

from fastapi import APIRouter

from src.domains.managers.router import router as managers_router
from src.domains.players.router import router as players_router

router = APIRouter(prefix="/v1")
router.include_router(players_router)
router.include_router(managers_router)
