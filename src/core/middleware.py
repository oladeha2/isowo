"""HTTP middleware for request context and structured access logging."""

import time
import uuid
from collections.abc import Awaitable, Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from src.core.logging import logger, request_id_var

_REQUEST_ID_HEADER = "X-Request-ID"
_SILENT_PATHS: frozenset[str] = frozenset({"/health"})


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Assign a UUID request ID to every request and log access details."""

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        request_id = str(uuid.uuid4())
        token = request_id_var.set(request_id)
        start = time.perf_counter()
        response: Response | None = None

        try:
            response = await call_next(request)
        finally:
            if request.url.path not in _SILENT_PATHS:
                duration_ms = (time.perf_counter() - start) * 1000
                status = response.status_code if response is not None else 500
                logger.info(
                    "{method} {path}?{query} status={status} duration={duration:.2f}ms",
                    method=request.method,
                    path=request.url.path,
                    query=str(request.query_params),
                    status=status,
                    duration=duration_ms,
                )
            request_id_var.reset(token)

        response.headers[_REQUEST_ID_HEADER] = request_id
        return response
