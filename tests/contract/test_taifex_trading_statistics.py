"""Contract tests for the TAIFEX trading-statistics tools (bawan.derivatives.taifex.trading_statistics).

Pins the reference behaviour of TWSEMCPServer/tools/taifex/trading_statistics.py: the openapi
URLs, the TAIFEX headers, the exact rendered strings, and the 查無 / filter messages.
"""

import asyncio

from fastmcp import FastMCP

from bawan.derivatives.taifex import trading_statistics
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.taifex.helpers import TAIFEX_HEADERS

TOOL_NAMES = {"get_annual_trading_volume", "get_monthly_trading_statistics"}

_ANNUAL_URL = "https://openapi.taifex.com.tw/v1/AnnualTradingVolume"
_MONTHLY_FUT_URL = "https://openapi.taifex.com.tw/v1/MonthlyTradingStatisticsFutures"
_MONTHLY_OPT_URL = "https://openapi.taifex.com.tw/v1/MonthlyTradingStatisticsOptions"


class _StubClient:
    """Records fetch_json calls; replies from a queue of canned bodies."""

    def __init__(self, *bodies):
        self._bodies = list(bodies)
        self.calls = []

    def fetch_json(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return self._bodies.pop(0)


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"taifex"}), registered=registered)
    trading_statistics.register_tools(registrar, client=client)
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


def test_registers_both_tools_with_the_taifex_tag():
    _, registered = _register(_StubClient())
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"taifex"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- annual trading volume ---


def test_annual_requests_the_openapi_url_with_taifex_headers():
    client = _StubClient([])
    mcp, _ = _register(client)
    _fn(mcp, "get_annual_trading_volume")()
    assert client.calls == [(_ANNUAL_URL, {"headers": TAIFEX_HEADERS})]


def test_annual_renders_year_code_name_and_volumes():
    row = {"YYYY": "113", "Contract": "TX", "ContractName": "臺股期貨",
           "Volume": "123456", "NumberOfTradingDays": "245", "AvgDailyTradingVolume": "504"}
    mcp, _ = _register(_StubClient([row]))
    assert _fn(mcp, "get_annual_trading_volume")() == (
        "【各期貨商品年成交量統計】（共 1 筆）\n"
        "\n"
        "[113] TX（臺股期貨）\n"
        "  年成交量:123456  交易日數:245  平均日成交量:504"
    )


def test_annual_empty_and_non_list_replies_share_one_message():
    for body in ([], {"unexpected": "shape"}, None):
        mcp, _ = _register(_StubClient(body))
        assert _fn(mcp, "get_annual_trading_volume")() == "查無年成交量統計資料"


def test_annual_contract_filter_is_case_insensitive_and_lists_codes_when_unknown():
    rows = [
        {"YYYY": "113", "Contract": "TX", "ContractName": "臺股期貨",
         "Volume": "1", "NumberOfTradingDays": "2", "AvgDailyTradingVolume": "1"},
        {"YYYY": "113", "Contract": "MTX", "ContractName": "小型臺指期貨",
         "Volume": "3", "NumberOfTradingDays": "2", "AvgDailyTradingVolume": "2"},
    ]
    mcp, _ = _register(_StubClient(rows, rows))
    out = _fn(mcp, "get_annual_trading_volume")(contract="tx")
    assert "（共 1 筆）" in out and "[113] TX（" in out and "MTX" not in out
    assert _fn(mcp, "get_annual_trading_volume")(contract="zzz") == (
        "查無契約 ZZZ。可用代碼：MTX, TX"
    )


# --- monthly trading statistics ---


def test_monthly_futures_requests_its_url():
    client = _StubClient([])
    mcp, _ = _register(client)
    _fn(mcp, "get_monthly_trading_statistics")()
    assert client.calls == [(_MONTHLY_FUT_URL, {"headers": TAIFEX_HEADERS})]


def test_monthly_options_requests_its_url():
    client = _StubClient([])
    mcp, _ = _register(client)
    _fn(mcp, "get_monthly_trading_statistics")(market="options")
    assert client.calls == [(_MONTHLY_OPT_URL, {"headers": TAIFEX_HEADERS})]


def test_monthly_empty_replies_name_their_market():
    for body in ([], {"unexpected": "shape"}):
        mcp, _ = _register(_StubClient(body))
        assert _fn(mcp, "get_monthly_trading_statistics")() == "查無期貨月統計資料"
        mcp, _ = _register(_StubClient(body))
        assert _fn(mcp, "get_monthly_trading_statistics")(market="options") == "查無選擇權月統計資料"


def test_monthly_renders_the_trader_breakdown():
    row = {
        "YYYYMM": "11301",
        "ContactName": "股價指數類",
        "TotalVolume": "1000",
        "MonthEndOpenInterest": "2000",
        "Brokers-Individual(Buy)": "10",
        "Brokers-Individual(Sell)": "20",
        "ProprietaryTraders(Buy)": "30",
        "ProprietaryTraders(Sell)": "40",
        "Brokers-InstutionalInvestors-SecuritiesInvestmentTrust(Buy)": "50",
        "Brokers-InstutionalInvestors-SecuritiesInvestmentTrust(Sell)": "60",
        "Brokers-InstutionalInvestors-Foreign&MainlandAreaInstitutionalInvestors(Buy)": "70",
        "Brokers-InstutionalInvestors-Foreign&MainlandAreaInstitutionalInvestors(Sell)": "80",
        "Brokers-InstutionalInvestors-SecuritiesDealers(Buy)": "90",
        "Brokers-InstutionalInvestors-SecuritiesDealers(Sell)": "100",
    }
    mcp, _ = _register(_StubClient([row]))
    assert _fn(mcp, "get_monthly_trading_statistics")() == (
        "【期貨市場月統計】（共 1 筆）\n"
        "\n"
        "▶ [11301] 股價指數類  總成交量:1000  月底未平倉:2000\n"
        "  散戶: 買 10 / 賣 20\n"
        "  自營商: 買 30 / 賣 40\n"
        "  投信: 買 50 / 賣 60\n"
        "  外資: 買 70 / 賣 80\n"
        "  期貨自營商: 買 90 / 賣 100"
    )


def test_monthly_missing_fields_fall_back_to_placeholders():
    mcp, _ = _register(_StubClient([{}]))
    out = _fn(mcp, "get_monthly_trading_statistics")()
    assert "▶ [?] ?  總成交量:-  月底未平倉:-" in out
    assert "  散戶: 買 - / 賣 -" in out
    assert "  期貨自營商: 買 - / 賣 -" in out
