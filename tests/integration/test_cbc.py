# follow-up B (integration gate) — CBC (中央銀行) BP01D01 live drift tests, ported from
# TWSEMCPServer/tests/contract/test_tdcc_macro_api.py::TestCbcExchangeRates (impl-map §3 family #8).
"""央行匯率 BP01D01 drift tier.

BP01D01 只透過 sources/cbc/exchange_rates.py 讀：data.structure.Table1 當幣別、data.dataSets
每列是 YYYYMMDD 加各幣別匯率；結構、列寬或日期格式改了，gateway 丟 UpstreamFormatError。
整檔 ~1.3MB 1993 至今，CBC 約每月更新。
"""
import re

import pytest

from bawan.sources.cbc.exchange_rates import FILE, URL, exchange_rates
from tests.integration.helpers import fetch_or_skip, gateway_or_skip

pytestmark = pytest.mark.integration


def _fetch_raw():
    return fetch_or_skip(URL, params={"FileName": FILE}, timeout=60)


class TestCbcRawStructure:
    """原始回應結構（required ⊆ live）：meta.last_updated、Table1 幣別列、dataSets 列寬與日期格式。"""

    def test_envelope_and_rows(self):
        resp = _fetch_raw()
        assert isinstance(resp, dict), f"回應不再是 JSON 物件：{type(resp).__name__}"
        data = resp.get("data") or {}
        table1 = (data.get("structure") or {}).get("Table1")
        rows = data.get("dataSets")
        assert isinstance(table1, list) and table1, f"data.structure.Table1 已消失或为空：{str(resp)[:200]}"
        assert all(isinstance(c, dict) and c.get("data") for c in table1), f"Table1 幣別列結構已變：{table1[:3]}"
        assert isinstance(rows, list) and rows, "data.dataSets 已消失或为空"
        first = rows[0]
        assert isinstance(first, list) and len(first) == len(table1) + 1, (
            f"資料列寬度不再是 Table1+1（{len(table1)}+1）：{str(first)[:120]}"
        )
        assert re.fullmatch(r"\d{8}", str(first[0])), f"日期不再是 YYYYMMDD：{first[0]!r}"

    def test_meta_last_updated_present(self):
        resp = _fetch_raw()
        meta = resp.get("meta") or {}
        last_updated = str(meta.get("last_updated") or "")
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", last_updated), f"meta.last_updated 格式已變：{last_updated!r}"


class TestCbcGateway:
    """sources/cbc/exchange_rates.py::exchange_rates — 結構、列寬或日期格式改了 gateway 丟
    UpstreamFormatError；這裡通過代表整檔 1993 至今全部列都parse得動。"""

    def test_file_parses(self):
        """ref test_tdcc_macro_api.py::TestCbcExchangeRates::test_file_parses verbatim 適配。"""
        table = gateway_or_skip(exchange_rates)
        assert table is not None and table.days, "BP01D01 沒有資料"
        assert any("NTD/USD" in c for c in table.currencies), f"新台幣欄位名稱已變更: {table.currencies}"
        assert table.last_updated, "meta.last_updated 已移除"

    def test_days_oldest_first_and_sorted(self):
        table = gateway_or_skip(exchange_rates)
        assert table is not None
        dates = [d.date for d in table.days]
        assert dates == sorted(dates), "資料列不再由舊到新排列"
        assert dates[0].year < 2000, f"1993 起的歷史資料已消失：{dates[0]}"
        # 最新一列應有完整匯率（"-" 只出现在 1993 歐元等歷史缺值）
        assert any(r is not None for r in table.days[-1].rates), f"最新一列全為 None：{table.days[-1]}"
