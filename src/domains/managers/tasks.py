"""Celery tasks for FPL league manager synchronisation."""

import asyncio

from src.apps.celery.main import celery
from src.core.logging import logger
from src.core.services.fpl import FPLService
from src.core.settings import settings
from src.database.session import init_db
from src.domains.managers.models import Manager
from src.domains.managers.service import ManagerService


async def _sync_fpl_managers() -> int:
    await init_db(document_models=[Manager])
    standings = await FPLService.get_league_standings(settings.LEAGUE_ID)
    return await ManagerService.sync_managers(standings, settings.LEAGUE_ID)


@celery.task(name="sync-fpl-managers")
def sync_fpl_managers() -> str:
    """Fetch all league managers and upsert into the database."""
    try:
        count = asyncio.run(_sync_fpl_managers())
    except Exception:
        logger.exception("FPL manager sync failed")
        raise
    return f"Synced {count} managers"
