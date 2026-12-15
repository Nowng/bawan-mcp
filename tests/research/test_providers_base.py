"""Tests for `bawan.research.providers.base` — the `WebSearchProvider` base
class: adaptive timeout tiering and provider health/failure tracking.

P4e port (adapted): from maverick-mcp/tests/research/test_providers.py (411L;
spec node bawan.research.providers-base). Only base-class behavior tests were
kept, adapted to the `_StubProvider` pattern (ref :378); the reference file's
exa-specific tests (FakeAsyncExa fixtures, result normalization/content
options, truncation/sorting, `ExaSearchProvider` error/timeout wrapping,
circuit-breaker behavior, exa_py import guards) were dropped wholesale —
Exa stays cancelled (impl-map R7/R8) and `ExaSearchProvider` has no bawan
landing. The dropped-test list is recorded in `bawan/p4e-report-A.md`.
Fully offline: no network access, no real API keys.
"""

from __future__ import annotations

import pytest

from bawan.research.config import ResearchSettings
from bawan.research.providers.base import WebSearchProvider


class _StubProvider(WebSearchProvider):
    async def search(self, query, num_results=10, timeout_budget=None):
        raise NotImplementedError


# ---------------------------------------------------------------------------
# WebSearchProvider base: timeout formula
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("AAPL", 30.0),  # <= 3 words
        ("AAPL quarterly earnings report", 45.0),  # <= 8 words
        ("a b c d e f g h i", 60.0),  # > 8 words
    ],
)
def test_calculate_timeout_tiers_by_query_length(query: str, expected: float):
    provider = _StubProvider("key")
    assert provider._calculate_timeout(query) == expected


def test_calculate_timeout_respects_budget_floor():
    provider = _StubProvider("key")
    # 60s budget * 0.6 = 36s, below the 60s long-query base -> capped at 36s.
    assert provider._calculate_timeout("a b c d e f g h i", timeout_budget=60.0) == 36.0
    # Tiny budget still floors at the 30s minimum.
    assert provider._calculate_timeout("a b c d e f g h i", timeout_budget=1.0) == 30.0


# ---------------------------------------------------------------------------
# Failure / health-gate behavior (WebSearchProvider base)
#
# Adapted from the reference file's exa-driven variants (ref :269, :294):
# there, `ExaSearchProvider.search()` recorded failures internally and
# rejected further calls once disabled. The base class exposes the same
# machinery through `_record_failure`/`_record_success`/`is_healthy`
# directly, so the stub drives it there; the subclass-level "rejected before
# touching the client" assertions are exa-specific and were dropped with
# them.
# ---------------------------------------------------------------------------


def test_provider_disables_itself_after_repeated_non_timeout_failures():
    provider = _StubProvider("key")

    # Five failures stay healthy; the sixth reaches _MAX_NON_TIMEOUT_FAILURES.
    for _ in range(5):
        provider._record_failure("error")
        assert provider.is_healthy() is True

    provider._record_failure("error")
    assert provider._failure_count == 6
    assert provider.is_healthy() is False


def test_record_failure_uses_configured_timeout_threshold():
    settings = ResearchSettings(search_timeout_failure_threshold=2)
    provider = _StubProvider("key", settings=settings)

    provider._record_failure("timeout")
    assert provider.is_healthy() is True
    provider._record_failure("timeout")
    assert provider.is_healthy() is False


def test_successful_search_resets_failure_count():
    provider = _StubProvider("key")

    provider._record_failure("error")
    assert provider._failure_count == 1
    assert provider.is_healthy() is True

    provider._record_success()
    assert provider._failure_count == 0
    assert provider.is_healthy() is True
