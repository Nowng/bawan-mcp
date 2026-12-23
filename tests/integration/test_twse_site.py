# follow-up B (integration gate) — TWSE website (www.twse.com.tw) live drift tests, derived
# from bawan/sources/twse/*.py FIELDS constants + the module parsers themselves (impl-map §1:
# ref map has no www.twse entries, so parsers raise UpstreamFormatError = the drift detector).
"""TWSE 網站 rwd JSON {fields,data,stat,date,title} drift tier：17 個 sources/twse gateway 的代表性檢查。"""
import re

import pytest

from bawan.sources.twse.bfi82u import institutional_amounts
from bawan.sources.twse.bfiauu import block_trades
from bawan.sources.twse.bwibbu_d import valuation_ratios
from bawan.sources.twse.fmsrfk import monthly_trading
from bawan.sources.twse.fmtqik import market_turnover
from bawan.sources.twse.mi_5mins_hist import taiex_history
from bawan.sources.twse.mi_index import index_quotes, stock_quotes
from bawan.sources.twse.mi_margn import margin_balances
from bawan.sources.twse.mi_qfiis import foreign_holdings
from bawan.sources.twse.stock_day import stock_day_month
from bawan.sources.twse.t86 import t86_flows
from bawan.sources.twse.twt93u import short_sale_lending_balances
from bawan.sources.twse.twtasu import short_lending_sales
from bawan.sources.twse.twtb4u import day_trading
from tests.integration.helpers import gateway_or_skip

pytestmark = pytest.mark.integration

FIXED_DAY = "20250103"  # 2025-01-03（五），固定歷史日：docstring 範例即該日有資料


class TestTwseSiteGateways:
    def test_stock_day_month_2330(self):
        month = gateway_or_skip(stock_day_month, "2330", 2025, 1)
        assert month is not None, "台積電 2025-01 應有月成交"
        assert month.code == "2330" and month.rows, f"2330 2025-01 無資料列：{month}"
        assert "台積電" in month.title, f"標題已變：{month.title!r}"

    def test_stock_day_month_unknown_code_none(self):
        assert gateway_or_skip(stock_day_month, "9999", 2025, 1) is None, "9999 非上市代號，應回 None"

    def test_valuation_ratios_latest(self):
        report = gateway_or_skip(valuation_ratios)
        assert report.stat == "OK", f"stat 已變：{report.stat!r}"
        assert re.fullmatch(r"\d{8}", report.date), f"date 不再是 YYYYMMDD：{report.date!r}"
        assert report.valuations, "估值表为空——欄位已變"

    def test_institutional_amounts_day(self):
        report = gateway_or_skip(institutional_amounts)
        assert report is not None, "三大法人買賣金額為 None——上游格式已變"
        assert re.fullmatch(r"\d{8}", report.date), f"date 已變：{report.date!r}"
        assert report.amounts, f"{report.date} 金额表为空"

    def test_market_turnover_month(self):
        month = gateway_or_skip(market_turnover)
        assert month is not None and month.days, "市場成交資訊（fmtqik）為空——上游格式已變"

    def test_taiex_history_month(self):
        month = gateway_or_skip(taiex_history)
        assert month is not None and month.days, "加權指數歷史（MI_5MINS_HIST）為空——上游格式已變"

    def test_stock_quotes_allbut0999(self):
        table = gateway_or_skip(stock_quotes)
        assert table is not None and table.quotes, "每日收盤行情（MI_INDEX）為空——上游格式已變"
        assert all(q.code for q in table.quotes), "存在空代號列——欄位已變"

    def test_index_quotes(self):
        board = gateway_or_skip(index_quotes)
        assert board is not None and board.tables, "指數行情（MI_INDEX index）為空——上游格式已變"

    def test_margin_balances_latest(self):
        day = gateway_or_skip(margin_balances)
        assert day is not None, "信用交易（MI_MARGN）為 None——上游格式已變"
        assert re.fullmatch(r"\d{8}", day.date), f"date 已變：{day.date!r}"
        assert day.totals, "信用交易統計為空——欄位已變"

    def test_foreign_holdings_latest(self):
        day = gateway_or_skip(foreign_holdings)
        assert day is not None, "外資持股（MI_QFIIS）為 None——上游格式已變"
        assert day.holdings, f"{day.date} 外資持股為空——欄位已變"

    def test_t86_flows_latest(self):
        # t86 的 _row_parser 依公告 fields 動態建欄，欄位/群組標記（FOREIGN_EX_DEALER 等）
        # 改了 parser 自己丟 UpstreamFormatError——gateway 通過即代表公告格式未變。
        flow = gateway_or_skip(t86_flows)
        assert flow is not None, "三大法人買賣超（T86）為 None——上游格式已變"

    def test_monthly_trading_2330(self):
        year = gateway_or_skip(monthly_trading, "2330")
        assert year is not None and year.months, "台積電月成交（FMSRFK）為空——上游格式已變"
        assert "2330" in year.title, f"標題已變：{year.title!r}"

    def test_block_trades_fixed_day(self):
        day = gateway_or_skip(block_trades, FIXED_DAY)
        if day is None:
            pytest.skip(f"TWSE 在 {FIXED_DAY} 無鉅額交易資料（非 interface 變更）")
        assert re.fullmatch(r"\d{8}", day.date), f"date 已變：{day.date!r}"

    def test_day_trading_latest(self):
        report = gateway_or_skip(day_trading)
        if report is None:
            pytest.skip("TWSE 最新無當日沖銷資料——非 interface 變更")
        assert report, "当日沖銷（TWTB4U）回應結構已變"

    def test_short_sale_lending_balances_fixed_day(self):
        day = gateway_or_skip(short_sale_lending_balances, FIXED_DAY)
        if day is None:
            pytest.skip(f"TWSE 在 {FIXED_DAY} 無資券餘額資料（非 interface 變更）")
        assert day, "資券餘額（TWT93U）回應結構已變"

    def test_short_lending_sales_fixed_day(self):
        day = gateway_or_skip(short_lending_sales, FIXED_DAY)
        if day is None:
            pytest.skip(f"TWSE 在 {FIXED_DAY} 無借券賣出資料（非 interface 變更）")
        assert day, "借券賣出（TWTASU）回應結構已變"
