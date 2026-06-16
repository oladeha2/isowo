"""Global logging configuration using loguru."""

import logging
import sys
from contextvars import ContextVar

from loguru import logger as _loguru_logger

from src.core.settings import Environment

request_id_var: ContextVar[str] = ContextVar("request_id", default="")

_LOCAL_FORMAT = (
    "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
    "<level>{level}</level> | "
    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
    "rid=<yellow>{extra[request_id]}</yellow> | "
    "<level>{message}</level>"
)

_JSON_FORMAT = (
    '{{"time":"{time:YYYY-MM-DDTHH:mm:ss.SSSZ}",'
    '"level":"{level}",'
    '"logger":"{name}",'
    '"function":"{function}",'
    '"line":{line},'
    '"request_id":"{extra[request_id]}",'
    '"message":"{message}"}}'
)


def _inject_request_id(record: dict) -> None:
    """Inject the current request_id into every log record."""
    record["extra"]["request_id"] = request_id_var.get()


logger = _loguru_logger.patch(_inject_request_id)


class _InterceptHandler(logging.Handler):
    """Redirect stdlib logging records into loguru."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        frame, depth = logging.currentframe(), 2
        while frame and frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(level, record.getMessage())


def setup_logging(*, env: Environment, log_level: str) -> None:
    """Configure loguru sinks and intercept stdlib logging."""
    logger.remove()

    is_local = env == Environment.LOCAL
    fmt = _LOCAL_FORMAT if is_local else _JSON_FORMAT

    logger.add(
        sys.stdout,
        format=fmt,
        level=log_level,
        colorize=is_local,
        serialize=False,
    )

    logging.basicConfig(handlers=[_InterceptHandler()], level=0, force=True)

    for noisy_logger in (
        "uvicorn.access",
        "uvicorn.error",
        "motor",
        "pymongo",
    ):
        logging.getLogger(noisy_logger).handlers = [_InterceptHandler()]
