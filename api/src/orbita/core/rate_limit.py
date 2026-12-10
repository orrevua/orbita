"""Rate limit em memória, suficiente para uma instância no MVP.

TODO: trocar por um contador em Redis quando houver mais de uma instância.
"""

import time
from collections import defaultdict, deque

from orbita.core.errors import RateLimited

_hits: dict[str, deque[float]] = defaultdict(deque)


def check(key: str, *, limit: int, window_seconds: int) -> None:
    now = time.monotonic()
    bucket = _hits[key]
    while bucket and now - bucket[0] > window_seconds:
        bucket.popleft()
    if len(bucket) >= limit:
        raise RateLimited()
    bucket.append(now)


def reset() -> None:
    _hits.clear()
