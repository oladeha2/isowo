"""Business logic for syncing FPL league managers."""

from datetime import UTC, datetime

from pymongo import UpdateOne

from src.core.logging import logger
from src.domains.managers.models import Manager
from src.domains.managers.schemas import FPLManagerStandingResponse


class ManagerService:
    """Handles parsing and persisting FPL league manager data."""

    @staticmethod
    async def get_all() -> list[Manager]:
        """Return all managers from the database."""
        return await Manager.find_all().to_list()

    @staticmethod
    async def sync_managers(standings_data: list[dict], league_id: int) -> int:
        """Parse, validate, and upsert all managers. Returns count upserted."""
        now = datetime.now(tz=UTC)
        operations: list[UpdateOne] = []

        for raw in standings_data:
            parsed = FPLManagerStandingResponse.model_validate(raw)
            operations.append(
                UpdateOne(
                    {"_id": parsed.id},
                    {
                        "$set": {
                            "entry": parsed.entry,
                            "league_id": league_id,
                            "player_name": parsed.player_name,
                            "entry_name": parsed.entry_name,
                            "updated_at": now,
                        },
                        "$setOnInsert": {"created_at": now},
                    },
                    upsert=True,
                )
            )

        if not operations:
            logger.warning("No managers to sync")
            return 0

        collection = Manager.get_pymongo_collection()
        result = await collection.bulk_write(operations, ordered=False)

        total = result.upserted_count + result.modified_count
        logger.info(
            "Manager sync complete: {inserted} inserted, {modified} modified",
            inserted=result.upserted_count,
            modified=result.modified_count,
        )
        return total
