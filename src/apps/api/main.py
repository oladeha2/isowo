"""FastAPI application entry point."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.apps.api.v1.router import router as v1_router
from src.core.logging import logger, setup_logging
from src.core.middleware import RequestContextMiddleware
from src.core.settings import settings
from src.core.utils import dispatch_task
from src.database.session import init_db
from src.domains.managers.models import Manager
from src.domains.players.models import Player
from src.domains.transfers.models import Transfer


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
    """Application startup and shutdown lifecycle."""
    setup_logging(env=settings.ENV, log_level=settings.LOG_LEVEL)

    logger.info(
        "Starting {app} in {env} environment",
        app=settings.APP_NAME,
        env=settings.ENV,
    )
    client = await init_db(document_models=[Player, Manager, Transfer])
    dispatch_task("sync-fpl-players")
    dispatch_task("sync-fpl-managers")
    dispatch_task("sync-fpl-transfers")
    dispatch_task("sync-fpl-transfer-points")
    yield
    client.close()
    logger.info("Shutting down {app}", app=settings.APP_NAME)


app = FastAPI(
    title="Isowo API",
    description=(
        "Fantasy Premier League transfer insights API. "
        "Analyses manager transfer activity and success."
    ),
    lifespan=lifespan,
)

app.add_middleware(RequestContextMiddleware)
app.include_router(v1_router)


@app.get("/")
def root():
    """Root endpoint."""
    return {"app": settings.APP_NAME, "status": "running"}


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}
