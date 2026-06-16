"""HTTP client for the Fantasy Premier League API."""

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
