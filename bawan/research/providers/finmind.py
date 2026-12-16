"""FinMind TW-news search provider: stock-code news via the FinMind v4 API.

FinMind (https://finmindtrade.com) is a TW market-data platform whose v4
REST API exposes the `TaiwanStockNews` dataset (aggregated TW news:
`date/stock_id/title/link/source` per item — live-verified 2026-12-16; the
`content` field named in older FinMind docs is absent from v4 rows, so it
maps to "" here by design) at
`GET /api/v4/data` with `dataset`/`data_id`/`start_date` query params and
`Authorization: Bearer {token}` auth (token via `FINMIND_API_TOKEN`;
~600 req/hr with a token). The research query is scanned for TW stock
codes (4-6 digits); each unique code gets one request for today's news
(one day per request).

Requests go through `bawan.platform.http_async.request_resilient`, so the
shared per-name rate limiter, circuit breaker, and retry policy apply
(breaker name `finmind_search`), with the breaker thresholds taken from
`ResearchSettings` exactly as `searxng.py` does. Results normalize to the
shared 11-key provider shape so the research agents cannot tell the
backends apart; FinMind returns no native score, so results carry the
default score and `raw_content` equals the truncated `content`. Search
sorts by `(financial_relevance, score)` like SearXNG. This is an additive
source (FEATURE-MAP 決策 #2): it degrades individually -- a missing token
or repeated failures disable only this provider, never the others.
"""
# P4e build: authored against bawan/p4e-porting-contract.md §7.1
# (spec node bawan.research.provider-finmind).

from __future__ import annotations

import asyncio
import logging
import re
from datetime import date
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

_BREAKER_NAME = "finmind_search"
_CONTENT_CHARS = 2000
_DEFAULT_SCORE = 0.7
_MAX_CODES_PER_SEARCH = 5
_STOCK_CODE_RE = re.compile(r"\b\d{4,6}\b")
_BASE_URL = "https://api.finmindtrade.com"
_DATASET = "TaiwanStockNews"


class FinMindProvider(WebSearchProvider):
    """TW-news search provider backed by the FinMind v4 `TaiwanStockNews` API."""

    def __init__(
        self,
        api_key: str,
        *,
        settings: ResearchSettings | None = None,
        http_settings: HttpSettings | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        super().__init__(api_key, settings=settings)
        self._http_settings = http_settings
        self._transport = transport
        # The token is NEVER logged (contract §7.1 redaction rule).
        logger.info("Initialized FinMindProvider")

    def is_healthy(self) -> bool:
        """Healthy only with a non-empty API token and no failure-disable."""
        return bool(self.api_key.strip()) and super().is_healthy()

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

    async def search(
        self, query: str, num_results: int = 10, timeout_budget: float | None = None
    ) -> list[dict[str, Any]]:
        """Search FinMind news for the stock codes found in `query`."""
        codes = list(dict.fromkeys(_STOCK_CODE_RE.findall(query)))[
            :_MAX_CODES_PER_SEARCH
        ]
        if not codes:
            logger.debug("FinMind search found no stock codes in query - skipping")
            return []

        if not self.is_healthy():
            if not self.api_key.strip():
                raise WebSearchError(
                    "FinMind provider disabled: missing API token "
                    "(set FINMIND_API_TOKEN)"
                )
            raise WebSearchError("FinMind provider disabled due to repeated failures")

        search_timeout = self._calculate_timeout(query, timeout_budget)
        http_settings = self._request_settings(search_timeout)

        results: list[dict[str, Any]] = []
        first_error: Exception | None = None
        for code in codes:
            try:
                items = await self._fetch_news(code, http_settings, search_timeout)
                results.extend(self._map_items(items))
            except TimeoutError as exc:
                self._record_failure("timeout")
                logger.warning("FinMind news fetch timed out for stock %s", code)
                if first_error is None:
                    first_error = exc
            except CircuitOpenError as exc:
                self._record_failure("error")
                logger.warning("FinMind circuit open for stock %s: %s", code, exc)
                if first_error is None:
                    first_error = exc
            except Exception as exc:  # noqa: BLE001 — contract §7.1 mandates the per-code catch-all (degrade+skip)
                self._record_failure("error")
                logger.warning(
                    "FinMind news fetch failed for stock %s: %s", code, exc
                )
                if first_error is None:
                    first_error = exc

        if not results and first_error is not None:
            if isinstance(first_error, TimeoutError):
                raise WebSearchError("FinMind search timed out") from first_error
            if isinstance(first_error, WebSearchError):
                raise first_error
            raise WebSearchError(
                f"FinMind search failed: {first_error}"
            ) from first_error

        self._record_success()
        results.sort(key=lambda x: (x["financial_relevance"], x["score"]), reverse=True)
        return results[:num_results]

    async def _fetch_news(
        self, stock_id: str, http_settings: HttpSettings, timeout: float
    ) -> list[dict[str, Any]]:
        """One request per stock code: today's news from the FinMind v4 API.

        The auth header is built here and never logged or echoed (contract
        §7.1 redaction): raised messages carry only status/msg/stock_id.
        """
        params = {
            "dataset": _DATASET,
            "data_id": stock_id,
            "start_date": date.today().isoformat(),
        }
        headers = {"Authorization": f"Bearer {self.api_key}"}
        async with create_client(http_settings, transport=self._transport) as client:
            response = await asyncio.wait_for(
                request_resilient(
                    _BREAKER_NAME,
                    client,
                    "GET",
                    f"{_BASE_URL}/api/v4/data",
                    settings=http_settings,
                    params=params,
                    headers=headers,
                ),
                timeout=timeout,
            )

        if response.status_code >= 400:
            raise WebSearchError(f"FinMind returned HTTP {response.status_code}")
        try:
            payload = response.json()
        except ValueError as exc:
            raise WebSearchError("FinMind returned a non-JSON response") from exc
        if not isinstance(payload, dict):
            raise WebSearchError("FinMind returned a non-object payload")
        if "status" in payload and payload["status"] != 200:
            raise WebSearchError(f"FinMind API error: {payload.get('msg')}")
        items = payload.get("data")
        if not isinstance(items, list):
            return []
        return items

    async def fetch_news(self, stock_id: str) -> list[dict[str, Any]]:
        """Public structured accessor for future tools (contract §7.1):
        single code, today's date, same mapping as `search`."""
        search_timeout = self._calculate_timeout(stock_id)
        http_settings = self._request_settings(search_timeout)
        items = await self._fetch_news(stock_id, http_settings, search_timeout)
        return self._map_items(items)

    # `get_content` is intentionally NOT overridden: FinMind exposes no
    # content-extraction endpoint (contract §7.1), so the base
    # `NotImplementedError` stands.

    def _map_items(self, items: list[Any]) -> list[dict[str, Any]]:
        """Map raw FinMind news items to the shared 11-key provider shape
        (contract §7.1 mapping table); non-dict items are skipped."""
        results: list[dict[str, Any]] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            url = str(item.get("link") or "")
            title = str(item.get("title") or "No Title")
            content = str(item.get("content") or "")[:_CONTENT_CHARS]
            published_date = str(item.get("date") or "")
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
                    "provider": "finmind",
                    "author": str(item.get("source") or ""),
                    "domain": extract_domain(url),
                    "is_authoritative": is_authoritative_source(url),
                }
            )
        return results
