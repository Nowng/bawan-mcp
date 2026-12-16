# follow-up B (integration gate) — TPEx live drift tests.
# Part 1: TWSEMCPServer/tests/contract/test_otc_api.py verbatim (impl-map §3 family #3) —
# the 5 openapi/v1 endpoints whose hardcoded fields tools display.
# Part 2: representative legacy sources/tpex gateway checks (daily quotes / monthly trading
# days / margin balances) — parsers raise UpstreamFormatError when columns change.
"""TPEx（櫃買）drift tier：openapi 寫死欄位 + legacy 報價/月成交/資券 gateway。"""
import re

import pytest

from bawan.sources.tpex.daily_quotes import otc_daily_quotes
from bawan.sources.tpex.margin_balance import otc_margin_balances
from bawan.sources.tpex.trading_stock import trading_stock_month
from tests.integration.helpers import fetch_or_skip, gateway_or_skip, records_or_skip

pytestmark = pytest.mark.integration

TPEX_BASE = "https://www.tpex.org.tw/openapi/v1"


class TestOTCDailyCloseAPI:
    """Tool get_otc_daily（不帶 date 時）用 SecuritiesCompanyCode 篩選，並顯示這些寫死欄位。"""

    def test_hardcoded_fields_exist(self):
        result = records_or_skip(fetch_or_skip(f"{TPEX_BASE}/tpex_mainboard_daily_close_quotes"), "tpex_mainboard_daily_close_quotes")
        first = result[0]
        required = [
            "Date", "SecuritiesCompanyCode", "CompanyName", "Close", "Change", "Open", "High", "Low",
            "Average", "TradingShares", "TransactionAmount", "TransactionNumber",
        ]
        missing = [f for f in required if f not in first]
        assert not missing, (
            f"tpex_mainboard_daily_close_quotes removed fields that get_otc_daily uses.\n"
            f"Missing: {missing}\n"
            f"Actual fields: {sorted(first.keys())}"
        )


class TestOTCTradingWarningAPI:
    """Tool get_otc_warning_stocks 顯示注意事由與收盤價。"""

    def test_hardcoded_fields_exist(self):
        result = records_or_skip(fetch_or_skip(f"{TPEX_BASE}/tpex_trading_warning_information"), "tpex_trading_warning_information")
        first = result[0]
        required = ["SecuritiesCompanyCode", "CompanyName", "TradingInformation", "ClosePrice"]
        missing = [f for f in required if f not in first]
        assert not missing, (
            f"tpex_trading_warning_information removed fields that get_otc_warning_stocks uses.\n"
            f"Missing: {missing}\nActual fields: {sorted(first.keys())}"
        )


class TestOTCDisposalAPI:
    """Tool get_otc_disposal_stocks 顯示處置期間與原因。"""

    def test_hardcoded_fields_exist(self):
        result = records_or_skip(fetch_or_skip(f"{TPEX_BASE}/tpex_disposal_information"), "tpex_disposal_information")
        first = result[0]
        required = ["SecuritiesCompanyCode", "CompanyName", "DispositionPeriod", "DispositionReasons"]
        missing = [f for f in required if f not in first]
        assert not missing, (
            f"tpex_disposal_information removed fields that get_otc_disposal_stocks uses.\n"
            f"Missing: {missing}\nActual fields: {sorted(first.keys())}"
        )


class TestOTCOddLotAPI:
    """Tool get_otc_odd_lot 顯示零股價格與成交資料。"""

    def test_hardcoded_fields_exist(self):
        result = records_or_skip(fetch_or_skip(f"{TPEX_BASE}/tpex_odd_stock"), "tpex_odd_stock")
        first = result[0]
        required = ["SecuritiesCompanyCode", "CompanyName", "TradeVolume", "Price", "TradeAmount"]
        missing = [f for f in required if f not in first]
        assert not missing, (
            f"tpex_odd_stock removed fields that get_otc_odd_lot uses.\n"
            f"Missing: {missing}\nActual fields: {sorted(first.keys())}"
        )


class TestOTCIndexAPI:
    """Tool get_otc_index 顯示開高低收漲跌。"""

    def test_hardcoded_fields_exist(self):
        result = records_or_skip(fetch_or_skip(f"{TPEX_BASE}/tpex_index"), "tpex_index")
        first = result[0]
        required = ["Date", "Open", "High", "Low", "Close", "Change"]
        missing = [f for f in required if f not in first]
        assert not missing, (
            f"tpex_index removed fields that get_otc_index uses.\n"
            f"Missing: {missing}\nActual fields: {sorted(first.keys())}"
        )


class TestLegacyGateways:
    """legacy sources/tpex gateway —— 欄位改名/列寬改變時 parser 丟 UpstreamFormatError。"""

    def test_otc_daily_quotes_latest_day(self):
        day = gateway_or_skip(otc_daily_quotes)
        if day is None:
            pytest.skip("TPEx 目前沒有最新報價（上游無資料，非 interface 變更）")
        assert day.quotes, f"{day.date} 沒有報價列"
        assert all(q.code and q.name for q in day.quotes), "存在空代號/名稱列——欄位已變"
        assert any(q.close is not None for q in day.quotes), f"{day.date} 全部無成交價——收盤欄已變"

    def test_trading_stock_month_parses(self):
        month = gateway_or_skip(trading_stock_month, "6488", 2025, 1)
        if month is None:
            pytest.skip("TPEx 沒有 6488 2025-01 的成交資料（非 interface 變更）")
        assert month.code == "6488"
        assert month.rows, "2025-01 應有成交列"
        assert all(r.day.year == 2025 and r.day.month == 1 for r in month.rows), "出現非 2025-01 的資料列"
        assert any(r.close is not None for r in month.rows), "整月無收盤價——close 欄已變"

    def test_margin_balances_latest_day(self):
        day = gateway_or_skip(otc_margin_balances)
        assert re.fullmatch(r"\d{8}", day.date), f"回應日期不再是 YYYYMMDD：{day.date!r}"
        assert day.balances, f"{day.date} 資券明細为空——欄位已變"
        assert all(b.code for b in day.balances), "存在空代號列——欄位已變"