import pytest
from bawan.platform.circuit_breaker import (
    CircuitBreaker, Failure, failure_of_response, is_timeout,
)
from bawan.platform.errors import UpstreamUnavailable


def test_429_classified_blocked():
    f = failure_of_response(429, b"", expect_json=False, headers={})
    assert f is not None and f.blocked


def test_5xx_is_failure():
    assert failure_of_response(503, b"", expect_json=False, headers={}) is not None


def test_plain_4xx_is_not_failure():
    assert failure_of_response(404, b"nope", expect_json=False, headers={}) is None


def test_html_instead_of_json_is_failure():
    assert failure_of_response(200, b"<html>", expect_json=True, headers={}) is not None


def test_breaker_opens_after_threshold_and_check_raises():
    clock = [0.0]
    cb = CircuitBreaker(threshold=2, cooldown=30, clock=lambda: clock[0])
    for _ in range(2):
        cb.failure("twse", Failure("boom", blocked=True))
    with pytest.raises(UpstreamUnavailable):
        cb.check("twse")


def test_success_resets_failure_count():
    cb = CircuitBreaker(threshold=3)
    cb.failure("x", Failure("e"))
    cb.success("x")  # resets; a later single failure must not open
    cb.failure("x", Failure("e"))
    cb.check("x")  # still closed → no raise