"""V1 API router — aggregates all v1 route modules."""

from fastapi import APIRouter

from src.apps.api.v1.routes.managers import router as managers_router
from src.apps.api.v1.routes.players import router as players_router
from src.apps.api.v1.routes.transfers import router as transfers_router

router = APIRouter(prefix="/v1")
router.include_router(players_router)
router.include_router(managers_router)
router.include_router(transfers_router)
