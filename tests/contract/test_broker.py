"""Contract tests for the broker tools (KF-D batch, node ``bawan.marketdata.broker-tools-batch``).

Offline: no MCP server process, no live API. The nine ``BROKER_TOOLS`` ListToolSpecs are a
verbatim port of ``TWSEMCPServer/tools/broker.py:9-70``; registration is inspected through a
capturing stand-in for ``FastMCP``, and the render path runs against a scripted local server
(``tests.helpers.scripted_server``). Field names in the canned rows are taken from each entry's
own formatter, so the tests pin the reference rendering exactly.
"""

import json

import pytest
from fastmcp import FastMCP

from bawan.market_data.market import broker
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.factory import MSG_NO_DATA
from bawan.platform.pagination import MSG_NO_MATCHING_DATA, MSG_OFFSET_OUT_OF_RANGE
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from tests.helpers import scripted_server

EXPECTED_TOOLS = frozenset({
    "get_broker_service_personnel",
    "get_broker_monthly_statements",
    "get_broker_income_expenditure",
    "get_broker_basic_info",
    "get_broker_electronic_trading_statistics",
    "get_broker_gender_statistics",
    "get_broker_branch_info",
    "get_brokers_offering_regular_investment",
    "get_broker_headquarters_info",
})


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
    broker.register_tools(cap, client)
    assert len(cap.tools) == 9
    assert set(cap.tools) == EXPECTED_TOOLS
    return cap.tools


def _run(body, tool_name, client=None, **kwargs):
    with scripted_server((200, json.dumps(body, ensure_ascii=False).encode(), "application/json")) as (base, _srv):
        api = client or TWSEAPIClient(base_url=base, user_agent="test")
        return _tools(api)[tool_name](**kwargs)


# --- registration (wiring: nine tools under the KF-D batch node) ---

def test_register_tools_registers_exactly_nine():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse", "tpex"}), registered=registered)
    broker.register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == EXPECTED_TOOLS


# --- render: one canned-row test per entry, pinning the reference formatter output ---

def test_service_personnel_renders_position_totals():
    rows = [
        {"職位": "業務員", "合計": 120, "受託買賣": 100, "自行買賣": 20},
        {"職位": "分析師", "合計": 30, "受託買賣": 10, "自行買賣": 20},
    ]
    out = _run(rows, "get_broker_service_personnel")
    assert "共有 2 筆券商業務別人員數資料：" in out
    assert "- 業務員: 總人數 120 (受託買賣 100, 自行買賣 20)" in out
    assert "- 分析師: 總人數 30 (受託買賣 10, 自行買賣 20)" in out


def test_monthly_statements_renders_account_rows():
    rows = [
        {"券商名稱": "遠智證券", "券商代號": "0068", "出表日期": "1151130",
         "會計科目名稱": "現金", "借方餘額": 123},
    ]
    out = _run(rows, "get_broker_monthly_statements")
    assert "共有 1 筆券商每月月計表資料：" in out
    assert "- 遠智證券 (0068) [1151130] 現金: 123" in out


def test_income_expenditure_renders_monthly_amount():
    rows = [
        {"券商名稱": "遠智證券", "券商代號": "0068", "出表日期": "1151130",
         "會計科目名稱": "現金", "本月金額": 456},
    ]
    out = _run(rows, "get_broker_income_expenditure")
    assert "共有 1 筆券商收支概況表資料：" in out
    assert "- 遠智證券 (0068) [1151130] 現金: 456" in out


def test_basic_info_renders_simple_formatter():
    rows = [
        {"券商(證券IB)簡稱": "元大", "證券代號": "0078", "設立日期": "0790628"},
    ]
    out = _run(rows, "get_broker_basic_info")
    assert "共有 1 筆證券商基本資料：" in out
    assert "- 元大 (0078): 設立日期 0790628" in out


def test_electronic_trading_statistics_renders_month_counts():
    rows = [
        {"出表日期": "1151201", "成交月份": "11511", "公司總成交筆數": 5000, "成交筆數": 3000},
    ]
    out = _run(rows, "get_broker_electronic_trading_statistics")
    assert "共有 1 筆電子式交易統計資訊：" in out
    assert "- [1151201] 月份 11511: 總成交筆數 5000, 電子式成交筆數 3000" in out


def test_gender_statistics_renders_male_female_counts():
    rows = [
        {"證券商代號": "0078", "男性員工人數": 300, "女性員工人數": 200, "總人數": 500},
    ]
    out = _run(rows, "get_broker_gender_statistics")
    assert "共有 1 筆證券商營業員男女人數統計資料：" in out
    assert "- 券商代號 0078: 男 300 人, 女 200 人, 總計 500 人" in out


def test_branch_info_renders_address_phone():
    rows = [
        {"證券商名稱": "富邦證券", "證券商代號": "0085", "地址": "台北市重慶南路一段1號", "電話": "02-23116688"},
    ]
    out = _run(rows, "get_broker_branch_info")
    assert "共有 1 筆證券商分公司基本資料：" in out
    assert "- 富邦證券 (0085): 台北市重慶南路一段1號, 電話 02-23116688" in out


def test_regular_investment_renders_start_dates():
    rows = [
        {"Name": "元大证券", "SecuritiesFirmCode": "0078",
         "BrokerageBusinessStartingDate": "2023-01-01", "WealthManagementBusinessStartingDate": "2023-06-01"},
    ]
    out = _run(rows, "get_brokers_offering_regular_investment")
    assert "共有 1 筆開辦定期定額業務證券商：" in out
    assert ("- 元大证券 (0078): 經紀業務 2023-01-01, 財富管理 2023-06-01" in out)


def test_headquarters_info_renders_registration_fields():
    rows = [
        {"Name": "元大證券", "Code": "0078", "EstablishmentDate": "1990-06-28",
         "Address": "台北市忠孝東路一段12號", "Telephone": "02-25630120"},
    ]
    out = _run(rows, "get_broker_headquarters_info")
    assert "共有 1 筆證券商總公司基本資料：" in out
    assert "- 元大證券 (0078): 設立 1990-06-28, 地址 台北市忠孝東路一段12號, 電話 02-25630120" in out


# --- empty: every entry's empty_data_type noun via MSG_NO_DATA ---

@pytest.mark.parametrize(("tool_name", "empty_data_type"), [
    ("get_broker_service_personnel", "券商業務別人員數"),
    ("get_broker_monthly_statements", "券商每月月計表"),
    ("get_broker_income_expenditure", "券商收支概況表"),
    ("get_broker_basic_info", "證券商基本"),
    ("get_broker_electronic_trading_statistics", "電子式交易統計"),
    ("get_broker_gender_statistics", "證券商營業員男女人數統計"),
    ("get_broker_branch_info", "證券商分公司基本"),
    ("get_brokers_offering_regular_investment", "開辦定期定額業務證券商名單"),
    ("get_broker_headquarters_info", "證券商總公司基本"),
])
def test_empty_rows_return_no_data_message(tool_name, empty_data_type):
    out = _run([], tool_name)
    assert out == MSG_NO_DATA.format(data_type=empty_data_type)


# --- name filter: the six entries with filter_field narrow and no-match ---

def test_monthly_statements_name_filter_keeps_matches():
    rows = [
        {"券商名稱": "遠智證券", "券商代號": "0068", "出表日期": "1151130",
         "會計科目名稱": "現金", "借方餘額": 123},
        {"券商名稱": "測試證券", "券商代號": "9999", "出表日期": "1151130",
         "會計科目名稱": "現金", "借方餘額": 456},
    ]
    out = _run(rows, "get_broker_monthly_statements", name="遠智")
    assert "共有 1 筆券商每月月計表資料：" in out
    assert "遠智證券" in out
    assert "測試證券" not in out


def test_monthly_statements_name_filter_no_match():
    rows = [
        {"券商名稱": "遠智證券", "券商代號": "0068", "出表日期": "1151130",
         "會計科目名稱": "現金", "借方餘額": 123},
    ]
    out = _run(rows, "get_broker_monthly_statements", name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="券商每月月計表資料")


def test_income_expenditure_name_filter_no_match():
    rows = [
        {"券商名稱": "遠智證券", "券商代號": "0068", "出表日期": "1151130",
         "會計科目名稱": "現金", "本月金額": 456},
    ]
    out = _run(rows, "get_broker_income_expenditure", name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="券商收支概況表資料")


def test_basic_info_name_filter_keeps_matches():
    rows = [
        {"券商(證券IB)簡稱": "元大", "證券代號": "0078", "設立日期": "0790628"},
        {"券商(證券IB)簡稱": "富邦", "證券代號": "0085", "設立日期": "0820317"},
    ]
    out = _run(rows, "get_broker_basic_info", name="元大")
    assert "共有 1 筆證券商基本資料：" in out
    assert "元大" in out
    assert "富邦" not in out


def test_branch_info_name_filter_keeps_matches():
    rows = [
        {"證券商名稱": "富邦證券", "證券商代號": "0085", "地址": "台北市重慶南路一段1號", "電話": "02-23116688"},
        {"證券商名稱": "元大證券", "證券商代號": "0078", "地址": "台北市忠孝東路一段12號", "電話": "02-25630120"},
    ]
    out = _run(rows, "get_broker_branch_info", name="富邦")
    assert "共有 1 筆證券商分公司基本資料：" in out
    assert "富邦證券" in out
    assert "元大證券" not in out


def test_regular_investment_name_filter_no_match():
    rows = [
        {"Name": "元大证券", "SecuritiesFirmCode": "0078",
         "BrokerageBusinessStartingDate": "2023-01-01", "WealthManagementBusinessStartingDate": "2023-06-01"},
    ]
    out = _run(rows, "get_brokers_offering_regular_investment", name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="開辦定期定額業務證券商")


def test_headquarters_info_name_filter_keeps_matches():
    rows = [
        {"Name": "元大證券", "Code": "0078", "EstablishmentDate": "1990-06-28",
         "Address": "台北市忠孝東路一段12號", "Telephone": "02-25630120"},
        {"Name": "富邦證券", "Code": "0085", "EstablishmentDate": "1993-03-17",
         "Address": "台北市重慶南路一段1號", "Telephone": "02-23116688"},
    ]
    out = _run(rows, "get_broker_headquarters_info", name="元大")
    assert "共有 1 筆證券商總公司基本資料：" in out
    assert "元大證券" in out
    assert "富邦證券" not in out


# --- pagination: span + more-rows footer, offset window, out-of-range ---

def test_monthly_statements_paginates_with_span_and_more():
    rows = [
        {"券商名稱": f"券商{i}", "券商代號": f"000{i}", "出表日期": "1151130",
         "會計科目名稱": "現金", "借方餘額": i} for i in range(3)
    ]
    out = _run(rows, "get_broker_monthly_statements", limit=2)
    assert "共有 3 筆券商每月月計表資料：（顯示第 1–2 筆）" in out
    assert "... 還有 1 筆，使用 offset=2 查看更多" in out
    assert "券商2" not in out


def test_monthly_statements_offset_window_shows_last_row():
    rows = [
        {"券商名稱": f"券商{i}", "券商代號": f"000{i}", "出表日期": "1151130",
         "會計科目名稱": "現金", "借方餘額": i} for i in range(3)
    ]
    out = _run(rows, "get_broker_monthly_statements", limit=2, offset=2)
    assert "共有 3 筆券商每月月計表資料：（顯示第 3–3 筆）" in out
    assert "券商2" in out
    assert "券商0" not in out


def test_monthly_statements_offset_past_end_returns_out_of_range():
    rows = [
        {"券商名稱": f"券商{i}", "券商代號": f"000{i}", "出表日期": "1151130",
         "會計科目名稱": "現金", "借方餘額": i} for i in range(3)
    ]
    out = _run(rows, "get_broker_monthly_statements", offset=5)
    assert out == MSG_OFFSET_OUT_OF_RANGE.format(offset=5, data_type="券商每月月計表資料", count=3)
