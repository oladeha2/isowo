"""Celery application entry point."""

from celery import Celery
from celery.schedules import crontab

from src.core.logging import logger, setup_logging
from src.core.settings import settings

setup_logging(env=settings.ENV, log_level=settings.LOG_LEVEL)

celery = Celery(settings.APP_NAME)
celery.autodiscover_tasks(
    ["src", "src.domains.players", "src.domains.managers", "src.domains.transfers"]
)

celery.conf.broker_url = settings.CELERY_BROKER_URL
celery.conf.result_backend = settings.CELERY_BACKEND_URL
celery.conf.beat_schedule = {
    "sync-fpl-players-every-6h": {
        "task": "sync-fpl-players",
        "schedule": 21600,
    },
    "sync-fpl-managers-daily-midnight": {
        "task": "sync-fpl-managers",
        "schedule": crontab(hour=0, minute=0),
    },
    "sync-fpl-transfers-every-30m": {
        "task": "sync-fpl-transfers",
        "schedule": 1800,
    },
    # each gameweek is completed by 9am on the following Tuesday
    "sync-fpl-transfer-points-tuesday-9am": {
        "task": "sync-fpl-transfer-points",
        "schedule": crontab(hour=13, minute=0, day_of_week=2),
    },
}


@celery.task(name="hello-world-task")
def hello_world_task() -> str:
    """Smoke-test task."""
    logger.info("Hello World from Celery")
    return "ok"
