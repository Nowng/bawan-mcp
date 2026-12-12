import time
import pytest
import requests
from bawan.platform.http import (
    CircuitBreaker, CircuitOpenError, RateLimiter, reset_breakers,
    request_with_retry,
)


# --- test helpers (provided per the plan: drive the SYNC port without a live socket) ---

class _Settings:
    """Minimal settings stub: the SYNC CircuitBreaker reads .threshold and .recovery."""

    def __init__(self, threshold=5, recovery=60, retries=3, backoff_base=0.3, rate=5.0, timeout=20):
        self.threshold = threshold
        self.recovery = recovery
        self.retries = retries
        self.backoff_base = backoff_base
        self.rate = rate
        self.timeout = timeout


def _always_fails():
    raise RuntimeError("boom")


class _Resp:
    """Minimal fake response: request_with_retry reads only .status_code."""

    def __init__(self, status):
        self.status_code = status


class _Client:
    """Wraps a send-style callable so request_with_retry can be driven without a socket."""

    def __init__(self, send_fn):
        self._fn = send_fn

    def send(self, request, **kwargs):
        return self._fn(request, **kwargs)


# --- tests ---

def test_rate_limiter_acquire_blocks_on_deficit():
    rl = RateLimiter(rate_per_second=10, burst=1)
    rl.acquire()  # first is free
    start = time.monotonic()
    rl.acquire()  # must wait ~0.1s for a token
    assert time.monotonic() - start >= 0.05


def test_breaker_opens_then_raises_circuit_open():
    reset_breakers()
    # settings stub with breaker_threshold / recovery
    cb = CircuitBreaker("x", _Settings(threshold=1, recovery=60))
    # First failure: the breaker records it (threshold=1 -> opens) and propagates the
    # underlying error, exactly as the maverick reference does (request_resilient relies on
    # this to surface retry-exhaustion). The brief's literal `pytest.raises(CircuitOpenError)`
    # around both calls is incompatible with that re-raise, so the intent is verified in two
    # steps: the failing call propagates, then the open breaker fails fast.
    with pytest.raises(RuntimeError):
        cb.call(_always_fails)
    with pytest.raises(CircuitOpenError):
        cb.call(_always_fails)


def test_request_with_retry_retries_on_503():
    calls = {"n": 0}
    def fake_send(request, **kwargs):
        calls["n"] += 1
        return _Resp(status=503 if calls["n"] < 3 else 200)
    resp = request_with_retry(_Client(fake_send), "GET", "https://x/",
                              retries=3, backoff_base=0.0, retry_statuses=(503,))
    assert resp.status_code == 200
    assert calls["n"] == 3