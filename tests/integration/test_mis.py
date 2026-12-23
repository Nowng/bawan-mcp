# follow-up B (integration gate) — MIS realtime live drift tests, ported from
# TWSEMCPServer/tests/contract/{test_realtime_api.py, test_etf_api.py::TestMisAllEtf}
# (impl-map §3 family #5). Required-field set = the reference's hard set (c, ex + the
# five-level a/b/f/g with "_" separators); bawan's _to_quote reads z/o/h/l/y/u/w/v/d/t
# via .get() with defaults, so those degrade to "-" downstream instead of breaking.
"""MIS 即時報價 / ETF 淨值揭露 drift tier.

getStockInfo.jsp 的 msgArray 是 tool get_realtime_quote 的唯一來源；c 用於代號比對與
OTC fallback 判斷，ex 用於上市/上櫃判斷，a/b/f/g 五檔以 "_" 分隔。all_etf.txt 的 a1
群組是 ETF 淨值揭露的唯一來源。欄位改名、分隔符改變時這裡失敗。
"""
import re

import pytest

from bawan.sources.mis.etf_nav import fetch_etf_nav
from bawan.sources.mis.stock_info import MIS_URL, realtime_quotes
from tests.integration.helpers import fetch_or_skip, gateway_or_skip

pytestmark = pytest.mark.integration

# 固定歷史交易日：2330 台積電（上市）、6488 瑞鼎（上櫃，走 otc_ retry 路徑）
FIXED_LISTED = "2330"
FIXED_OTC = "6488"


class TestRealtimeQuoteAPI:
    """Tool get_realtime_quote 使用 msgArray 中的 c, ex 與五檔 a/b/f/g 欄位。"""

    def test_api_returns_msg_array_with_required_fields(self):
        """確認 API 可達且 tool 依賴的關鍵欄位存在。（ref test_realtime_api.py:17-35 verbatim 適配）"""
        result = fetch_or_skip(MIS_URL, params={"ex_ch": f"tse_{FIXED_LISTED}.tw", "json": 1, "delay": 0})
        assert "msgArray" in result
        if not result["msgArray"]:
            pytest.skip("MIS 目前沒有回傳報價（上游無資料，非 interface 變更）")
        item = result["msgArray"][0]
        keys = sorted(item.keys())
        # c 用於代號比對, ex 用於上市/上櫃判斷
        assert "c" in item, f"欄位 'c' 不存在，現有: {keys}"
        assert "ex" in item, f"欄位 'ex' 不存在，現有: {keys}"
        # a/b 五檔價格用 _ 分隔, f/g 五檔量用 _ 分隔
        for field in ["a", "b", "f", "g"]:
            assert field in item, f"欄位 '{field}' 不存在，現有: {keys}"
            assert "_" in item[field], f"欄位 '{field}' 不含 _ 分隔符，格式可能已變: {item[field]!r}"


class TestMisAllEtf:
    """all_etf.txt 的 a1 群組（ref test_etf_api.py::TestMisAllEtf verbatim 適配）。"""

    def test_structure(self):
        payload = fetch_or_skip("https://mis.twse.com.tw/stock/data/all_etf.txt")
        groups = payload.get("a1")
        assert isinstance(groups, list) and groups, f"all_etf.txt 不再有 a1 群組: {str(payload)[:200]}"
        items = [i for g in groups for i in (g.get("msgArray") or [])]
        if not items:
            pytest.skip("all_etf.txt 目前沒有任何 ETF（上游無資料，非 interface 變更）")
        missing = {k for k in "abcdefghij" if any(k not in i for i in items)}
        assert not missing, f"all_etf.txt 欄位已變更，缺少 {sorted(missing)}"
        bad = [i["a"] for i in items if not re.fullmatch(r"\d{4,6}[A-Z]?", str(i["a"]).strip())]
        assert not bad, f"all_etf.txt 的 a 欄不再是 ETF 代號: {bad[:5]}"


class TestRealtimeGateway:
    """sources/mis/stock_info.py::realtime_quotes — tool 只透過這個 gateway 讀即時報價。
    Quote 的 code/name/market/prev_close 由 c/n/ex/y 建出；y（昨收）消失時 prev_close 變 None，
    這裡就會失敗。六檔/五檔解析靠 _levels 的 "_" 切分，分隔符改變時 asks/bids 結構會壞。
    """

    def test_listed_quote_parses(self):
        quotes = gateway_or_skip(realtime_quotes, [FIXED_LISTED])
        assert quotes, f"{FIXED_LISTED} 應有即時報價"
        q = quotes[0]
        assert q.code == FIXED_LISTED and q.name, f"代號/名稱解析已變：{q.code!r}/{q.name!r}"
        assert q.market == "上市", f"ex 判斷已變（ex != tse 却標上櫃？）：{q.market!r}"
        assert q.prev_close is not None, f"昨收價 y 格式已變更：{q!r}"
        assert q.asks and q.bids, f"五檔 a/b 欄已消失或为空：asks={q.asks} bids={q.bids}"

    def test_otc_code_falls_back_to_otc_prefix(self):
        """tse_ 查不到的代號走 otc_ retry——6488 是上櫃股，retry 路徑壞掉時这里失敗。"""
        quotes = gateway_or_skip(realtime_quotes, [FIXED_OTC])
        assert quotes, f"{FIXED_OTC}（上櫃）經 otc_ retry 後應有報價"
        q = quotes[0]
        assert q.code == FIXED_OTC
        assert q.market == "上櫃", f"上櫃判斷已變：{q.market!r}"
        assert q.prev_close is not None, f"昨收價 y 格式已變更：{q!r}"


class TestEtfNavGateway:
    """sources/mis/etf_nav.py::fetch_etf_nav — tool 只透過這個 gateway 讀 ETF 淨值。
    parse_all_etf 依 a1/msgArray/a-c 欄位建列；a1 結構改了 gateway 丟 UpstreamFormatError
    或回空列，這裡就會失敗。
    """

    def test_feed_parses_into_rows(self):
        rows = gateway_or_skip(fetch_etf_nav)
        assert rows, "all_etf.txt 解析不出任何 ETF 列"
        codes = [r.code for r in rows]
        assert all(c and c.strip() for c in codes), f"存在空代號列：{codes[:10]}"
        assert all(r.date for r in rows), "存在空資料日期列——i 欄已消失"
