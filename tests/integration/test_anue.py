# follow-up B (integration gate) — Anue/cnyes research provider live drift tests
# (impl-map §2 IF-B4; contract §7.4 + §8: required fields from the provider
# contract itself — the reference repo has no cnyes implementation, the Anue
# provider is a bawan-native P4e addition built on the w-dwdata-hub precedent).
"""Anue (cnyes) live drift tests — bawan/research/providers/anue.py.

Two tiers, mirroring the source-family drift tests:

1. Raw payload shape — the JSON wrapper and item fields the provider's
   `_parse_items`/`_map_items` consume (`items.data` with `newsId`, `title`,
   `content`, `publishAt`, `signature`). A renamed or dropped field degrades
   the provider silently (defensive fallbacks), so these assertions are the
   only drift detector for the news-search path.
2. Provider level — `AnueProvider().search()` end-to-end through the resilient
   HTTP stack, asserting the shared 11-key provider shape and its invariants.

Recorded drift (2026-12-16, IF-B4 recon): the category feed
`/media/api/v1/newslist/category/{slug}` answers **422 參數無效** for every
slug/parameter combination probed (twstock/finance/all; page/limit alone,
with zone/time extras; v1 and v2 paths) while `/search/news` still serves.
`get_category_news` is unused by bawan live code, so the accessor is not part
of the tool surface; the raw-endpoint test below stays armed as a strict xfail
— if upstream restores the documented contract the XPASS fails and the marker
comes off.
"""

import asyncio
from datetime import datetime

import pytest

from bawan.research.providers.anue import AnueProvider
from tests.integration.helpers import fetch_or_skip, records_or_skip

pytestmark = pytest.mark.integration

SEARCH_URL = "https://api.cnyes.com/media/api/v1/search/news"
CATEGORY_URL = "https://api.cnyes.com/media/api/v1/newslist/category/twstock"
QUERY = "台積電"

# Raw item fields the provider consumes (anue.py `_map_items`): newsId gates
# the item, title/content/publishAt/signature feed the mapped shape (all with
# silent fallbacks — hence drift-detector status).
REQUIRED_ITEM_FIELDS = {"newsId", "title", "content", "publishAt", "signature"}

# The shared 11-key provider shape (contract §7.2 mapping table).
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


class TestAnueSearchPayload:
    def test_search_payload_shape(self):
        payload = fetch_or_skip(SEARCH_URL, params={"q": QUERY, "page": 1})
        assert isinstance(payload, dict), f"搜尋payload應為dict，實際為 {type(payload).__name__}"
        items = payload.get("items")
        assert isinstance(items, dict), f"payload['items'] 應為 dict（內含 data 列表），實際為 {type(items).__name__}"
        data = items.get("data")
        assert isinstance(data, list), f"payload['items']['data'] 應為 list，實際為 {type(data).__name__}"
        data = records_or_skip(data, "cnyes search")
        sample = data[0]
        assert isinstance(sample, dict), f"item 應為 dict，實際為 {type(sample).__name__}"
        missing = REQUIRED_ITEM_FIELDS - set(sample)
        assert not missing, f"cnyes search item 欄位已漂移，缺少 {sorted(missing)}: {sorted(sample)}"

    @pytest.mark.xfail(
        strict=True,
        reason=(
            "upstream drift 2026-12-16: /newslist/category/{slug} returns 422 參數無效 for all "
            "slugs/params probed while /search/news still serves; get_category_news is unused by "
            "live code — recorded per STOP rule (drift, not papered over). strict: when upstream "
            "restores the contract this XPASS fails and the marker comes off."
        ),
    )
    def test_category_feed_shape(self):
        # Documented contract (anue.py module docstring): category feed honors
        # `limit` (capped at the page size of 20) and serves the same item shape.
        payload = fetch_or_skip(CATEGORY_URL, params={"page": 1, "limit": 20})
        data = records_or_skip(payload.get("items", {}).get("data"), "cnyes category twstock")
        assert len(data) <= 20, f"category feed 未遵守 limit=20，回傳 {len(data)} 筆"
        sample = data[0]
        missing = REQUIRED_ITEM_FIELDS - set(sample)
        assert not missing, f"cnyes category item 欄位已漂移，缺少 {sorted(missing)}: {sorted(sample)}"


class TestAnueProviderShape:
    def test_search_provider_shape(self):
        results = asyncio.run(AnueProvider().search(QUERY, num_results=5))
        results = records_or_skip(results, "AnueProvider.search")
        assert any(r["published_date"] for r in results), (
            "所有结果的 published_date 皆為空 — publishAt 欄位可能已改名或不再是 epoch seconds"
        )
        for r in results:
            assert set(r) == PROVIDER_KEYS, f"provider shape 鍵集合已變: {sorted(set(r) ^ PROVIDER_KEYS)}"
            assert r["url"].startswith("https://news.cnyes.com/news/id/"), f"url 構造已變: {r['url']}"
            assert "<mark>" not in r["title"], "title 仍含 <mark> 標籤 — strip 邏輯失效"
            assert r["content"] == r["raw_content"], "raw_content 應等於 unescaped content"
            assert r["provider"] == "anue"
            assert r["score"] == 0.7
            # publishAt present ⇒ parseable Taipei-time isoformat; absent ⇒ "" fallback.
            if r["published_date"]:
                datetime.fromisoformat(r["published_date"])
            assert isinstance(r["author"], str)
            assert isinstance(r["domain"], str)
            assert isinstance(r["is_authoritative"], bool)
            assert isinstance(r["financial_relevance"], (int, float))
