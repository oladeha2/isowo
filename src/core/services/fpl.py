"""HTTP client for the Fantasy Premier League API."""

import asyncio
from typing import Any

import httpx

from src.core.logging import logger
from src.core.settings import settings


class FPLService:
    """Async client for the FPL public API."""

    @staticmethod
    async def get_bootstrap_static() -> dict[str, Any]:
        """Fetch the full bootstrap-static payload."""
        url = f"{settings.FPL_BASE_URL}/bootstrap-static/"
        logger.info("Fetching FPL bootstrap-static from {url}", url=url)

        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=30)
            response.raise_for_status()

        return response.json()

    @staticmethod
    async def get_league_standings(league_id: int) -> list[dict[str, Any]]:
        """Fetch all pages of classic league standings."""
        all_results: list[dict[str, Any]] = []
        page = 1

        logger.info("Fetching league standings for league {id}", id=league_id)

        async with httpx.AsyncClient() as client:
            while True:
                url = (
                    f"{settings.FPL_BASE_URL}/leagues-classic/"
                    f"{league_id}/standings/?page_standings={page}"
                )
                response = await client.get(url, timeout=30)
                response.raise_for_status()
                data = response.json()

                all_results.extend(data["standings"]["results"])

                if not data["standings"]["has_next"]:
                    break
                page += 1

        logger.info(
            "Fetched {count} standings entries across {pages} page(s)",
            count=len(all_results),
            pages=page,
        )
        return all_results

    @staticmethod
    async def get_event_live(event_id: int) -> dict[str, Any]:
        """Fetch live player data for a gameweek."""
        url = f"{settings.FPL_BASE_URL}/event/{event_id}/live/"
        logger.info("Fetching live data for gameweek {gw}", gw=event_id)

        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=30)
            response.raise_for_status()

        return response.json()

    @staticmethod
    async def get_finished_gameweek_ids() -> set[int]:
        """Return the set of gameweek IDs that are fully finished."""
        data = await FPLService.get_bootstrap_static()
        return {
            event["id"]
            for event in data.get("events", [])
            if event.get("finished") and event.get("data_checked")
        }

    @staticmethod
    async def get_entry_transfers(
        entry_id: int, client: httpx.AsyncClient
    ) -> list[dict[str, Any]]:
        """Fetch all transfers for a single FPL entry."""
        url = f"{settings.FPL_BASE_URL}/entry/{entry_id}/transfers/"
        response = await client.get(url, timeout=30)
        response.raise_for_status()
        return response.json()

    @staticmethod
    async def get_entries_transfers(
        entry_ids: list[int], concurrency: int = 5
    ) -> list[dict[str, Any]]:
        """Fetch transfers for multiple entries with bounded concurrency."""
        semaphore = asyncio.Semaphore(concurrency)
        all_transfers: list[dict[str, Any]] = []

        async def _fetch(entry_id: int, client: httpx.AsyncClient) -> None:
            async with semaphore:
                try:
                    transfers = await FPLService.get_entry_transfers(entry_id, client)
                    all_transfers.extend(transfers)
                except httpx.HTTPStatusError:
                    logger.warning(
                        "Failed to fetch transfers for entry {id}",
                        id=entry_id,
                    )

        logger.info(
            "Fetching transfers for {count} entries (concurrency={c})",
            count=len(entry_ids),
            c=concurrency,
        )

        async with httpx.AsyncClient() as client:
            await asyncio.gather(*[_fetch(eid, client) for eid in entry_ids])

        logger.info(
            "Fetched {count} transfers across {entries} entries",
            count=len(all_transfers),
            entries=len(entry_ids),
        )
        return all_transfers
