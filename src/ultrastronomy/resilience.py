"""Resilience helpers for external astronomical data services.

Distinguishes transient service outages (HTTP 429/5xx, timeouts, connection
errors) from permanent errors (HTTP 4xx, budget exhaustion) and supports
bounded exponential backoff and official mirror fallback.
"""

from __future__ import annotations

import time
import urllib.error
from typing import Callable, Sequence, TypeVar

from . import fink

T = TypeVar("T")

TRANSIENT_HTTP_CODES = {408, 429, 500, 502, 503, 504}
VIZIER_MIRRORS = (
    "https://vizier.cfa.harvard.edu",
    "https://vizier.cds.unistra.fr",
)


def is_transient(exc: BaseException) -> bool:
    """True when retrying after a backoff delay is sensible."""
    if isinstance(exc, fink.BudgetExceeded):
        return False
    if isinstance(exc, urllib.error.HTTPError):
        return exc.code in TRANSIENT_HTTP_CODES
    if isinstance(exc, (TimeoutError, ConnectionError, urllib.error.URLError)):
        return True
    return False


def with_retry(
    fn: Callable[[], T],
    *,
    max_attempts: int = 3,
    base_delay: float = 2.0,
    max_delay: float = 60.0,
    sleep: Callable[[float], None] = time.sleep,
) -> T:
    """Call `fn()` with bounded exponential backoff on transient failures."""
    attempt = 0
    while True:
        attempt += 1
        try:
            return fn()
        except Exception as exc:
            if attempt >= max_attempts or not is_transient(exc):
                raise
            delay = min(base_delay * (2 ** (attempt - 1)), max_delay)
            sleep(delay)


def with_mirrors(
    mirrors: Sequence[str],
    fn: Callable[[str], T],
    *,
    max_attempts_per_mirror: int = 2,
    base_delay: float = 1.0,
    sleep: Callable[[float], None] = time.sleep,
) -> T:
    """Try each official mirror in order with bounded retries on transient errors."""
    last_exc: Exception | None = None
    for mirror in mirrors:
        try:
            return with_retry(
                lambda m=mirror: fn(m),
                max_attempts=max_attempts_per_mirror,
                base_delay=base_delay,
                sleep=sleep,
            )
        except Exception as exc:
            last_exc = exc
            if not is_transient(exc):
                raise
    assert last_exc is not None
    raise last_exc
