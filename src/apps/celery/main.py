"""Celery application entry point."""

from celery import Celery

from src.core.logging import logger, setup_logging
from src.core.settings import settings

setup_logging(env=settings.ENV, log_level=settings.LOG_LEVEL)

celery = Celery(settings.APP_NAME)
celery.autodiscover_tasks(["src", "src.domains.players"])

celery.conf.broker_url = settings.CELERY_BROKER_URL
celery.conf.result_backend = settings.CELERY_BACKEND_URL
celery.conf.beat_schedule = {
    "sync-fpl-players-every-6h": {
        "task": "sync-fpl-players",
        "schedule": 21600,
    },
}


@celery.task(name="hello-world-task")
def hello_world_task() -> str:
    """Smoke-test task."""
    logger.info("Hello World from Celery")
    return "ok"
