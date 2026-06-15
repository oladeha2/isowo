"""Celery tasks for FPL player synchronisation."""

import asyncio

from src.apps.celery.main import celery
from src.core.logging import logger
from src.core.services.fpl_service import FPLService
from src.database.session import init_db
from src.domains.players.models import Player
from src.domains.players.service import PlayerService


async def _sync_fpl_players() -> int:
    await init_db(document_models=[Player])
    fpl_service = FPLService()
    player_service = PlayerService()
    
    data = await fpl_service.get_bootstrap_static()
    return await player_service.sync_players(data["elements"])


@celery.task(name="sync-fpl-players")
def sync_fpl_players() -> str:
    """Fetch all FPL players and upsert into the database."""
    try:
        count = asyncio.run(_sync_fpl_players())
    except Exception:
        logger.exception("FPL player sync failed")
        raise
    return f"Synced {count} players"
