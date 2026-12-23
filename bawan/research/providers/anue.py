"""Anue/cnyes TW-news search provider: public JSON news search, no API key.

cnyes (https://www.cnyes.com, Anue) exposes public JSON endpoints used here:

- Search: `GET https://api.cnyes.com/media/api/v1/search/news?q=&page=`.
  The `limit` parameter is IGNORED by the API -- it always returns 20 items
  per page. Items live under `payload["items"]["data"]` with fields
  `newsId`, `title` (contains `<mark>` tags around matched terms),
  `signature` (author), `content` (HTML-escaped), `publishAt` (epoch
  seconds, UTC), plus `category` and `keyword` lists. Article URLs are
  constructed as `https://news.cnyes.com/news/id/{newsId}`; there is no
  public detail API.
- Category feed: `GET /media/api/v1/newslist/category/{slug}?page=&limit=`
  -- this endpoint DOES honor `limit` (capped at the page size of 20).

No auth header is sent. Pagination follows the w-dwdata-hub `fetchCnyes`
precedent (500 ms inter-page delay, at most 3 pages); cnyes ranks results
by relevance, so result ORDER IS PRESERVED -- no re-sort like
searxng/finmind. Requests go through
`bawan.platform.http_async.request_resilient` (breaker name `anue_search`)
with the breaker thresholds taken from `ResearchSettings`, exactly as
`searxng.py`/`finmind.py` do. Results normalize to the shared 11-key
provider shape; `raw_content` equals the unescaped truncated `content`
(cnyes returns no raw HTML). This is an additive source: repeated failures
disable only this provider, never the others.
"""
# P4e build: authored against bawan/p4e-porting-contract.md §7.2
# (spec node bawan.research.provider-anue).

from __future__ import annotations

import asyncio
import html
import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Any

import httpx

from bawan.platform.config import HttpSettings, get_platform_settings
from bawan.platform.http_async import CircuitOpenError, create_client, request_resilient
from bawan.research.config import ResearchSettings
from bawan.research.providers.base import WebSearchError, WebSearchProvider
from bawan.research.providers.scoring import (
    extract_domain,
    financial_relevance,
    is_authoritative_source,
)

logger = logging.getLogger(__name__)

_BREAKER_NAME = "anue_search"
_CONTENT_CHARS = 2000
_DEFAULT_SCORE = 0.7
_PAGE_SIZE = 20
_MAX_PAGES = 3
# Module constant so tests can monkeypatch the inter-page delay to 0 (§7.2).
_PAGE_DELAY_SECONDS = 0.5
_BASE_URL = "https://api.cnyes.com"
_TAIPEI_TZ = timezone(timedelta(hours=8))


def _parse_items(payload: Any) -> list[Any]:
    """Defensively extract the raw item list from a cnyes JSON payload (§7.2).

    A non-dict payload yields ``[]``; a non-list `data` field also yields
    ``[]`` rather than raising.
    """
    if not isinstance(payload, dict):
        return []
    items = payload.get("items", {}).get("data", [])
    if not isinstance(items, list):
        return []
    return items


class AnueProvider(WebSearchProvider):
    """Public Anue/cnyes news search. No API key; no auth header."""

    def __init__(
        self,
        *,
        settings: ResearchSettings | None = None,
        http_settings: HttpSettings | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        # Anue has no API key; the base class stores one but never reads it.
        super().__init__("", settings=settings)
        self._http_settings = http_settings
        self._transport = transport

    def _request_settings(self, timeout_seconds: float) -> HttpSettings:
        """Per-search HTTP settings: the platform's retry and rate policy, the
        research breaker thresholds, and the adaptive per-query timeout."""
        base = self._http_settings or get_platform_settings().http
        return HttpSettings(
            timeout_seconds=timeout_seconds,
            retries=base.retries,
            backoff_base_seconds=base.backoff_base_seconds,
            rate_limit_per_second=base.rate_limit_per_second,
            breaker_failure_threshold=self._settings.search_circuit_breaker_failure_threshold,
            breaker_recovery_seconds=self._settings.search_circuit_breaker_recovery_seconds,
        )

    async def _fetch(
        self,
        url: str,
        params: dict[str, Any],
        http_settings: HttpSettings,
        timeout: float,
    ) -> list[Any]:
        """One resilient GET; HTTP >= 400 and non-JSON responses wrap as
        `WebSearchError`, items parse defensively (contract §7.2)."""
        async with create_client(http_settings, transport=self._transport) as client:
            response = await asyncio.wait_for(
                request_resilient(
                    _BREAKER_NAME,
                    client,
                    "GET",
                    url,
                    settings=http_settings,
                    params=params,
                ),
                timeout=timeout,
            )
        if response.status_code >= 400:
            raise WebSearchError(f"Anue returned HTTP {response.status_code}")
        try:
            payload = response.json()
        except ValueError as exc:
            raise WebSearchError("Anue returned a non-JSON response") from exc
        return _parse_items(payload)

    async def search(
        self, query: str, num_results: int = 10, timeout_budget: float | None = None
    ) -> list[dict[str, Any]]:
        """Search cnyes news. Results keep cnyes' relevance order (no re-sort)."""
        if not self.is_healthy():
            logger.warning("Anue provider is unhealthy - skipping search")
            raise WebSearchError("Anue provider disabled due to repeated failures")

        search_timeout = self._calculate_timeout(query, timeout_budget)
        http_settings = self._request_settings(search_timeout)

        results: list[dict[str, Any]] = []
        first_error: Exception | None = None
        for page in range(1, _MAX_PAGES + 1):
            if page > 1:
                await asyncio.sleep(_PAGE_DELAY_SECONDS)
            try:
                raw_items = await self._fetch(
                    f"{_BASE_URL}/media/api/v1/search/news",
                    {"q": query, "page": page},
                    http_settings,
                    search_timeout,
                )
                page_results = self._map_items(raw_items)
            except TimeoutError as exc:
                if page == 1:
                    self._record_failure("timeout")
                    raise WebSearchError(
                        f"Anue search timed out after {search_timeout:.1f} seconds"
                    ) from exc
                first_error = first_error or exc
                logger.warning(
                    "Anue search page %d timed out - keeping partial results", page
                )
                break
            except CircuitOpenError as exc:
                if page == 1:
                    self._record_failure("error")
                    raise WebSearchError(f"Anue search failed: {exc}") from exc
                first_error = first_error or exc
                logger.warning(
                    "Anue search page %d circuit open - keeping partial results: %s",
                    page,
                    exc,
                )
                break
            except WebSearchError as exc:
                if page == 1:
                    self._record_failure("error")
                    raise
                first_error = first_error or exc
                logger.warning(
                    "Anue search page %d request failed - keeping partial results", page
                )
                break
            except Exception as exc:
                if page == 1:
                    self._record_failure("error")
                    raise WebSearchError(f"Anue search failed: {exc}") from exc
                first_error = first_error or exc
                logger.warning(
                    "Anue search page %d request failed - keeping partial results: %s",
                    page,
                    exc,
                )
                break

            results.extend(page_results)
            # Stop conditions (§7.2): enough mapped results, end of results
            # (short page), or the last permitted page.
            if len(results) >= num_results or len(raw_items) < _PAGE_SIZE:
                break

        if not results and first_error is not None:
            raise first_error
        self._record_success()
        return results[:num_results]

    async def get_category_news(
        self, category_slug: str = "twstock", limit: int = 20
    ) -> list[dict[str, Any]]:
        """Fetch one page of a cnyes category feed (contract §7.2).

        Direct utility accessor: a single request with `limit` honored
        (capped at the page size), the same error wrapping as search, and no
        health gate or breaker recording -- mirroring finmind's `fetch_news`
        accessor precedent.
        """
        search_timeout = self._calculate_timeout(category_slug)
        http_settings = self._request_settings(search_timeout)
        raw_items = await self._fetch(
            f"{_BASE_URL}/media/api/v1/newslist/category/{category_slug}",
            {"page": 1, "limit": min(limit, _PAGE_SIZE)},
            http_settings,
            search_timeout,
        )
        return self._map_items(raw_items)

    # `get_content` is intentionally NOT overridden: cnyes exposes no public
    # detail API (contract §7.2), so the base `NotImplementedError` stands.

    def _map_items(self, items: list[Any]) -> list[dict[str, Any]]:
        """Map raw cnyes items to the shared 11-key provider shape (§7.2).

        Non-dict items and items without `newsId` are skipped. ORDER IS
        PRESERVED: cnyes ranks by relevance and nothing is re-sorted.
        """
        results: list[dict[str, Any]] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            news_id = item.get("newsId")
            if not news_id:
                continue
            url = f"https://news.cnyes.com/news/id/{news_id}"
            title = re.sub(r"</?mark>", "", str(item.get("title") or ""))
            if not title:
                title = "No Title"
            content = html.unescape(str(item.get("content") or ""))[:_CONTENT_CHARS]
            published_date = ""
            try:
                published_date = datetime.fromtimestamp(
                    int(item.get("publishAt")), tz=_TAIPEI_TZ
                ).isoformat()
            except (TypeError, ValueError):
                published_date = ""
            results.append(
                {
                    "url": url,
                    "title": title,
                    "content": content,
                    "raw_content": content,
                    "published_date": published_date,
                    "score": _DEFAULT_SCORE,
                    "financial_relevance": financial_relevance(
                        url=url,
                        text=content,
                        title=title,
                        published_date=published_date or None,
                    ),
                    "provider": "anue",
                    "author": str(item.get("signature") or "").strip(),
                    "domain": extract_domain(url),
                    "is_authoritative": is_authoritative_source(url),
                }
            )
        return results
