"""Fixture-driven unit tests for bawan.sources.yahoo_analyst.client.

Fixtures are sanitized real quoteSummary v10 payloads captured 2026-12-24
(see docs/superpowers/specs/2026-12-24-analyst-consensus-design.md D2).
The stub client records fetch_bytes calls; no HTTP in unit tests.
"""

import json
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.yahoo_analyst import (
    AnalystConsensus,
    RatingDistribution,
    YahooAnalystClient,
)
from bawan.sources.yahoo_analyst.client import parse_consensus, resolve_symbol

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "yahoo_analyst"

CRUMB = "TESTCRUMB"
NOT_FOUND_JSON = json.dumps(
    {"quoteSummary": {"error": {"code": "Not Found", "description": "client error"}}}
).encode()


def _load(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


class _StubAPI:
    """Records fetch_bytes calls; canned responses keyed by URL substring.

    ``responses`` is a list of ``(substr, body)`` pairs tried in order; ``body``
    may be bytes or a callable ``(url, kwargs) -> bytes`` (first match wins).
    """

    def __init__(self, responses):
        self.responses = responses
        self.calls = []

    def fetch_bytes(self, url, **kwargs):
        self.calls.append({"url": url, **kwargs})
        for substr, body in self.responses:
            if substr in url:
                return body(url, kwargs) if callable(body) else body
        raise AssertionError(f"unexpected URL: {url}")

    def count(self, substr):
        return sum(1 for c in self.calls if substr in c["url"])


# ---------------------------------------------------------------- resolve_symbol


def test_resolve_symbol():
    assert resolve_symbol("2330") == ("2330.TW", "2330.TWO")
    assert resolve_symbol(" 3529 ") == ("3529.TW", "3529.TWO")
    assert resolve_symbol("2330.tw") == ("2330.TW",)  # already suffixed: echo
    assert resolve_symbol("3529.TWO") == ("3529.TWO",)
    # Letters are part of the symbol — NEVER strip them (00713B ≠ 00713):
    assert resolve_symbol("00713B") == ("00713B.TW", "00713B.TWO")
    assert "00713.TW" not in resolve_symbol("00713B")


# ---------------------------------------------------------------- parse_consensus


def test_parse_2330():
    payload = json.loads(_load("quoteSummary_2330_tw.json"))
    c = parse_consensus(payload, "2330.TW")
    assert isinstance(c, AnalystConsensus)
    assert c.symbol == "2330.TW"
    assert c.currency == "TWD"
    assert c.analyst_count == 35
    assert c.recommendation_key == "strong_buy"
    assert c.recommendation_mean == Decimal("1.30556")
    assert c.target_mean == Decimal("3422.7144")
    assert c.target_median == Decimal("3358.0")
    assert c.target_high == Decimal("5000.0")
    assert c.target_low == Decimal("2700.0")
    assert c.current_price == Decimal("2120.0")
    assert c.distribution == RatingDistribution(9, 26, 1, 0, 0)
    assert c.eps_estimates[0].period == "0q"
    assert c.eps_estimates[0].avg == Decimal("33.14312")
    assert c.eps_estimates[0].number_of_analysts == 21
    assert [e.period for e in c.eps_estimates] == ["0q", "+1q", "0y", "+1y"]


def test_parse_3529_two():
    payload = json.loads(_load("quoteSummary_3529_two.json"))
    c = parse_consensus(payload, "3529.TWO")
    assert c.symbol == "3529.TWO"
    assert c.analyst_count == 7
    assert c.target_mean == Decimal("3792.8572")
    assert c.distribution == RatingDistribution(2, 5, 0, 0, 0)
    assert [e.avg for e in c.eps_estimates] == [
        Decimal("9.56684"),
        Decimal("10.74823"),
        Decimal("33.67637"),
        Decimal("45.41534"),
    ]


# ---------------------------------------------------------------- YahooAnalystClient


def _consensus_router():
    """quoteSummary stub: 2330 → TW fixture, 3529.TW → 404, 3529.TWO → TWO fixture."""

    def route(url, _kwargs):
        # ".TWO" must be checked first: "3529.TW" is a substring of "3529.TWO".
        if "3529.TWO" in url:
            return _load("quoteSummary_3529_two.json")
        if "3529.TW" in url:
            return NOT_FOUND_JSON
        return _load("quoteSummary_2330_tw.json")

    return route


def test_get_consensus_success():
    api = _StubAPI(
        [
            ("fc.yahoo.com", b""),
            ("getcrumb", CRUMB.encode()),
            ("quoteSummary", _consensus_router()),
        ]
    )
    client = YahooAnalystClient(api_client=api)
    result = client.get_consensus("2330")
    assert result is not None
    assert result.symbol == "2330.TW"
    assert result.target_mean == Decimal("3422.7144")
    # quoteSummary call carries modules + crumb
    qs_calls = [c for c in api.calls if "quoteSummary" in c["url"]]
    assert qs_calls, "quoteSummary was never called"
    qs_url = qs_calls[0]["url"]
    assert "modules=financialData,earningsTrend,recommendationTrend" in qs_url
    assert f"crumb={CRUMB}" in qs_url


def test_fallback_to_tpex():
    api = _StubAPI(
        [
            ("fc.yahoo.com", b""),
            ("getcrumb", CRUMB.encode()),
            ("quoteSummary", _consensus_router()),
        ]
    )
    client = YahooAnalystClient(api_client=api)
    result = client.get_consensus("3529")
    assert result is not None
    assert result.symbol == "3529.TWO"  # .TW 404 → fell back to .TWO
    assert result.target_mean == Decimal("3792.8572")


def test_all_404_returns_none():
    api = _StubAPI(
        [
            ("fc.yahoo.com", b""),
            ("getcrumb", CRUMB.encode()),
            ("quoteSummary", lambda url, _kw: NOT_FOUND_JSON),
        ]
    )
    client = YahooAnalystClient(api_client=api)
    assert client.get_consensus("9999") is None


def test_non_json_body_raises():
    api = _StubAPI(
        [
            ("fc.yahoo.com", b""),
            ("getcrumb", CRUMB.encode()),
            ("quoteSummary", lambda url, _kw: b"<html>blocked</html>"),
        ]
    )
    client = YahooAnalystClient(api_client=api)
    with pytest.raises(UpstreamFormatError):
        client.get_consensus("2330")
    # one re-handshake happened before giving up
    assert api.count("getcrumb") == 2


def test_handshake_cached_across_calls():
    api = _StubAPI(
        [
            ("fc.yahoo.com", b""),
            ("getcrumb", CRUMB.encode()),
            ("quoteSummary", _consensus_router()),
        ]
    )
    client = YahooAnalystClient(api_client=api)
    assert client.get_consensus("2330") is not None
    assert client.get_consensus("3529") is not None
    assert api.count("fc.yahoo.com") == 1
    assert api.count("getcrumb") == 1
