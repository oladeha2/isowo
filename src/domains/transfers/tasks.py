"""Celery tasks for FPL transfer synchronisation."""

import asyncio

from src.apps.celery.main import celery
from src.core.logging import logger
from src.core.services.fpl import FPLService
from src.database.session import init_db
from src.domains.managers.models import Manager
from src.domains.transfers.models import Transfer
from src.domains.transfers.service import TransferService


async def _sync_fpl_transfers() -> int:
    await init_db(document_models=[Transfer, Manager])
    managers = await Manager.find_all().to_list()

    if not managers:
        logger.warning("No managers in database — skipping transfer sync")
        return 0

    entry_ids = [m.entry for m in managers]
    transfers_data = await FPLService.get_entries_transfers(entry_ids)
    return await TransferService.sync_transfers(transfers_data)


async def _sync_transfer_points() -> int:
    await init_db(document_models=[Transfer])
    return await TransferService.sync_transfer_points()


@celery.task(name="sync-fpl-transfers")
def sync_fpl_transfers() -> str:
    """Fetch transfers for all league managers and upsert into the database."""
    try:
        count = asyncio.run(_sync_fpl_transfers())
    except Exception:
        logger.exception("FPL transfer sync failed")
        raise
    return f"Synced {count} transfers"


@celery.task(name="sync-fpl-transfer-points")
def sync_fpl_transfer_points() -> str:
    """Enrich transfers with player points for their gameweek."""
    try:
        count = asyncio.run(_sync_transfer_points())
    except Exception:
        logger.exception("FPL transfer points sync failed")
        raise
    return f"Scored {count} transfers"
