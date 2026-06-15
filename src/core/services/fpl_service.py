"""HTTP client for the Fantasy Premier League API."""

from typing import Any

import httpx

from src.core.logging import logger
from src.core.settings import settings


class FPLService:
    """Async client for the FPL public API."""

    def __init__(self, base_url: str = settings.FPL_BASE_URL) -> None:
        self.base_url = base_url

    async def get_bootstrap_static(self) -> dict[str, Any]:
        """Fetch the full bootstrap-static payload."""
        url = f"{self.base_url}/bootstrap-static/"
        logger.info("Fetching FPL bootstrap-static from {url}", url=url)

        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=30)
            response.raise_for_status()

        return response.json()
