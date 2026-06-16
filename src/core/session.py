"""MongoDB connection and Beanie ODM initialisation."""

from beanie import init_beanie
from pymongo import AsyncMongoClient

from src.core.logging import logger
from src.core.settings import settings


async def init_db(document_models: list | None = None) -> AsyncMongoClient:
    """Initialise Beanie with a fresh client and return it for lifecycle management."""
    client = AsyncMongoClient(settings.MONGODB_URL)
    db = client[settings.MONGODB_DB_NAME]

    await init_beanie(
        database=db,
        document_models=document_models or [],
    )

    logger.info(
        "MongoDB connected: {url} / db={db}",
        url=settings.MONGODB_URL.split("@")[-1],
        db=settings.MONGODB_DB_NAME,
    )
    return client
