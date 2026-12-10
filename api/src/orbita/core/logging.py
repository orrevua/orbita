"""Log de acesso sem dado de saúde: só user_id, rota, status e duração.

Nunca logar corpo de request ou response (LGPD, seção 4 da spec).
"""

import logging
import time
from collections.abc import Awaitable, Callable

from fastapi import Request, Response

logger = logging.getLogger("orbita.access")


def configure_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


async def access_log_middleware(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    started = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - started) * 1000, 1)
    user_id = getattr(request.state, "user_id", "-")
    logger.info(
        "%s %s user=%s status=%s %sms",
        request.method,
        request.url.path,
        user_id,
        response.status_code,
        duration_ms,
    )
    return response
