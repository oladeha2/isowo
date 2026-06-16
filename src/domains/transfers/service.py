"""Business logic for syncing and querying FPL manager transfers."""

from collections import defaultdict
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel
from pymongo import DESCENDING, UpdateOne

from src.core.logging import logger
from src.core.services.fpl import FPLService
from src.domains.transfers.models import Transfer
from src.domains.transfers.schemas import (
    FPLTransferResponse,
    ManagerSummary,
    PlayerSummary,
    TransferOut,
    TransferQuery,
)


class TransferService:
    """Handles parsing, persisting, and querying FPL transfer data."""

    @staticmethod
    def _build_id(entry: int, event: int, element_in: int, element_out: int) -> str:
        return f"{entry}:{event}:{element_in}:{element_out}"

    @staticmethod
    async def get_transfers(query: TransferQuery) -> list[TransferOut]:
        """Query transfers with optional filters, joining player data."""
        match_stage: dict[str, Any] = {}

        if query.entry_id is not None:
            match_stage["entry"] = query.entry_id
        if query.game_week_start is not None:
            match_stage.setdefault("event", {})["$gte"] = query.game_week_start
        if query.game_week_end is not None:
            match_stage.setdefault("event", {})["$lte"] = query.game_week_end

        pipeline: list[dict[str, Any]] = []
        if match_stage:
            pipeline.append({"$match": match_stage})

        pipeline.extend(
            [
                {"$sort": {"event": DESCENDING, "time": DESCENDING}},
                {"$skip": query.offset},
                {"$limit": query.limit},
                {
                    "$lookup": {
                        "from": "players",
                        "localField": "element_in",
                        "foreignField": "_id",
                        "as": "_player_in",
                    }
                },
                {
                    "$lookup": {
                        "from": "players",
                        "localField": "element_out",
                        "foreignField": "_id",
                        "as": "_player_out",
                    }
                },
                {
                    "$lookup": {
                        "from": "managers",
                        "localField": "entry",
                        "foreignField": "entry",
                        "as": "_manager",
                    }
                },
                {
                    "$addFields": {
                        "element_in_player": {"$arrayElemAt": ["$_player_in", 0]},
                        "element_out_player": {"$arrayElemAt": ["$_player_out", 0]},
                        "manager": {"$arrayElemAt": ["$_manager", 0]},
                    }
                },
                {"$unset": ["_player_in", "_player_out", "_manager"]},
            ]
        )

        collection = Transfer.get_pymongo_collection()
        cursor = await collection.aggregate(pipeline)
        docs = await cursor.to_list(length=query.limit)

        def _validate[T: BaseModel](doc: dict, key: str, model: type[T]) -> T | None:
            data = doc.get(key)
            return model.model_validate(data) if data else None

        return [
            TransferOut(
                id=doc["_id"],
                manager=_validate(doc, "manager", ManagerSummary),
                event=doc["event"],
                element_in=_validate(doc, "element_in_player", PlayerSummary),
                element_in_cost=doc["element_in_cost"],
                element_out=_validate(doc, "element_out_player", PlayerSummary),
                element_out_cost=doc["element_out_cost"],
                element_in_points=doc.get("element_in_points"),
                element_out_points=doc.get("element_out_points"),
                time=doc["time"],
            )
            for doc in docs
        ]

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

    @staticmethod
    async def sync_transfer_points() -> int:
        """Enrich unscored transfers with player points from finished gameweeks."""
        finished_gws = await FPLService.get_finished_gameweek_ids()
        if not finished_gws:
            logger.info("No finished gameweeks — nothing to score")
            return 0

        collection = Transfer.get_pymongo_collection()
        cursor = collection.find(
            {"element_in_points": None, "event": {"$in": list(finished_gws)}},
            projection={"_id": 1, "event": 1, "element_in": 1, "element_out": 1},
        )
        unscored = await cursor.to_list(length=None)

        if not unscored:
            logger.info("All transfers already scored")
            return 0

        by_event: dict[int, list[dict]] = defaultdict(list)
        for doc in unscored:
            by_event[doc["event"]].append(doc)

        logger.info(
            "Scoring {transfers} transfers across {gws} gameweek(s)",
            transfers=len(unscored),
            gws=len(by_event),
        )

        now = datetime.now(tz=UTC)
        operations: list[UpdateOne] = []

        for event_id, transfers in by_event.items():
            live_data = await FPLService.get_event_live(event_id)
            points_map: dict[int, int] = {
                el["id"]: el["stats"]["total_points"] for el in live_data.get("elements", [])
            }

            operations.extend(
                UpdateOne(
                    {"_id": doc["_id"]},
                    {
                        "$set": {
                            "element_in_points": points_map.get(doc["element_in"], 0),
                            "element_out_points": points_map.get(doc["element_out"], 0),
                            "updated_at": now,
                        }
                    },
                )
                for doc in transfers
            )

        if not operations:
            return 0

        result = await collection.bulk_write(operations, ordered=False)
        total = result.modified_count
        logger.info("Scored {count} transfers with points", count=total)
        return total
