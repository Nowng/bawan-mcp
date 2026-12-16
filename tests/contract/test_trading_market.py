"""Contract tests for the trading-market tool group (D9, node ``bawan.marketdata.trading-market``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the bespoke
logic of the six custom tools runs against canned responses through a scripted local server
(``tests.helpers.scripted_server``) plus a capturing stand-in for ``FastMCP`` that hands the
registered tool functions back to the test. Verifies the faithful port of
``TWSEMCPServer/tools/trading/market.py`` lines 127-358 (the six custom tools), plus the four
P3e gap-list entries and, in closeout C (KF-C2), the nine K-section Group A entries — all
ported from the file's SIMPLE_LIST_TOOLS factory bundle (lines 17-113) into the new
``EXTRA_LIST_TOOLS`` container. Only the block-daily entry (BFIAUU_d, ``get_block_trades_daily``)
remains unported, excluded by ruling KF-R2.
"""

import json

from fastmcp import FastMCP

from bawan.market_data import trading
from bawan.market_data.trading import market
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.factory import MSG_NO_DATA
from bawan.platform.pagination import MSG_NO_MATCHING_DATA, MSG_OFFSET_OUT_OF_RANGE
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from tests.helpers import scripted_server


# --- fixtures (canned responses) ---

_TOP20_ROWS = [
    {"Rank": "1", "Code": "2330", "Name": "台積電", "TradeVolume": "50000", "Transaction": "8000",
     "ClosingPrice": "950.00", "Dir": "+", "Change": "5.50", "Date": "1141201"},
    {"Rank": "2", "Code": "2317", "Name": "鴻海", "TradeVolume": "30000", "Transaction": "6000",
     "ClosingPrice": "180.00", "Dir": "-", "Change": "2.00", "Date": "1141201"},
    {"Rank": "3", "Code": "2454", "Name": "聯發科", "TradeVolume": "20000", "Transaction": "4000",
     "ClosingPrice": "1200.00", "Dir": "", "Change": "0", "Date": "1141201"},
]

_BFT_TRADED = {"Code": "2330", "Name": "台積電", "TradePrice": "950.00", "TradeVolume": "1000",
               "TradeValue": "950000", "Transaction": "50", "BidVolume": "200", "AskVolume": "300"}
_BFT_NO_TRADE = {"Code": "2317", "Name": "鴻海", "TradePrice": "180.00", "TradeVolume": "",
                 "TradeValue": "", "Transaction": "", "BidVolume": "", "AskVolume": ""}

_GAIN_LOSS_ROWS = [
    {"出表日期": "1141201", "類型": "上市", "上漲": "400", "漲停": "30", "下跌": "200",
     "跌停": "10", "持平": "50", "未成交": "20", "無比價": "5"},
    {"出表日期": "1141201", "類型": "上櫃", "上漲": "300", "漲停": "20", "下跌": "250",
     "跌停": "15", "持平": "40", "未成交": "10", "無比價": "3"},
]

_NOTE_TRANS_ROWS = [
    {"Code": "2330", "Name": "台積電",
     "RecentlyMetAttentionSecuritiesCriteria": " cumulative attention criteria"},
    {"Code": "", "Name": "無代號", "RecentlyMetAttentionSecuritiesCriteria": "dropped row"},
]

_NOTICE_ROWS = [
    {"Number": "1", "Code": "2330", "Name": "台積電", "NumberOfAnnouncement": "3",
     "TradingInfoForAttention": "attention note", "Date": "1141201",
     "ClosingPrice": "950.00", "PE": "15.2"},
    {"Code": "", "Name": "dropped"},
]

_LENDING_ROWS = [
    {"TWSECode": "2330", "TWSEAvailableVolume": "1000", "GRETAICode": "", "GRETAIAvailableVolume": ""},
    {"TWSECode": "2317", "TWSEAvailableVolume": "2000", "GRETAICode": "", "GRETAIAvailableVolume": ""},
    {"TWSECode": "", "TWSEAvailableVolume": "", "GRETAICode": "6488", "GRETAIAvailableVolume": "500"},
]


# --- harness ---

class _StubClient:
    def fetch_data(self, endpoint, **kwargs):
        return []

    def fetch_company_data(self, endpoint, code, **kwargs):
        return None


class _CaptureMCP:
    """Stand-in for ``FastMCP``: records the decorated tool functions so tests can call them."""

    def __init__(self):
        self.tools = {}

    def tool(self, fn=None, **kwargs):
        def decorate(f):
            self.tools[f.__name__] = f
            return f
        return decorate(fn) if fn is not None else decorate


def _tools(client):
    cap = _CaptureMCP()
    market.register_tools(cap, client)
    assert len(cap.tools) == 19
    return cap.tools


def _run(body, tool_name, client=None, **kwargs):
    with scripted_server((200, json.dumps(body, ensure_ascii=False).encode(), "application/json")) as (base, _srv):
        api = client or TWSEAPIClient(base_url=base, user_agent="test")
        return _tools(api)[tool_name](**kwargs)


# --- registration (EARS wiring: ten tools, twse tags, str-return -> no output schema) ---

def test_register_tools_registers_exactly_nineteen():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    market.register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == {
        "get_top_20_volume_stocks",
        "get_after_hours_trading",
        "get_market_gain_loss_statistics",
        "get_abnormal_accumulated_notice_stocks",
        "get_today_notice_stocks",
        "get_daily_securities_lending_volume",
        # P3e gap-list entries
        "get_financial_program_abnormal_recommendations",
        "get_suspended_day_trading_announcement",
        "get_margin_loan_restrictions_announcement",
        "get_securities_trading_changes",
        # K-section Group A entries (closeout C, KF-C2)
        "get_stocks_no_price_change_first_five_days",
        "get_suspended_day_trading_history",
        "get_cross_market_trading_info",
        "get_odd_lot_trading_quotes",
        "get_suspended_trading_stocks",
        "get_block_trades_monthly",
        "get_block_trades_yearly",
        "get_first_listed_foreign_stocks_daily",
        "get_stock_price_changes",
    }
    assert all(tags == frozenset({"twse"}) for tags in registered.tags.values())
    assert not registered.structured  # every tool returns str -> output_schema None


def test_group_register_tools_wires_market_and_warrants():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    trading.register_tools(registrar, client=_StubClient())
    assert len(registered.tags) == 23  # 19 market + 4 warrants
    assert "get_top_20_volume_stocks" in registered.tags
    assert "get_warrant_basic_info" in registered.tags


# --- get_top_20_volume_stocks (MI_INDEX20) ---

def test_top20_empty_returns_no_data():
    out = _run([], "get_top_20_volume_stocks")
    assert out == MSG_NO_DATA.format(data_type="集中市場每日成交量前二十名證券")


def test_top20_renders_rows_with_signed_change():
    out = _run(_TOP20_ROWS, "get_top_20_volume_stocks")
    assert "集中市場每日成交量前二十名證券 (日期: 1141201)（共 3 筆）:" in out
    assert "1. 台積電 (2330)" in out
    assert "成交量: 50000 | 成交筆數: 8000" in out
    assert "收盤價: 950.00 | 漲跌: +5.50" in out  # Dir "+" prefixes the change
    assert "漲跌: -2.00" in out                     # Dir "-" prefixes the change
    assert "漲跌: 0" in out                         # empty Dir -> bare change
    assert "..." not in out                         # no more-rows footer (all 3 shown)


def test_top20_paginates_with_span_and_more():
    out = _run(_TOP20_ROWS, "get_top_20_volume_stocks", limit=2)
    assert "（共 3 筆，顯示第 1–2 筆）:" in out
    assert "... 還有 1 筆，使用 offset=2 查看更多" in out
    assert "聯發科" not in out


def test_top20_name_filter_keeps_matches():
    out = _run(_TOP20_ROWS, "get_top_20_volume_stocks", name="台積")
    assert "（共 1 筆）:" in out
    assert "台積電" in out
    assert "鴻海" not in out


def test_top20_name_filter_no_match():
    out = _run(_TOP20_ROWS, "get_top_20_volume_stocks", name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="集中市場每日成交量前二十名證券")


def test_top20_offset_past_end_returns_out_of_range():
    out = _run(_TOP20_ROWS, "get_top_20_volume_stocks", offset=5)
    assert out == MSG_OFFSET_OUT_OF_RANGE.format(
        offset=5, data_type="集中市場每日成交量前二十名證券資料", count=3)


# --- get_after_hours_trading (BFT41U) ---

def test_after_hours_empty_returns_no_data():
    out = _run([], "get_after_hours_trading")
    assert out == MSG_NO_DATA.format(data_type="集中市場盤後定價交易")


def test_after_hours_code_detail_with_volume():
    out = _run([_BFT_TRADED, _BFT_NO_TRADE], "get_after_hours_trading", code="2330")
    assert "台積電 (2330) 盤後定價交易資訊：" in out
    assert "成交價: 950.00" in out
    assert "成交量: 1000\n成交金額: 950000\n成交筆數: 50" in out
    assert "委買量: 200" in out
    assert "委賣量: 300" in out


def test_after_hours_code_detail_without_trade():
    out = _run([_BFT_TRADED, _BFT_NO_TRADE], "get_after_hours_trading", code="2317")
    assert "狀態: 無成交" in out
    assert "成交量:" not in out
    assert "委買量" not in out
    assert "委賣量" not in out


def test_after_hours_code_not_found():
    out = _run([_BFT_TRADED], "get_after_hours_trading", code="9999")
    assert out == "查無股票代碼 9999 的盤後定價交易資料。"


def test_after_hours_list_without_trades():
    out = _run([_BFT_NO_TRADE], "get_after_hours_trading")
    assert out == "目前沒有盤後定價交易成交資料。"


def test_after_hours_list_renders_traded_rows_only():
    out = _run([_BFT_TRADED, _BFT_NO_TRADE], "get_after_hours_trading")
    assert "共有 1 筆集中市場盤後定價交易資料：" in out
    assert "- 台積電 (2330)" in out
    assert "成交價: 950.00 | 成交量: 1000 | 成交金額: 950000" in out
    assert "鴻海" not in out  # no-trade row filtered out of the list


# --- get_market_gain_loss_statistics (twtazu_od) ---

def test_gain_loss_empty_returns_no_data():
    out = _run([], "get_market_gain_loss_statistics")
    assert out == MSG_NO_DATA.format(data_type="集中市場漲跌證券數統計表")


def test_gain_loss_renders_all_count_categories():
    out = _run(_GAIN_LOSS_ROWS, "get_market_gain_loss_statistics")
    assert "集中市場漲跌證券數統計表 (共 2 筆):" in out
    assert "【上市】 日期: 1141201" in out
    assert "上漲: 400 家 (漲停: 30)" in out
    assert "下跌: 200 家 (跌停: 10)" in out
    assert "持平: 50 家" in out
    assert "未成交: 20 家" in out
    assert "無比價: 5 家" in out
    assert "【上櫃】 日期: 1141201" in out
    assert "上漲: 300 家 (漲停: 20)" in out


# --- get_abnormal_accumulated_notice_stocks (announcement/notetrans) ---

def test_notetrans_empty_returns_no_data():
    out = _run([], "get_abnormal_accumulated_notice_stocks")
    assert out == MSG_NO_DATA.format(data_type="集中市場公布注意累計次數異常資訊")


def test_notetrans_all_rows_without_code_returns_no_data():
    out = _run([{"Code": "", "Name": "無代號",
                 "RecentlyMetAttentionSecuritiesCriteria": "x"}],
               "get_abnormal_accumulated_notice_stocks")
    assert out == MSG_NO_DATA.format(data_type="集中市場公布注意累計次數異常資訊")


def test_notetrans_drops_codeless_rows_and_renders_criteria():
    out = _run(_NOTE_TRANS_ROWS, "get_abnormal_accumulated_notice_stocks")
    assert "共有 1 筆集中市場公布注意累計次數異常資訊：" in out
    assert "台積電 (2330)" in out
    assert "符合注意標準:  cumulative attention criteria" in out
    assert "無代號" not in out


def test_notetrans_name_filter_no_match():
    out = _run(_NOTE_TRANS_ROWS, "get_abnormal_accumulated_notice_stocks", name="鴻海")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="集中市場公布注意累計次數異常資訊")


# --- get_today_notice_stocks (announcement/notice) ---

def test_notice_empty_returns_no_data():
    out = _run([], "get_today_notice_stocks")
    assert out == MSG_NO_DATA.format(data_type="集中市場當日公布注意股票")


def test_notice_all_rows_without_code_returns_no_data():
    out = _run([{"Code": "", "Name": "dropped"}], "get_today_notice_stocks")
    assert out == MSG_NO_DATA.format(data_type="集中市場當日公布注意股票")


def test_notice_drops_codeless_rows_and_renders_fields():
    out = _run(_NOTICE_ROWS, "get_today_notice_stocks")
    assert "共有 1 筆集中市場當日公布注意股票資料：" in out
    assert "1. 台積電 (2330)" in out
    assert "公布次數: 3 | 日期: 1141201" in out
    assert "收盤價: 950.00 | 本益比: 15.2" in out
    assert "注意事項: attention note" in out
    assert "dropped" not in out


# --- get_daily_securities_lending_volume (/SBL/TWT96U) ---

def test_lending_empty_returns_no_data():
    out = _run([], "get_daily_securities_lending_volume")
    assert out == MSG_NO_DATA.format(data_type="上市上櫃股票當日可借券賣出股數")


def test_lending_renders_both_market_sections():
    out = _run(_LENDING_ROWS, "get_daily_securities_lending_volume")
    assert "共有 3 筆上市上櫃股票當日可借券賣出股數資料：" in out
    assert "【上市股票】（共 2 筆）" in out
    assert "- 股票代號 2330: 可借券賣出股數 1000" in out
    assert "- 股票代號 2317: 可借券賣出股數 2000" in out
    assert "【上櫃股票】（共 1 筆）" in out
    assert "- 股票代號 6488: 可借券賣出股數 500" in out


def test_lending_shared_offset_skips_empty_section():
    # offset=1 skips the first TWSE row; the GREDAI list has only one row, so its page
    # is empty and the whole 上櫃 section is skipped (only one side past its end).
    out = _run(_LENDING_ROWS, "get_daily_securities_lending_volume", limit=1, offset=1)
    assert "2317" in out
    assert "顯示第 2–2 筆" in out
    assert "【上櫃股票】" not in out
    assert "6488" not in out


def test_lending_more_footer_per_section():
    out = _run(_LENDING_ROWS, "get_daily_securities_lending_volume", limit=1, offset=0)
    assert "... 還有 1 筆，使用 offset=1 查看更多" in out


def test_lending_offset_past_both_ends_returns_out_of_range():
    out = _run(_LENDING_ROWS, "get_daily_securities_lending_volume", limit=1, offset=5)
    assert out == MSG_OFFSET_OUT_OF_RANGE.format(
        offset=5, data_type="上市上櫃股票當日可借券賣出股數資料", count=3)


# --- K-section Group A (closeout C, KF-C2): the nine SIMPLE_LIST_TOOLS entries ---
# Representative rows use each endpoint's documented field set (TWSEMCPServer
# tests/contract/tool_field_dependencies.py); expected strings are the verbatim
# port output of bawan.market_data.trading.market.EXTRA_LIST_TOOLS.

_K_FIRST5 = {"Code": "2330", "Name": "台積電", "PriceUnderwritten": "50.00"}
_K_SUSP_HIST = {"Code": "2317", "Name": "鴻海", "StartDate": "1141201"}
_K_CROSS = {"Date": "1141201", "FormosaIndex": "18500.25", "Change": "+125.50", "TradeValue": "3200000000"}
_K_ODD_LOT = {"Code": "2330", "Name": "台積電", "TradePrice": "950.00", "TradeVolume": "10"}
_K_HALTED = {"Code": "2317", "Name": "鴻海", "TradingHaltDate": "1141201", "TradingResumptionDate": "1141202"}
_K_BLOCK_M = {"Month": "11411", "TradeVolume": "1234", "TradeValue": "567890"}
_K_BLOCK_Y = {"Month": "114", "TradeVolume": "99999", "TradeValue": "123456789"}
_K_FOREIGN = {"Code": "2330", "Name": "台積電", "TradeVolume": "500", "TradeValue": "12000"}
_K_PRICE_CHG = {"Code": "2330", "Name": "台積電", "TodayLimitUp": "997.50", "TodayLimitDown": "902.50"}


def test_first_five_no_change_renders_row():
    out = _run([_K_FIRST5], "get_stocks_no_price_change_first_five_days")
    assert out == "共有 1 筆上市個股首五日無漲跌幅資料：\n\n- 台積電 (2330): 承銷價 50.00\n"


def test_first_five_no_change_empty_returns_no_data():
    out = _run([], "get_stocks_no_price_change_first_five_days")
    assert out == MSG_NO_DATA.format(data_type="上市個股首五日無漲跌幅")


def test_first_five_no_change_name_filter_narrows():
    rows = [_K_FIRST5, {"Code": "2317", "Name": "鴻海", "PriceUnderwritten": "30.00"}]
    out = _run(rows, "get_stocks_no_price_change_first_five_days", name="台積")
    assert out == "共有 1 筆上市個股首五日無漲跌幅資料：\n\n- 台積電 (2330): 承銷價 50.00\n"


def test_first_five_no_change_name_filter_no_match():
    out = _run([_K_FIRST5], "get_stocks_no_price_change_first_five_days", name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="上市個股首五日無漲跌幅資料")


def test_suspension_history_renders_row():
    out = _run([_K_SUSP_HIST], "get_suspended_day_trading_history")
    assert out == "共有 1 筆集中市場暫停先賣後買當日沖銷交易歷史資料：\n\n- 鴻海 (2317): 暫停日期 1141201\n"


def test_suspension_history_empty_returns_no_data():
    out = _run([], "get_suspended_day_trading_history")
    assert out == MSG_NO_DATA.format(data_type="集中市場暫停先賣後買當日沖銷交易歷史")


def test_suspension_history_name_filter_narrows():
    rows = [_K_SUSP_HIST, {"Code": "2330", "Name": "台積電", "StartDate": "1141130"}]
    out = _run(rows, "get_suspended_day_trading_history", name="鴻海")
    assert out == "共有 1 筆集中市場暫停先賣後買當日沖銷交易歷史資料：\n\n- 鴻海 (2317): 暫停日期 1141201\n"


def test_suspension_history_name_filter_no_match():
    out = _run([_K_SUSP_HIST], "get_suspended_day_trading_history", name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="集中市場暫停先賣後買當日沖銷交易歷史資料")


def test_cross_market_trading_info_renders_row():
    out = _run([_K_CROSS], "get_cross_market_trading_info")
    assert out == "共有 1 筆每日上市上櫃跨市場成交資訊：\n\n- 1141201: 台灣指數 18500.25 (+125.50) 成交金額 3200000000\n"


def test_cross_market_trading_info_empty_returns_no_data():
    out = _run([], "get_cross_market_trading_info")
    assert out == MSG_NO_DATA.format(data_type="每日上市上櫃跨市場成交資訊")


def test_odd_lot_trading_quotes_renders_row():
    out = _run([_K_ODD_LOT], "get_odd_lot_trading_quotes")
    assert out == "共有 1 筆集中市場零股交易行情單資料：\n\n- 台積電 (2330): 成交價 950.00, 成交量 10\n"


def test_odd_lot_trading_quotes_empty_returns_no_data():
    out = _run([], "get_odd_lot_trading_quotes")
    assert out == MSG_NO_DATA.format(data_type="集中市場零股交易行情單")


def test_odd_lot_trading_quotes_name_filter_narrows():
    rows = [_K_ODD_LOT, {"Code": "2317", "Name": "鴻海", "TradePrice": "180.00", "TradeVolume": "5"}]
    out = _run(rows, "get_odd_lot_trading_quotes", name="台積")
    assert out == "共有 1 筆集中市場零股交易行情單資料：\n\n- 台積電 (2330): 成交價 950.00, 成交量 10\n"


def test_odd_lot_trading_quotes_name_filter_no_match():
    out = _run([_K_ODD_LOT], "get_odd_lot_trading_quotes", name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="集中市場零股交易行情單資料")


def test_suspended_trading_stocks_renders_row():
    out = _run([_K_HALTED], "get_suspended_trading_stocks")
    assert out == "共有 1 筆集中市場暫停交易證券資料：\n\n- 鴻海 (2317): 停止 1141201, 恢復 1141202\n"


def test_suspended_trading_stocks_empty_returns_no_data():
    out = _run([], "get_suspended_trading_stocks")
    assert out == MSG_NO_DATA.format(data_type="集中市場暫停交易證券")


def test_suspended_trading_stocks_name_filter_narrows():
    rows = [_K_HALTED, {"Code": "2330", "Name": "台積電", "TradingHaltDate": "1141130", "TradingResumptionDate": "1141201"}]
    out = _run(rows, "get_suspended_trading_stocks", name="鴻海")
    assert out == "共有 1 筆集中市場暫停交易證券資料：\n\n- 鴻海 (2317): 停止 1141201, 恢復 1141202\n"


def test_suspended_trading_stocks_name_filter_no_match():
    out = _run([_K_HALTED], "get_suspended_trading_stocks", name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="集中市場暫停交易證券資料")


def test_block_trades_monthly_renders_row():
    out = _run([_K_BLOCK_M], "get_block_trades_monthly")
    assert out == "共有 1 筆集中市場鉅額交易月成交量值統計資料：\n\n- 11411: 成交量 1234, 總成交金額 567890\n"


def test_block_trades_monthly_empty_returns_no_data():
    out = _run([], "get_block_trades_monthly")
    assert out == MSG_NO_DATA.format(data_type="集中市場鉅額交易月成交量值統計")


def test_block_trades_yearly_renders_row():
    out = _run([_K_BLOCK_Y], "get_block_trades_yearly")
    assert out == "共有 1 筆集中市場鉅額交易年成交量值統計資料：\n\n- 114: 成交量 99999, 總成交金額 123456789\n"


def test_block_trades_yearly_empty_returns_no_data():
    out = _run([], "get_block_trades_yearly")
    assert out == MSG_NO_DATA.format(data_type="集中市場鉅額交易年成交量值統計")


def test_first_listed_foreign_stocks_daily_renders_row():
    out = _run([_K_FOREIGN], "get_first_listed_foreign_stocks_daily")
    assert out == "共有 1 筆每日第一上市外國股票成交量值資料：\n\n- 台積電 (2330): 成交量 500, 成交金額 12000\n"


def test_first_listed_foreign_stocks_daily_empty_returns_no_data():
    out = _run([], "get_first_listed_foreign_stocks_daily")
    assert out == MSG_NO_DATA.format(data_type="每日第一上市外國股票成交量值")


def test_first_listed_foreign_stocks_daily_name_filter_narrows():
    rows = [_K_FOREIGN, {"Code": "2317", "Name": "鴻海", "TradeVolume": "300", "TradeValue": "8000"}]
    out = _run(rows, "get_first_listed_foreign_stocks_daily", name="台積")
    assert out == "共有 1 筆每日第一上市外國股票成交量值資料：\n\n- 台積電 (2330): 成交量 500, 成交金額 12000\n"


def test_first_listed_foreign_stocks_daily_name_filter_no_match():
    out = _run([_K_FOREIGN], "get_first_listed_foreign_stocks_daily", name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="每日第一上市外國股票成交量值資料")


def test_stock_price_changes_renders_row():
    out = _run([_K_PRICE_CHG], "get_stock_price_changes")
    assert out == "共有 1 筆上市個股股價升降幅度資料：\n\n- 台積電 (2330): 漲停 997.50, 跌停 902.50\n"


def test_stock_price_changes_empty_returns_no_data():
    out = _run([], "get_stock_price_changes")
    assert out == MSG_NO_DATA.format(data_type="上市個股股價升降幅度")


def test_stock_price_changes_name_filter_narrows():
    rows = [_K_PRICE_CHG, {"Code": "2317", "Name": "鴻海", "TodayLimitUp": "185.00", "TodayLimitDown": "175.00"}]
    out = _run(rows, "get_stock_price_changes", name="台積")
    assert out == "共有 1 筆上市個股股價升降幅度資料：\n\n- 台積電 (2330): 漲停 997.50, 跌停 902.50\n"


def test_stock_price_changes_name_filter_no_match():
    out = _run([_K_PRICE_CHG], "get_stock_price_changes", name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="上市個股股價升降幅度資料")


# --- K-section pagination (Limit/Offset → Page), Group A ---

def test_cross_market_trading_info_paginates_with_span_and_more():
    rows = [
        _K_CROSS,
        {"Date": "1141129", "FormosaIndex": "18374.75", "Change": "-50.25", "TradeValue": "2900000000"},
        {"Date": "1141128", "FormosaIndex": "18425.00", "Change": "+25.00", "TradeValue": "3100000000"},
    ]
    out = _run(rows, "get_cross_market_trading_info", limit=2)
    assert out == (
        "共有 3 筆每日上市上櫃跨市場成交資訊：（顯示第 1–2 筆）\n\n"
        "- 1141201: 台灣指數 18500.25 (+125.50) 成交金額 3200000000\n"
        "- 1141129: 台灣指數 18374.75 (-50.25) 成交金額 2900000000\n"
        "\n... 還有 1 筆，使用 offset=2 查看更多"
    )


def test_block_trades_monthly_offset_past_end_returns_out_of_range():
    rows = [_K_BLOCK_M, {"Month": "11410", "TradeVolume": "111", "TradeValue": "222"}]
    out = _run(rows, "get_block_trades_monthly", offset=5)
    assert out == MSG_OFFSET_OUT_OF_RANGE.format(
        offset=5, data_type="集中市場鉅額交易月成交量值統計資料", count=2)
