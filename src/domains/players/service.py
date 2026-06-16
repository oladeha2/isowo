"""Business logic for syncing FPL players."""

from datetime import UTC, datetime

from pymongo import UpdateOne

from src.core.logging import logger
from src.domains.players.models import Player
from src.domains.players.schemas import FPLPlayerResponse


class PlayerService:
    """Handles parsing and persisting FPL player data."""

    @staticmethod
    async def get_all() -> list[Player]:
        """Return all players from the database."""
        return await Player.find_all().to_list()

    @staticmethod
    async def sync_players(players_data: list[dict]) -> int:
        """Parse, validate, and upsert all players. Returns count upserted."""
        now = datetime.now(tz=UTC)
        operations: list[UpdateOne] = []

        for raw in players_data:
            parsed = FPLPlayerResponse.model_validate(raw)
            operations.append(
                UpdateOne(
                    {"_id": parsed.id},
                    {
                        "$set": {
                            "code": parsed.code,
                            "first_name": parsed.first_name,
                            "second_name": parsed.second_name,
                            "web_name": parsed.web_name,
                            "team": parsed.team,
                            "updated_at": now,
                        },
                        "$setOnInsert": {"created_at": now},
                    },
                    upsert=True,
                )
            )

        if not operations:
            logger.warning("No players to sync")
            return 0

        collection = Player.get_pymongo_collection()
        result = await collection.bulk_write(operations, ordered=False)

        total = result.upserted_count + result.modified_count
        logger.info(
            "Player sync complete: {inserted} inserted, {modified} modified",
            inserted=result.upserted_count,
            modified=result.modified_count,
        )
        return total
