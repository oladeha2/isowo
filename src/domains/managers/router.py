"""Manager HTTP routes."""

from fastapi import APIRouter

from src.domains.managers.models import Manager
from src.domains.managers.service import ManagerService

router = APIRouter(prefix="/managers", tags=["managers"])

manager_service = ManagerService()


@router.get("/")
async def get_managers() -> list[Manager]:
    """Return all synced league managers."""
    return await manager_service.get_all()
