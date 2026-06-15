"""Shared utility functions."""

from src.core.logging import logger


def dispatch_task(
    task_name: str,
    args: list | None = None,
    queue: str | None = None,
    countdown: int | None = None,
) -> None:
    """Fire-and-forget a Celery task with graceful error handling."""
    from src.apps.celery.main import celery

    try:
        celery.send_task(task_name, args=args, queue=queue, countdown=countdown)
    except (ConnectionError, OSError, RuntimeError):
        logger.warning(
            "Failed to dispatch Celery task {task}",
            task=task_name,
            exc_info=True,
        )
