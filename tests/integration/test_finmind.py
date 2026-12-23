# follow-up B (integration gate) — FinMind research provider live drift tests
# (impl-map §2 IF-B4; contract §7.2 marker + §7.4 "fetch via provider live path
# with token + assert required fields"; §8 required-fields source = provider
# contract — the reference repo has no FinMind implementation).
"""FinMind live drift tests — bawan/research/providers/finmind.py.

Env-gated by ``requires_finmind`` (contract §7.2, verbatim in
tests/integration/conftest.py): every test here skips while
``FINMIND_API_TOKEN`` is unset (STOP rule 6 — skip and report, never fake a
token). The token is read from the environment and only ever travels in the
``Authorization`` header; it is never hardcoded, logged, or interpolated into
assertion messages (contract §7.1 redaction).

Two tiers:

1. Raw payload shape — the v4 wrapper the provider's `_fetch_news` parses
   (object payload, ``status`` 200-or-absent, ``data`` list) and the row
   fields `_map_items` consumes (``link``, ``title``, ``date``, ``source`` —
   plus ``content``, which is consumed but absent upstream, see drift note).
   Row shape anchored by the P4e unit fixtures
   (tests/research/test_finmind.py:100-113); ``stock_id`` is not parser-
   consumed and deliberately not asserted.

   Drift note (2026-12-16, first live run with token): live v4 rows carry
   exactly ``date/link/source/stock_id/title`` — no ``content``. Probed 2330
   across 2026-06-01 / 11-15 / 12-01 / 12-10 / 12-16 (286+ rows, zero with
   ``content``); the v3 endpoint is retired (404) and FinMind's older docs
   name the body field ``description``. ``content`` therefore left
   REQUIRED_ROW_FIELDS (Option A ruling, sensei 2026-12-16); `_map_items`
   maps missing content to "" by design, so this tier now guards the four
   fields that actually ship upstream.
2. Provider level — ``FinMindProvider.fetch_news()`` (the public live path,
   contract §7.1) through the resilient HTTP stack, asserting the shared
   11-key provider shape.

Note: the live path requests ``start_date`` = today, so a quiet news day
legitimately returns an empty list — `records_or_skip` treats that as
"no data upstream", not an interface change.
"""

import asyncio
import os
from datetime import date

import pytest

from bawan.research.providers.finmind import FinMindProvider
from tests.integration.conftest import requires_finmind
from tests.integration.helpers import fetch_or_skip, records_or_skip

pytestmark = [pytest.mark.integration, requires_finmind]

DATA_URL = "https://api.finmindtrade.com/api/v4/data"
DATASET = "TaiwanStockNews"
STOCK_ID = "2330"  # 台積電 — same code the unit fixtures use.

# Row fields the provider consumes (finmind.py `_map_items`); all map with
# silent fallbacks, so presence assertions are the drift detector. `content`
# is consumed but NOT asserted — live v4 rows lack it (drift note above;
# Option A ruling, sensei 2026-12-16).
REQUIRED_ROW_FIELDS = {"link", "title", "date", "source"}

# The shared 11-key provider shape (contract §7.1 mapping table).
PROVIDER_KEYS = {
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


def _params() -> dict[str, str]:
    return {"dataset": DATASET, "data_id": STOCK_ID, "start_date": date.today().isoformat()}


def _headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {os.environ['FINMIND_API_TOKEN']}"}


class TestFinMindPayload:
    def test_payload_shape(self):
        payload = fetch_or_skip(DATA_URL, params=_params(), headers=_headers())
        assert isinstance(payload, dict), f"FinMind payload 應為 dict，實際為 {type(payload).__name__}"
        # `_fetch_news` raises WebSearchError when status != 200 — a renamed
        # status wrapper must not slip through as "healthy".
        if "status" in payload:
            assert payload["status"] == 200, f"FinMind status 已變: {payload.get('status')} msg={payload.get('msg')}"
        items = payload.get("data")
        assert isinstance(items, list), f"payload['data'] 應為 list，實際為 {type(items).__name__}"
        items = records_or_skip(items, "FinMind data")
        sample = items[0]
        assert isinstance(sample, dict), f"row 應為 dict，實際為 {type(sample).__name__}"
        missing = REQUIRED_ROW_FIELDS - set(sample)
        assert not missing, f"FinMind row 欄位已漂移，缺少 {sorted(missing)}: {sorted(sample)}"


class TestFinMindProviderShape:
    def test_fetch_news_provider_shape(self):
        provider = FinMindProvider(os.environ["FINMIND_API_TOKEN"])
        results = asyncio.run(provider.fetch_news(STOCK_ID))
        assert isinstance(results, list), f"fetch_news 應回傳 list，實際為 {type(results).__name__}"
        results = records_or_skip(results, "FinMindProvider.fetch_news")
        for r in results:
            assert set(r) == PROVIDER_KEYS, f"provider shape 鍵集合已變: {sorted(set(r) ^ PROVIDER_KEYS)}"
            assert r["content"] == r["raw_content"], "raw_content 應等於截斷後的 content"
            assert r["provider"] == "finmind"
            assert r["score"] == 0.7
            assert isinstance(r["url"], str)
            assert isinstance(r["author"], str)
            assert isinstance(r["domain"], str)
            assert isinstance(r["is_authoritative"], bool)
            assert isinstance(r["financial_relevance"], (int, float))
