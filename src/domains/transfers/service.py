"""Business logic for syncing FPL manager transfers."""

from datetime import UTC, datetime

from pymongo import UpdateOne

from src.core.logging import logger
from src.domains.transfers.models import Transfer
from src.domains.transfers.schemas import FPLTransferResponse


class TransferService:
    """Handles parsing and persisting FPL transfer data."""

    @staticmethod
    def _build_id(entry: int, event: int, element_in: int, element_out: int) -> str:
        return f"{entry}:{event}:{element_in}:{element_out}"

    @staticmethod
    async def sync_transfers(transfers_data: list[dict]) -> int:
        """Parse, validate, and upsert transfers. Returns count upserted."""
        now = datetime.now(tz=UTC)
        operations: list[UpdateOne] = []

        for raw in transfers_data:
            parsed = FPLTransferResponse.model_validate(raw)
            transfer_id = TransferService._build_id(
                parsed.entry, parsed.event, parsed.element_in, parsed.element_out
            )
            operations.append(
                UpdateOne(
                    {"_id": transfer_id},
                    {
                        "$set": {
                            "entry": parsed.entry,
                            "event": parsed.event,
                            "element_in": parsed.element_in,
                            "element_in_cost": parsed.element_in_cost,
                            "element_out": parsed.element_out,
                            "element_out_cost": parsed.element_out_cost,
                            "time": parsed.time,
                            "updated_at": now,
                        },
                        "$setOnInsert": {"created_at": now},
                    },
                    upsert=True,
                )
            )

        if not operations:
            logger.warning("No transfers to sync")
            return 0

        collection = Transfer.get_pymongo_collection()
        result = await collection.bulk_write(operations, ordered=False)

        total = result.upserted_count + result.modified_count
        logger.info(
            "Transfer sync complete: {inserted} inserted, {modified} modified",
            inserted=result.upserted_count,
            modified=result.modified_count,
        )
        return total
