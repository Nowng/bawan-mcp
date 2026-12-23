# follow-up B (integration gate) — TDCC (集保) live drift tests, ported from
# TWSEMCPServer/tests/contract/test_tdcc_macro_api.py (impl-map §5; NDC section ported in test_ndc.py).
"""TDCC 集保 drift tier：open data 1-5 CSV（持股分級 1–17）+ 集保查詢頁（token chaining、查無此資料）。"""
import pytest

from bawan.sources.tdcc import opendata
from bawan.sources.tdcc.levels import TOTAL
from bawan.sources.tdcc.qry_stock import StockQuery
from tests.integration.helpers import fetch_bytes_or_skip, gateway_or_skip

pytestmark = pytest.mark.integration


class TestTdccShareholdingDistribution:
    """open data 1-5 只透過 bawan/sources/tdcc/opendata.py 讀：欄位依表頭名稱取，改名時 gateway 丟
    UpstreamFormatError。工具寫死持股分級 1–17 的意義。"""

    def test_levels_of_one_code(self):
        dist = gateway_or_skip(opendata.latest_distribution, "2330")
        if dist is None:
            body = fetch_bytes_or_skip(opendata.URL, timeout=60)
            if len(body.decode("utf-8-sig").splitlines()) < 2:
                pytest.skip("集保股權分散表目前沒有資料（上游無資料，非 interface 變更）")
            pytest.fail("2330 不在集保股權分散表中，證券代號欄格式可能已變更")
        assert sorted(h.level for h in dist.levels) == list(range(1, 18)), (
            f"持股分級不再是 1–17: {sorted(h.level for h in dist.levels)}")
        total = next(h for h in dist.levels if h.level == TOTAL)
        assert total.pct == 100, f"第 17 級不再是合計（100%）: {total}"


class TestTdccQueryPage:
    """weeks > 1 走集保查詢頁，只透過 bawan/sources/tdcc/qry_stock.py 讀：GET 取 token／日期清單（含
    JSESSIONID），每週 POST 一次，token 逐次更新；結果表依表頭名稱取欄，改名時 gateway 丟
    UpstreamFormatError。"""

    def test_page_form_token_and_week_list(self):
        query = gateway_or_skip(StockQuery)  # 缺 token／firDate／日期清單會直接 raise
        # 工具依序取前 N 週當作由新到舊的趨勢
        assert query.dates == sorted(query.dates, reverse=True), f"scaDate 不再由新到舊排列: {query.dates[:5]}"

    def test_week_levels_and_token_chaining(self):
        query = gateway_or_skip(StockQuery)
        week = gateway_or_skip(lambda _client: query.week("2330", query.dates[0]))
        assert week is not None, "2330 最新一週查無資料"
        assert [h.level for h in week.levels] == list(range(1, 16)) + [TOTAL], (
            f"結果表的級距列已變更: {[h.level for h in week.levels]}")
        assert week.total.pct == 100, f"合計列的占比不再是 100%（欄位對應可能已變更）: {week.total}"
        # 第二週用上一個回應發的 token
        assert gateway_or_skip(lambda _client: query.week("2330", query.dates[1])) is not None

    def test_unknown_code_is_no_data(self):
        """查無此資料的字樣是 gateway 區分「沒資料」與錯誤頁的依據."""
        query = gateway_or_skip(StockQuery)
        assert gateway_or_skip(lambda _client: query.week("9999", query.dates[0])) is None
