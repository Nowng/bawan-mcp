"""Tests for `bawan.research.providers.finmind`. No network in the offline
suite: every request is answered by an `httpx.MockTransport` handed to the
provider (mirrors `test_searxng.py`). The single live test is env-gated on
`FINMIND_API_TOKEN` (contract §5.2) and collects+skips when absent -- CI
scrubs the variable via `tests/research/conftest.py`."""

from __future__ import annotations

import logging
import os
from datetime import date
from typing import Any

import httpx
import pytest

from bawan.platform import http_async
from bawan.platform.config import HttpSettings
from bawan.research.config import ResearchSettings
from bawan.research.providers.base import _MAX_NON_TIMEOUT_FAILURES, WebSearchError
from bawan.research.providers.finmind import (
    _CONTENT_CHARS,
    _DEFAULT_SCORE,
    _MAX_CODES_PER_SEARCH,
    FinMindProvider,
)

# No retries, no backoff sleeps, no rate limiting: these tests cover the
# provider's own behavior, not the platform resilience policy.
_FAST_HTTP = HttpSettings(
    retries=0, backoff_base_seconds=0.0, rate_limit_per_second=1000.0
)

# The shared 11-key provider shape (contract §0.5).
_SHARED_KEYS = {
    "url",
    "title",
    "content",
    "raw_content",
    "published_date",
    "score",
    "financial_relevance",
    "provider",
    "author",
    "domain",
    "is_authoritative",
}

# Captured at module import (before conftest's per-test env scrub) so a
# developer shell exporting a real token can run the live test; CI has no
# token, so it collects+skips (contract §5.2).
_TOKEN = os.getenv("FINMIND_API_TOKEN")


@pytest.fixture(autouse=True)
def _reset_async_breaker_registry():
    """Reset the `bawan.platform.http_async` breaker registry around each
    test. `tests/research/conftest.py` only resets the SYNC
    `bawan.platform.http` registry; the FinMind provider's `finmind_search`
    breaker lives in a separate process-global dict that would otherwise
    leak across tests (e.g. an opened circuit failing the next test)."""
    http_async.reset_breakers()
    yield
    http_async.reset_breakers()


def _provider(
    handler: Any, token: str = "test-token", **kwargs: Any
) -> FinMindProvider:
    kwargs.setdefault("settings", ResearchSettings())
    return FinMindProvider(
        token,
        http_settings=_FAST_HTTP,
        transport=httpx.MockTransport(handler),
        **kwargs,
    )


def _json(payload: Any, status: int = 200) -> httpx.Response:
    return httpx.Response(status, json=payload)


async def test_search_request_shape_and_result_normalization():
    captured: list[dict[str, Any]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(
            {
                "path": request.url.path,
                "params": dict(request.url.params),
                "auth": request.headers.get("Authorization"),
            }
        )
        return _json(
            {
                "status": 200,
                "msg": "success",
                "data": [
                    {
                        "date": "2026-12-15",
                        "stock_id": "2330",
                        "title": "Plain news",
                        "content": "some news text",
                        "link": "https://example.com/a",
                        "source": "Yahoo TW",
                    },
                    {
                        "date": "2026-12-15",
                        "stock_id": "2330",
                        "title": "Quarterly earnings report",
                        "content": "revenue and earnings guidance",
                        "link": "https://www.sec.gov/filing",
                        "source": "SEC",
                    },
                ],
            }
        )

    provider = _provider(handler)
    results = await provider.search("2330 earnings", num_results=10)

    assert captured == [
        {
            "path": "/api/v4/data",
            "params": {
                "dataset": "TaiwanStockNews",
                "data_id": "2330",
                "start_date": date.today().isoformat(),
            },
            "auth": "Bearer test-token",
        }
    ]
    # Sorted by financial relevance: the SEC filing (domain tier + keywords +
    # title term) outranks the plain result despite coming second.
    assert [r["url"] for r in results] == [
        "https://www.sec.gov/filing",
        "https://example.com/a",
    ]
    sec, plain = results
    assert set(sec) == _SHARED_KEYS
    assert sec["provider"] == "finmind"
    assert sec["author"] == "SEC"
    assert sec["published_date"] == "2026-12-15"
    assert sec["score"] == _DEFAULT_SCORE
    assert sec["domain"] == "sec.gov"
    assert sec["is_authoritative"] is True
    assert sec["content"] == sec["raw_content"] == "revenue and earnings guidance"
    assert plain["author"] == "Yahoo TW"
    assert provider.is_healthy() is True
    assert provider._failure_count == 0


async def test_result_defaults_truncation_and_num_results():
    def handler(request: httpx.Request) -> httpx.Response:
        return _json(
            {
                "status": 200,
                "data": [
                    {"link": f"https://example.com/{i}", "content": "x" * 3000}
                    for i in range(4)
                ],
            }
        )

    provider = _provider(handler)
    results = await provider.search("2330", num_results=2)

    assert len(results) == 2
    for item in results:
        assert set(item) == _SHARED_KEYS
        assert item["title"] == "No Title"
        assert len(item["content"]) == _CONTENT_CHARS
        assert item["raw_content"] == item["content"]
        assert item["score"] == _DEFAULT_SCORE
        assert item["published_date"] == ""
        assert item["author"] == ""
        assert item["domain"] == "example.com"
        assert item["is_authoritative"] is False
        assert item["financial_relevance"] == pytest.approx(0.0)


async def test_no_stock_codes_returns_empty_without_any_request():
    def handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("no request should be made without stock codes")

    results = await _provider(handler).search("earnings season outlook")

    assert results == []


async def test_stock_codes_deduped_and_capped():
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.params["data_id"])
        return _json({"status": 200, "data": []})

    codes = ["2330", "2317", "2303", "2412", "2881", "2882", "3008"]
    query = " ".join(codes + [codes[0], codes[1]])  # duplicates past the cap
    results = await _provider(handler).search(query, num_results=10)

    assert results == []
    # Unique codes in query order, capped at _MAX_CODES_PER_SEARCH (5).
    assert seen == codes[:_MAX_CODES_PER_SEARCH]

    seen.clear()
    await _provider(handler).search("2330 2330 2330", num_results=10)
    assert seen == ["2330"]


async def test_missing_token_disables_provider_without_requests():
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return _json({"status": 200, "data": []})

    provider = FinMindProvider(
        "",
        settings=ResearchSettings(),
        http_settings=_FAST_HTTP,
        transport=httpx.MockTransport(handler),
    )
    assert provider.is_healthy() is False

    with pytest.raises(WebSearchError) as excinfo:
        await provider.search("2330 earnings")
    assert "missing API token" in str(excinfo.value)
    assert "FINMIND_API_TOKEN" in str(excinfo.value)
    assert calls == 0

    # A whitespace-only token counts as missing too.
    whitespace = FinMindProvider("   ", settings=ResearchSettings())
    assert whitespace.is_healthy() is False


async def test_http_errors_wrap_and_disable_after_repeated_failures():
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(404, text="nope")

    provider = _provider(handler)

    for _ in range(_MAX_NON_TIMEOUT_FAILURES):
        with pytest.raises(WebSearchError, match="FinMind returned HTTP 404"):
            await provider.search("2330 earnings")
    assert provider.is_healthy() is False

    with pytest.raises(WebSearchError, match="disabled due to repeated failures"):
        await provider.search("2330 earnings")
    assert calls == _MAX_NON_TIMEOUT_FAILURES


async def test_open_circuit_breaker_short_circuits_and_records_error():
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        raise httpx.ConnectError("refused")

    settings = ResearchSettings(
        search_circuit_breaker_failure_threshold=1,
        search_circuit_breaker_recovery_seconds=9999.0,
    )
    provider = _provider(handler, settings=settings)

    # First search: transport error through the breaker -> opens it
    # (threshold 1); wrapped into WebSearchError by the search ladder.
    with pytest.raises(WebSearchError, match="FinMind search failed"):
        await provider.search("2330")
    # Second search: breaker already open -> CircuitOpenError path, still
    # wrapped; no new HTTP request goes out.
    with pytest.raises(WebSearchError, match="FinMind search failed"):
        await provider.search("2330")
    assert calls == 1
    assert provider._failure_count == 2
    assert provider.is_healthy() is True


async def test_timeout_records_timeout_failure_type(monkeypatch, caplog):
    async def _always_timeout(stock_id: str, http_settings: Any, timeout: float) -> Any:
        raise TimeoutError

    provider = _provider(lambda request: _json({"status": 200, "data": []}))
    monkeypatch.setattr(provider, "_fetch_news", _always_timeout)

    with (
        caplog.at_level(logging.DEBUG),
        pytest.raises(WebSearchError, match="FinMind search timed out") as excinfo,
    ):
        await provider.search("2330 earnings")

    assert isinstance(excinfo.value.__cause__, TimeoutError)
    assert provider._failure_count == 1
    assert any("type=timeout" in rec.getMessage() for rec in caplog.records)


async def test_partial_code_failure_returns_partial_results_with_warning(caplog):
    def handler(request: httpx.Request) -> httpx.Response:
        data_id = request.url.params["data_id"]
        if data_id == "2330":
            return httpx.Response(500, text="boom")
        return _json(
            {
                "status": 200,
                "data": [
                    {
                        "date": "2026-12-15",
                        "stock_id": data_id,
                        "title": "2317 news",
                        "content": "content",
                        "link": "https://example.com/b",
                        "source": "Yahoo TW",
                    }
                ],
            }
        )

    provider = _provider(handler)

    with caplog.at_level(logging.WARNING):
        results = await provider.search("2330 2317", num_results=10)

    # The failing code is skipped with a warning; the healthy code's result
    # survives; no raise; the success resets the failure count.
    assert [r["url"] for r in results] == ["https://example.com/b"]
    assert any("2330" in rec.getMessage() for rec in caplog.records)
    assert provider.is_healthy() is True
    assert provider._failure_count == 0


async def test_api_error_status_raises_with_api_msg():
    def handler(request: httpx.Request) -> httpx.Response:
        return _json({"status": 400, "msg": "invalid request", "data": []})

    with pytest.raises(WebSearchError, match="FinMind API error: invalid request"):
        await _provider(handler).search("2330")


async def test_payload_edge_cases():
    def non_object(request: httpx.Request) -> httpx.Response:
        return _json([1, 2, 3])

    with pytest.raises(WebSearchError, match="non-object payload"):
        await _provider(non_object).search("2330")

    def bad_data(request: httpx.Request) -> httpx.Response:
        return _json({"status": 200, "data": "oops"})

    assert await _provider(bad_data).search("2330") == []

    def missing_data(request: httpx.Request) -> httpx.Response:
        return _json({"status": 200})

    assert await _provider(missing_data).search("2330") == []

    def non_json(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="<html>nope</html>")

    with pytest.raises(WebSearchError, match="non-JSON"):
        await _provider(non_json).search("2330")


async def test_token_never_appears_in_logs_or_errors(caplog):
    token = "unit-test-fake-token"

    def failing(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, text="unauthorized")

    def succeeding(request: httpx.Request) -> httpx.Response:
        return _json({"status": 200, "data": [{"link": "https://example.com/a"}]})

    with caplog.at_level(logging.DEBUG):
        with pytest.raises(WebSearchError) as excinfo:
            await _provider(failing, token=token).search("2330 earnings")
        results = await _provider(succeeding, token=token).search("2330")

    assert len(results) == 1  # sanity: the success path ran
    assert token not in caplog.text
    assert token not in str(excinfo.value)


async def test_fetch_news_accessor_single_code_today():
    captured: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["params"] = dict(request.url.params)
        captured["auth"] = request.headers.get("Authorization")
        return _json(
            {
                "status": 200,
                "data": [
                    {
                        "date": "2026-12-15",
                        "stock_id": "2330",
                        "title": "TSMC news",
                        "content": "earnings",
                        "link": "https://example.com/c",
                        "source": "Yahoo TW",
                    }
                ],
            }
        )

    provider = _provider(handler)
    results = await provider.fetch_news("2330")

    assert captured["params"] == {
        "dataset": "TaiwanStockNews",
        "data_id": "2330",
        "start_date": date.today().isoformat(),
    }
    assert captured["auth"] == "Bearer test-token"
    assert len(results) == 1
    assert set(results[0]) == _SHARED_KEYS
    assert results[0]["provider"] == "finmind"


@pytest.mark.skipif(not _TOKEN, reason="live FinMind test")
@pytest.mark.timeout(60)
async def test_live_finmind_news_search(monkeypatch):
    """Live smoke test against the real FinMind API (contract §5.2).

    conftest scrubs `FINMIND_API_TOKEN` per test, so the body re-sets it
    from the module-import capture before constructing the provider through
    `ResearchSettings` (which exercises the R6 config wiring). Never runs
    in CI/offline: with no token it collects+skips.
    """
    monkeypatch.setenv("FINMIND_API_TOKEN", _TOKEN)
    settings = ResearchSettings()
    token = settings.finmind_api_token
    assert token is not None
    provider = FinMindProvider(token.get_secret_value(), settings=settings)

    try:
        results = await provider.search("2330 TSMC", num_results=5)
    except (WebSearchError, httpx.HTTPError) as exc:
        # Transient upstream failures (HTTP 429/5xx, timeouts, circuit-breaker
        # open) must not fail the suite. The contract check below still fails on
        # a real regression -- only the upstream call itself is forgiven.
        pytest.skip(f"FinMind upstream transient failure: {exc}")

    assert isinstance(results, list)
    for item in results:
        assert set(item) == _SHARED_KEYS
