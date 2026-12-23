"""Tests for `bawan.research.providers.anue`. Offline-only suite (contract
§7.2 / impl-map Task D): every request is answered by an
`httpx.MockTransport` handed to the provider -- no network, no env-gated
live test for this task. Mirrors `test_finmind.py`'s patterns, including
the autouse `http_async` breaker-registry reset (the conftest only resets
the SYNC registry)."""

from __future__ import annotations

import logging
from typing import Any

import httpx
import pytest

from bawan.platform import http_async
from bawan.platform.config import HttpSettings
from bawan.platform.http_async import CircuitOpenError
from bawan.research.config import ResearchSettings
from bawan.research.providers import anue as anue_module
from bawan.research.providers.anue import (
    _CONTENT_CHARS,
    _DEFAULT_SCORE,
    _MAX_PAGES,
    _PAGE_SIZE,
    AnueProvider,
)
from bawan.research.providers.base import _MAX_NON_TIMEOUT_FAILURES, WebSearchError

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


@pytest.fixture(autouse=True)
def _reset_async_breaker_registry():
    """Reset the `bawan.platform.http_async` breaker registry around each
    test. `tests/research/conftest.py` only resets the SYNC
    `bawan.platform.http` registry; the Anue provider's `anue_search`
    breaker lives in a separate process-global dict that would otherwise
    leak across tests (e.g. an opened circuit failing the next test)."""
    http_async.reset_breakers()
    yield
    http_async.reset_breakers()


@pytest.fixture(autouse=True)
def _zero_page_delay(monkeypatch):
    """Neutralize the 500 ms inter-page delay (contract §7.2: tests
    monkeypatch `_PAGE_DELAY_SECONDS` to 0) so multi-page tests stay fast;
    the delay test re-raises it explicitly."""
    monkeypatch.setattr(anue_module, "_PAGE_DELAY_SECONDS", 0.0)


def _provider(handler: Any, **kwargs: Any) -> AnueProvider:
    kwargs.setdefault("settings", ResearchSettings())
    return AnueProvider(
        http_settings=_FAST_HTTP,
        transport=httpx.MockTransport(handler),
        **kwargs,
    )


def _json(payload: Any, status: int = 200) -> httpx.Response:
    return httpx.Response(status, json=payload)


def _page_items(start: int, count: int) -> list[dict[str, Any]]:
    """Build `count` well-formed raw cnyes items with sequential newsIds."""
    return [
        {
            "newsId": start + i,
            "title": f"News {start + i}",
            "signature": "中央社記者",
            "content": f"content {start + i}",
            "publishAt": 1765756800,
            "category": ["tif"],
            "keyword": ["test"],
        }
        for i in range(count)
    ]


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
                "items": {
                    "data": [
                        {
                            "newsId": 12345,
                            "title": "<mark>台積電</mark> 法說會",
                            "signature": " 中央社記者 ",
                            "content": "營收 &amp; 獲利 &lt;b&gt;成長&lt;/b&gt;",
                            "publishAt": 1765756800,
                            "category": ["科技"],
                            "keyword": ["台積電"],
                        },
                        "not-a-dict",
                        {"title": "no newsId"},
                    ]
                }
            }
        )

    provider = _provider(handler)
    results = await provider.search("台積電 法說會", num_results=10)

    assert captured == [
        {
            "path": "/media/api/v1/search/news",
            "params": {"q": "台積電 法說會", "page": "1"},
            "auth": None,
        }
    ]
    # Non-dict item and item without newsId are skipped.
    assert len(results) == 1
    result = results[0]
    assert set(result.keys()) == _SHARED_KEYS
    assert result["url"] == "https://news.cnyes.com/news/id/12345"
    assert result["title"] == "台積電 法說會"
    assert result["content"] == "營收 & 獲利 <b>成長</b>"
    assert result["raw_content"] == result["content"]
    assert result["published_date"] == "2025-12-15T08:00:00+08:00"
    assert result["score"] == _DEFAULT_SCORE
    assert result["provider"] == "anue"
    assert result["author"] == "中央社記者"
    assert result["domain"] == "news.cnyes.com"
    assert result["is_authoritative"] is False
    assert 0.0 <= result["financial_relevance"] <= 1.0


async def test_title_mark_stripping_content_unescape_and_defaults():
    def handler(request: httpx.Request) -> httpx.Response:
        return _json(
            {
                "items": {
                    "data": [
                        {
                            "newsId": 1,
                            "title": "<mark>A</mark> B <mark>C</mark>",
                            "content": "x &amp; y",
                            "publishAt": 1765756800,
                        },
                        {
                            "newsId": 2,
                            "title": "",
                            "content": "",
                            "publishAt": "not-a-number",
                        },
                        {"newsId": 3},
                        {"newsId": 4, "title": None, "content": None, "publishAt": None},
                        {"newsId": 5, "publishAt": "1735689600"},
                    ]
                }
            }
        )

    provider = _provider(handler)
    results = await provider.search("earnings", num_results=10)

    assert [r["title"] for r in results] == [
        "A B C",
        "No Title",
        "No Title",
        "No Title",
        "No Title",
    ]
    assert [r["content"] for r in results] == ["x & y", "", "", "", ""]
    assert [r["published_date"] for r in results] == [
        "2025-12-15T08:00:00+08:00",  # exact epoch -> +08:00 string
        "",  # invalid publishAt
        "",  # missing publishAt
        "",  # None publishAt
        "2025-01-01T08:00:00+08:00",  # numeric-string epoch accepted
    ]
    assert all(r["author"] == "" for r in results)


async def test_content_truncated_to_content_chars():
    long_text = "x" * (_CONTENT_CHARS + 500)

    def handler(request: httpx.Request) -> httpx.Response:
        return _json({"items": {"data": [{"newsId": 9, "content": long_text}]}})

    provider = _provider(handler)
    results = await provider.search("earnings", num_results=10)

    assert len(results) == 1
    assert len(results[0]["content"]) == _CONTENT_CHARS
    assert results[0]["raw_content"] == results[0]["content"]


async def test_order_preserved_no_resort():
    # Raw order puts the LESS financially relevant item first; a
    # financial_relevance re-sort (like searxng/finmind) would flip it.
    def handler(request: httpx.Request) -> httpx.Response:
        return _json(
            {
                "items": {
                    "data": [
                        {
                            "newsId": 1,
                            "title": "lunch menu",
                            "content": "today's lunch menu at the cafe",
                            "publishAt": 1765756800,
                        },
                        {
                            "newsId": 2,
                            "title": "Quarterly earnings beat",
                            "content": "revenue and earnings guidance growth",
                            "publishAt": 1765756800,
                        },
                    ]
                }
            }
        )

    provider = _provider(handler)
    results = await provider.search("earnings", num_results=10)

    assert [r["url"] for r in results] == [
        "https://news.cnyes.com/news/id/1",
        "https://news.cnyes.com/news/id/2",
    ]
    assert results[1]["financial_relevance"] > results[0]["financial_relevance"]


async def test_pagination_stops_at_max_pages_when_unmet():
    captured_pages: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        page = int(request.url.params["page"])
        captured_pages.append(request.url.params["page"])
        return _json({"items": {"data": _page_items(start=page * 100, count=_PAGE_SIZE)}})

    provider = _provider(handler)
    results = await provider.search("earnings", num_results=100)

    assert captured_pages == ["1", "2", "3"]
    assert len(captured_pages) == _MAX_PAGES
    assert len(results) == _MAX_PAGES * _PAGE_SIZE
    # Order preserved across pages: page 1 ids first, then page 2, etc.
    assert [r["url"].rsplit("/", 1)[-1] for r in results] == [
        str(n) for n in list(range(100, 120)) + list(range(200, 220)) + list(range(300, 320))
    ]


async def test_short_page_stops_after_one_request():
    captured_pages: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured_pages.append(request.url.params["page"])
        return _json({"items": {"data": _page_items(start=1, count=5)}})

    provider = _provider(handler)
    results = await provider.search("earnings", num_results=100)

    assert captured_pages == ["1"]
    assert len(results) == 5


async def test_enough_results_stops_and_truncates():
    captured_pages: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured_pages.append(request.url.params["page"])
        return _json({"items": {"data": _page_items(start=1, count=_PAGE_SIZE)}})

    provider = _provider(handler)
    results = await provider.search("earnings", num_results=5)

    assert captured_pages == ["1"]
    assert len(results) == 5
    assert [r["url"].rsplit("/", 1)[-1] for r in results] == ["1", "2", "3", "4", "5"]


async def test_inter_page_delay_uses_module_constant(monkeypatch):
    delays: list[float] = []

    async def fake_sleep(delay: float) -> None:
        delays.append(delay)

    monkeypatch.setattr(anue_module.asyncio, "sleep", fake_sleep)
    monkeypatch.setattr(anue_module, "_PAGE_DELAY_SECONDS", 0.5)

    def handler(request: httpx.Request) -> httpx.Response:
        page = int(request.url.params["page"])
        return _json({"items": {"data": _page_items(start=page * 100, count=_PAGE_SIZE)}})

    provider = _provider(handler)
    await provider.search("earnings", num_results=100)

    # Three pages -> two inter-page sleeps, each the module constant.
    assert delays == [0.5, 0.5]


async def test_missing_items_key_returns_empty():
    requests_seen = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal requests_seen
        requests_seen += 1
        return _json({})

    provider = _provider(handler)
    results = await provider.search("earnings", num_results=10)

    assert requests_seen == 1
    assert results == []
    assert provider.is_healthy() is True
    assert provider._failure_count == 0


async def test_non_dict_payload_returns_empty():
    def handler(request: httpx.Request) -> httpx.Response:
        return _json(["not", "a", "dict"])

    provider = _provider(handler)
    results = await provider.search("earnings", num_results=10)

    assert results == []
    assert provider.is_healthy() is True


async def test_http_404_wrapped_and_disables_after_repeated_failures():
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(404, text="nope")

    provider = _provider(handler)

    for _ in range(_MAX_NON_TIMEOUT_FAILURES):
        with pytest.raises(WebSearchError, match="Anue returned HTTP 404"):
            await provider.search("earnings")
    assert provider.is_healthy() is False

    with pytest.raises(WebSearchError, match="disabled due to repeated failures"):
        await provider.search("earnings")
    assert calls == _MAX_NON_TIMEOUT_FAILURES


async def test_unexpected_first_page_error_wrapped(monkeypatch):
    async def _boom(url: str, params: Any, http_settings: Any, timeout: float) -> Any:
        raise RuntimeError("boom")

    provider = _provider(lambda request: _json({"items": {"data": []}}))
    monkeypatch.setattr(provider, "_fetch", _boom)

    with pytest.raises(WebSearchError, match="Anue search failed: boom") as excinfo:
        await provider.search("earnings")
    assert isinstance(excinfo.value.__cause__, RuntimeError)
    assert provider._failure_count == 1


async def test_non_json_response_wrapped():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="<html>not json</html>")

    provider = _provider(handler)
    with pytest.raises(WebSearchError, match="non-JSON"):
        await provider.search("earnings")
    assert provider._failure_count == 1


async def test_timeout_first_page_wrapped_and_recorded(monkeypatch, caplog):
    async def _always_timeout(url: str, params: Any, http_settings: Any, timeout: float) -> Any:
        raise TimeoutError

    provider = _provider(lambda request: _json({"items": {"data": []}}))
    monkeypatch.setattr(provider, "_fetch", _always_timeout)

    with (
        caplog.at_level(logging.DEBUG),
        pytest.raises(
            WebSearchError, match="Anue search timed out after 30.0 seconds"
        ) as excinfo,
    ):
        await provider.search("earnings")

    assert isinstance(excinfo.value.__cause__, TimeoutError)
    assert provider._failure_count == 1
    assert any("type=timeout" in rec.getMessage() for rec in caplog.records)


async def test_open_circuit_breaker_short_circuits_and_records_error(monkeypatch):
    async def _circuit_open(url: str, params: Any, http_settings: Any, timeout: float) -> Any:
        raise CircuitOpenError("anue_search", 5.0)

    provider = _provider(lambda request: _json({"items": {"data": []}}))
    monkeypatch.setattr(provider, "_fetch", _circuit_open)

    with pytest.raises(WebSearchError, match="Anue search failed") as excinfo:
        await provider.search("earnings")
    assert isinstance(excinfo.value.__cause__, CircuitOpenError)
    assert provider._failure_count == 1


async def test_page_two_failure_keeps_partial_results(caplog):
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        page = int(request.url.params["page"])
        if page == 1:
            return _json({"items": {"data": _page_items(start=1, count=_PAGE_SIZE)}})
        return httpx.Response(404, text="nope")

    provider = _provider(handler)
    with caplog.at_level(logging.WARNING):
        results = await provider.search("earnings", num_results=30)

    assert calls == 2
    assert len(results) == _PAGE_SIZE  # partial results from page 1
    assert provider.is_healthy() is True
    # Later-page failures do not record provider health; the search still
    # records success for the partial results it returns.
    assert provider._failure_count == 0
    assert any("keeping partial results" in rec.getMessage() for rec in caplog.records)


async def test_zero_results_with_later_page_error_raises():
    def handler(request: httpx.Request) -> httpx.Response:
        page = int(request.url.params["page"])
        if page == 1:
            # 20 raw items that all map away (no newsId) -> zero results,
            # so the loop continues to page 2.
            return _json({"items": {"data": [{"title": "no newsId"}] * _PAGE_SIZE}})
        return httpx.Response(404, text="nope")

    provider = _provider(handler)
    with pytest.raises(WebSearchError, match="Anue returned HTTP 404"):
        await provider.search("earnings", num_results=10)


async def test_get_category_news_request_shape_and_mapping():
    captured: list[dict[str, Any]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(
            {
                "path": request.url.path,
                "params": dict(request.url.params),
                "auth": request.headers.get("Authorization"),
            }
        )
        return _json({"items": {"data": [{"newsId": 77, "title": "Fund news"}]}})

    provider = _provider(handler)
    results = await provider.get_category_news()

    assert captured == [
        {
            "path": "/media/api/v1/newslist/category/twstock",
            "params": {"page": "1", "limit": "20"},
            "auth": None,
        }
    ]
    assert len(results) == 1
    assert set(results[0].keys()) == _SHARED_KEYS
    assert results[0]["url"] == "https://news.cnyes.com/news/id/77"
    assert results[0]["provider"] == "anue"


async def test_get_category_news_limit_capped_and_custom_slug():
    captured: list[dict[str, Any]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(dict(request.url.params))
        return _json({"items": {"data": []}})

    provider = _provider(handler)
    await provider.get_category_news(category_slug="fund", limit=50)
    await provider.get_category_news(category_slug="fund", limit=5)

    assert captured == [
        {"page": "1", "limit": "20"},  # limit capped at the page size
        {"page": "1", "limit": "5"},  # smaller limits honored
    ]


async def test_get_category_news_http_error_wrapped_without_health_recording():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, text="nope")

    provider = _provider(handler)
    with pytest.raises(WebSearchError, match="Anue returned HTTP 404"):
        await provider.get_category_news()

    # Direct utility accessor: no provider-health recording on failure.
    assert provider._failure_count == 0
    assert provider.is_healthy() is True


def test_provider_is_healthy_without_api_key():
    provider = AnueProvider()
    assert provider.api_key == ""
    assert provider.is_healthy() is True
