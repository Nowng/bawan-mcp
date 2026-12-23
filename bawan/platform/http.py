"""HTTP resilience: retry, circuit breaker, and rate limiting — synchronous.

This is the SYNC port of maverick's ``platform/http.py`` (the only maverick module that wraps
outbound HTTP with retry / circuit-breaking / rate-limiting). Where maverick is async
(``asyncio.Lock``, ``httpx.AsyncClient``), bawan uses ``threading.Lock`` and ``requests`` —
FastMCP runs our sync tools in worker threads, so blocking here is fine and keeps the whole
platform single-stack (see the P1 design doc §5.3).

The breaker keeps the reference's *generation* semantics: every open/reset bumps a generation
counter, and a result from a call admitted before a newer open or reset is ignored for state
transitions, so a slow in-flight call cannot stomp on a breaker that was reset underneath it. In
HALF_OPEN exactly one probe is admitted; a probe failure re-opens with a fresh recovery window.

Provenance: ported from maverick-mcp ``maverick/platform/http.py`` (async → sync). See spec
``bawan.platform.http-resilience``.
"""

import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, TypeVar

import requests

T = TypeVar("T")

_DEFAULT_RETRY_STATUSES = frozenset({429, 500, 502, 503, 504})

# Transport-level failures worth retrying (connection refused/reset, read/connect timeout).
# HTTP status failures are handled via retry_statuses, not by exception.
_TRANSPORT_ERRORS = (requests.exceptions.ConnectionError, requests.exceptions.Timeout)


class CircuitOpenError(Exception):
    """Raised when a call is rejected because the breaker is open."""

    def __init__(self, name: str, seconds_until_half_open: float) -> None:
        self.name = name
        self.seconds_until_half_open = seconds_until_half_open
        super().__init__(
            f"Circuit breaker '{name}' is open; retry in {seconds_until_half_open:.2f}s"
        )


@dataclass
class _DefaultSettings:
    """P1 stand-in for the settings the breaker / limiter / retry read.

    A config-backed ``HttpSettings`` arrives in P3 (spec ``bawan.platform.config``); until then
    P1 passes settings explicitly and these defaults back the ``settings=None`` path.
    """

    timeout: float = 20.0
    retries: int = 3
    backoff_base: float = 0.3
    rate: float = 5.0
    threshold: int = 5
    recovery: float = 60.0


class CircuitBreaker:
    """Per-service circuit breaker: CLOSED -> OPEN -> HALF_OPEN -> CLOSED.

    Counts consecutive failures. Opens once ``settings.threshold`` is reached. After the
    ``settings.recovery`` window elapses, a single call is let through as a probe in HALF_OPEN:
    success closes the breaker, failure re-opens it with a fresh recovery window. A
    ``threading.Lock`` guards state/counter transitions so that only the thread that performs the
    open->half_open transition becomes the probe; every other concurrently-waiting caller fails
    fast with ``CircuitOpenError`` instead of queueing behind the probe.
    """

    def __init__(self, name: str, settings: Any) -> None:
        self.name = name
        self._settings = settings
        self._state = "closed"
        self._failure_count = 0
        self._opened_at: float | None = None
        self._lock = threading.Lock()
        self._generation = 0

    @property
    def state(self) -> str:
        return self._state

    def reset(self) -> None:
        """Reset the breaker to CLOSED with no recorded failures."""
        with self._lock:
            self._state = "closed"
            self._failure_count = 0
            self._opened_at = None
            self._generation += 1

    def _open(self) -> None:
        """Start a new recovery window, invalidating older in-flight calls."""
        self._state = "open"
        self._opened_at = time.monotonic()
        self._generation += 1

    def _seconds_until_half_open(self) -> float:
        if self._opened_at is None:
            return 0.0
        elapsed = time.monotonic() - self._opened_at
        remaining = self._settings.recovery - elapsed
        return max(0.0, remaining)

    def call(self, fn: Callable[..., T], *args: Any, **kwargs: Any) -> T:
        is_probe = False
        with self._lock:
            if self._state == "open":
                if self._seconds_until_half_open() > 0:
                    raise CircuitOpenError(self.name, self._seconds_until_half_open())
                # Recovery window elapsed: this thread becomes the sole probe.
                self._state = "half_open"
                is_probe = True
            elif self._state == "half_open":
                # A probe is already in flight; fail fast rather than queueing behind its outcome.
                raise CircuitOpenError(self.name, self._seconds_until_half_open())
            generation = self._generation

        try:
            result = fn(*args, **kwargs)
        except Exception:
            with self._lock:
                if generation == self._generation:
                    if is_probe:
                        self._open()
                    else:
                        self._failure_count += 1
                        if self._failure_count >= self._settings.threshold:
                            self._open()
            raise
        else:
            with self._lock:
                if generation == self._generation:
                    self._failure_count = 0
                    self._state = "closed"
                    self._opened_at = None
            return result


_breakers: dict = {}


def get_breaker(name: str, settings: Any = None) -> CircuitBreaker:
    """Return the process-global breaker for ``name``, creating it on first use."""
    if name not in _breakers:
        _breakers[name] = CircuitBreaker(name, settings or _DefaultSettings())
    return _breakers[name]


def reset_breakers() -> None:
    """Clear the process-global breaker registry (for tests)."""
    _breakers.clear()


class RateLimiter:
    """Synchronous token-bucket rate limiter."""

    def __init__(self, rate_per_second: float, burst: float | None = None) -> None:
        if rate_per_second <= 0:
            raise ValueError("rate_per_second must be positive")
        self._rate = rate_per_second
        self._capacity = burst if burst is not None else rate_per_second
        self._tokens = self._capacity
        self._updated_at = time.monotonic()
        self._lock = threading.Lock()

    def acquire(self) -> None:
        with self._lock:
            while True:
                now = time.monotonic()
                elapsed = now - self._updated_at
                self._updated_at = now
                self._tokens = min(self._capacity, self._tokens + elapsed * self._rate)

                if self._tokens >= 1:
                    self._tokens -= 1
                    return

                deficit = 1 - self._tokens
                wait_seconds = deficit / self._rate
                time.sleep(wait_seconds)


def request_with_retry(
    client: Any,
    method: str,
    url: str,
    *,
    retries: int,
    backoff_base: float,
    retry_statuses: Any = _DEFAULT_RETRY_STATUSES,
    **kwargs: Any,
) -> requests.Response:
    """Issue a request, retrying on named statuses and transport errors.

    Retries with exponential backoff (``backoff_base * 2**attempt``). When retries are exhausted,
    the last response is returned (not raised) if the failure was a retryable status; a transport
    error is re-raised. ``client`` is any object with a ``send(prepared_request)`` method (a
    ``requests.Session`` in production, a fake in tests); the request is prepared from
    ``method``/``url``/``kwargs`` via ``requests``.
    """
    prepared = requests.Request(method, url, **kwargs).prepare()
    response: requests.Response | None = None
    for attempt in range(retries + 1):
        try:
            response = client.send(prepared)
        except _TRANSPORT_ERRORS:
            if attempt >= retries:
                raise
            time.sleep(backoff_base * 2**attempt)
            continue

        if response.status_code not in retry_statuses:
            return response
        if attempt >= retries:
            return response
        time.sleep(backoff_base * 2**attempt)

    assert response is not None
    return response


_rate_limiters: dict = {}


def _get_rate_limiter(name: str, settings: Any) -> RateLimiter:
    """Return the process-global rate limiter for ``name``, creating it on first use."""
    if name not in _rate_limiters:
        _rate_limiters[name] = RateLimiter(settings.rate)
    return _rate_limiters[name]


def request_resilient(
    name: str,
    client: Any,
    method: str,
    url: str,
    *,
    settings: Any = None,
    retry_statuses: Any = _DEFAULT_RETRY_STATUSES,
    **kwargs: Any,
) -> requests.Response:
    """Rate-limited, circuit-broken, retrying request for a named dependency.

    Resolves ``settings`` (the parameter, or the P1 defaults), waits for the shared per-``name``
    rate limiter, then runs ``request_with_retry`` through the per-``name`` circuit breaker so a
    persistently failing dependency stops taking traffic (raising ``CircuitOpenError``) instead of
    retrying into it forever. Exhausted retryable statuses raise inside the breaker; other statuses
    remain available to provider-specific handling.
    """
    resolved = settings or _DefaultSettings()
    _get_rate_limiter(name, resolved).acquire()
    breaker = get_breaker(name, resolved)

    def _attempt() -> requests.Response:
        response = request_with_retry(
            client,
            method,
            url,
            retries=resolved.retries,
            backoff_base=resolved.backoff_base,
            retry_statuses=retry_statuses,
            **kwargs,
        )
        if response.status_code in retry_statuses:
            response.raise_for_status()
        return response

    return breaker.call(_attempt)
