"""Live smoke test against real Yahoo quoteSummary — opt-in, not part of the default gate.

Run explicitly: ``pytest -m integration tests/analyst/test_live.py`` (network required).

Yahoo rate-limits this endpoint aggressively per IP (small bursts only — even the client's
0.5s-spaced sequence can trip a 429 after repeated runs). A 429 / open breaker is an
environmental condition, so the tests skip with a clear message instead of failing; the
fixture-driven unit tests in test_client.py are the real gate.
"""

import pytest
import requests

from bawan.platform.errors import UpstreamUnavailable
from bawan.sources.yahoo_analyst import YahooAnalystClient

pytestmark = pytest.mark.integration

RATE_LIMITED = (requests.HTTPError, UpstreamUnavailable)


@pytest.fixture(scope="module")
def client():
    """One client (one handshake) shared by both tests to keep the request count down."""
    return YahooAnalystClient()


def _call(client, symbol):
    try:
        return client.get_consensus(symbol)
    except RATE_LIMITED as e:
        pytest.skip(f"Yahoo 限流/斷路器開啟（{e}）——稍後再跑 live 測試")


def test_live_2330_consensus(client):
    result = _call(client, "2330")
    assert result is not None, "Yahoo 應有 2330（台積電）的法人共識資料"
    assert result.symbol == "2330.TW"
    assert isinstance(result.analyst_count, int) and result.analyst_count > 0
    assert result.target_mean is not None and result.target_mean > 0


def test_live_otc_fallback_3529(client):
    result = _call(client, "3529")
    assert result is not None, "Yahoo 應有 3529（上櫃）的法人共識資料"
    assert result.symbol.endswith(".TWO")  # .TW 404 → 上櫃 .TWO 接手
