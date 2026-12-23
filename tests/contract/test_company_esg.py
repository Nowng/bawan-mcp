"""Contract tests for the company ESG tools (D2, node ``bawan.marketdata.company-esg``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the render path
runs against a scripted local server (``tests.helpers.scripted_server``). Verifies the faithful
port of the three custom tools of ``TWSEMCPServer/tools/company/esg.py``, plus the P3e
gap-list entry get_company_governance_info from the SIMPLE_ESG_TOOLS bundle, plus the KF-D
batch (node ``bawan.marketdata.company-esg-remainder-batch``): the remaining 19
SIMPLE_ESG_TOOLS entries deferred by the P2a conflict-#1 scope decision.
"""

import json

import pytest
from fastmcp import FastMCP

from bawan.market_data.company import esg
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.factory import create_company_tool
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from tests.helpers import scripted_server

LOSS_FIELD = "因與反競爭行為條例相關的法律訴訟而造成的金錢損失總額(仟元)"

EXPECTED_TOOLS = {
    "get_companies_with_anticompetitive_losses",
    "get_companies_with_inclusive_finance_data",
    "get_companies_with_refineries_in_populated_areas",
    # P3e gap-list entry
    "get_company_governance_info",
    # KF-D batch: the 19 remaining SIMPLE_ESG_TOOLS entries (ref bundle order)
    "get_company_climate_management",
    "get_company_risk_management",
    "get_company_supply_chain_management",
    "get_company_info_security",
    "get_company_anticompetitive_litigation",
    "get_company_inclusive_finance",
    "get_company_community_relations",
    "get_company_ownership_and_control",
    "get_company_product_quality_safety",
    "get_company_food_safety",
    "get_company_product_lifecycle",
    "get_company_fuel_management",
    "get_company_investor_communications",
    "get_company_board_info",
    "get_company_human_development",
    "get_company_waste_management",
    "get_company_water_management",
    "get_company_energy_management",
    "get_company_greenhouse_gas_emissions",
}


class _StubClient:
    def fetch_data(self, endpoint, **kwargs):
        return []


class _CaptureRegistrar:
    """Duck-typed ``mcp`` that keeps each decorated tool function under its name."""

    def __init__(self):
        self.tools = {}

    def tool(self, fn=None, **kwargs):
        # P3e: factory-created spec-table tools register via ``mcp.tool(name=..., description=...)``
        # (platform/factory.py:92,125) — accept the decorator form like tests/contract/
        # test_trading_market.py::_CaptureMCP does.
        def decorate(f):
            self.tools[f.__name__] = f
            return f
        return decorate(fn) if fn is not None else decorate


# --- register_tools wiring ---


def test_register_tools_registers_exactly_twenty_three():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    esg.register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == EXPECTED_TOOLS


def _register(client):
    registrar = _CaptureRegistrar()
    esg.register_tools(registrar, client=client)
    return registrar.tools


# --- get_companies_with_anticompetitive_losses ---


def test_anticompetitive_losses_excludes_zero_and_na():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電", LOSS_FIELD: "1000", "報告年度": "113"},
        {"公司代號": "2317", "公司名稱": "鴻海", LOSS_FIELD: "0", "報告年度": "113"},
        {"公司代號": "2412", "公司名稱": "中華電", LOSS_FIELD: "N/A", "報告年度": "113"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_anticompetitive_losses"]()
    assert out == (
        "共有 1 家公司報告反競爭行為法律訴訟的金錢損失：\n\n"
        "- 台積電 (2330): 1000 千元 (報告年度: 113)\n"
    )


def test_anticompetitive_losses_empty_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_anticompetitive_losses"]()
    assert out == "目前沒有公司報告反競爭行為法律訴訟的金錢損失。"


# --- get_companies_with_inclusive_finance_data ---


def test_inclusive_finance_filters_and_renders():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電",
         "對促進小型企業及社區發展的貸放件數(件)": "5",
         "對促進小型企業及社區發展的貸放餘額(仟元)": "50000",
         "對缺少銀行服務之弱勢族群提供金融教育之參與人數(人)": "120",
         "報告年度": "113"},
        {"公司代號": "2317", "公司名稱": "鴻海",
         "對促進小型企業及社區發展的貸放件數(件)": "0",
         "對促進小型企業及社區發展的貸放餘額(仟元)": "N/A",
         "對缺少銀行服務之弱勢族群提供金融教育之參與人數(人)": "",
         "報告年度": "113"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_inclusive_finance_data"]()
    assert out == (
        "共有 1 家公司報告普惠金融相關數據：\n\n"
        "- 台積電 (2330) [報告年度: 113]\n"
        "  貸放件數: 5 件\n"
        "  貸放餘額: 50000 千元\n"
        "  金融教育參與人數: 120 人\n\n"
    )


def test_inclusive_finance_empty_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_inclusive_finance_data"]()
    assert out == "目前沒有公司報告普惠金融相關數據。"


# --- get_companies_with_refineries_in_populated_areas ---


def test_refineries_filters_and_renders():
    body = json.dumps([
        {"公司代號": "1301", "公司名稱": "台塑", "在人口密集地區的煉油廠數量(座)": "2", "報告年度": "113"},
        {"公司代號": "1303", "公司名稱": "亞灣", "在人口密集地區的煉油廠數量(座)": "0", "報告年度": "113"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_refineries_in_populated_areas"]()
    assert out == (
        "共有 1 家公司報告在人口密集地區設有煉油廠：\n\n"
        "- 台塑 (1301): 2 座 (報告年度: 113)\n"
    )


def test_refineries_empty_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_refineries_in_populated_areas"]()
    assert out == "目前沒有公司報告在人口密集地區設有煉油廠。"


# --- P3e: get_company_governance_info (spec-table, factory) ---


def test_company_governance_info_renders_properties():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電", "董事會結構": "設置審計委員會"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in esg.P3E_COMPANY_TOOLS if s.name == "get_company_governance_info")
        out = create_company_tool(FastMCP("t"), spec, client=client)("2330")
    assert "公司名稱: 台積電" in out
    assert "董事會結構: 設置審計委員會" in out


# --- KF-D: the 19-entry EXTRA_COMPANY_TOOLS batch (SIMPLE_ESG_TOOLS port) ---


def test_extra_company_tools_bundle_shape():
    """19 verbatim entries: the SIMPLE_ESG_TOOLS bundle minus the P3e governance entry."""
    assert len(esg.EXTRA_COMPANY_TOOLS) == 19
    assert {s.name for s in esg.EXTRA_COMPANY_TOOLS} == (
        EXPECTED_TOOLS - {"get_company_governance_info",
                          "get_companies_with_anticompetitive_losses",
                          "get_companies_with_inclusive_finance_data",
                          "get_companies_with_refineries_in_populated_areas"}
    )
    assert all(s.endpoint.startswith("/opendata/t187ap46_L_") for s in esg.EXTRA_COMPANY_TOOLS)


def test_extra_company_tool_renders_properties():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電", "專案名稱": "溫室氣體盤查"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in esg.EXTRA_COMPANY_TOOLS
                    if s.name == "get_company_greenhouse_gas_emissions")
        out = create_company_tool(FastMCP("t"), spec, client=client)("2330")
    assert "公司名稱: 台積電" in out
    assert "專案名稱: 溫室氣體盤查" in out


# --- KF-D behaviour tests: the 19 EXTRA_COMPANY_TOOLS entries (spec-table) ---
#
# Canned rows use each endpoint's LIVE field names, probed from
# https://openapi.twse.com.tw/v1/opendata/t187ap46_L_* on 2026-12-16; for
# L_15/L_17/L_20 the fields come from tests/integration/field_dependencies.py.
# Two live field names carry a trailing space (e.g. "有害廢棄物量-數據(公噸) ");
# canned names here normalize that away — the tool renders keys generically, so
# the test asserts the renderer + code-filter wiring, not the API's whitespace.

_KD_TABLE = [
    ("get_company_climate_management", "極端氣候事件及轉型行動對財務之影響", "無重大影響"),
    ("get_company_risk_management", "重大事件之風險管理政策", "每年審視"),
    ("get_company_supply_chain_management", "對供應商進行稽核之家數(家)", "10"),
    ("get_company_info_security", "資訊外洩事件數量", "0"),
    ("get_company_anticompetitive_litigation", LOSS_FIELD, "0"),
    ("get_company_inclusive_finance", "對促進小型企業及社區發展的貸放件數(件)", "5"),
    ("get_company_community_relations", "在人口密集地區的煉油廠數量(座)", "0"),
    ("get_company_ownership_and_control", "前10大股東持股情形", "政府、法人、個人"),
    ("get_company_product_quality_safety", "售出產品重量(公噸(t))", "1000"),
    ("get_company_food_safety",
     "違反有關產品與服務之健康與安全法規及未遵循產品與服務之資訊與標示法規之事件類別與次數", "0"),
    ("get_company_product_lifecycle", "產品生命週期管理之揭露：含報廢產品及電子廢棄物之再循環之百分比", "80"),
    ("get_company_fuel_management", "消耗燃料總量(十億焦耳(GJ))", "12345"),
    ("get_company_investor_communications", "公司年度召開法說會次數(次)", "4"),
    ("get_company_board_info", "董事席次(含獨立董事)(席)", "12"),
    ("get_company_human_development", "員工福利平均數(仟元/人)", "100"),
    ("get_company_waste_management", "有害廢棄物量-數據(公噸)", "50"),
    ("get_company_water_management", "用水量(公噸)", "5000000"),
    ("get_company_energy_management", "使用率(再生能源/總能源)", "0.05"),
    ("get_company_greenhouse_gas_emissions", "範疇一排放量(噸CO2e)", "1000000"),
]


def _kd_canned_row(domain_field: str, domain_value: str) -> dict:
    return {"出表日期": "1151216", "報告年度": "114", "公司代號": "2330", "公司名稱": "台積電",
            domain_field: domain_value}


@pytest.mark.parametrize("tool_name,domain_field,domain_value", _KD_TABLE,
                         ids=[row[0] for row in _KD_TABLE])
def test_extra_company_tool_renders_live_schema_fields(tool_name, domain_field, domain_value):
    rows = [_kd_canned_row(domain_field, domain_value),
            {"公司代號": "2317", "公司名稱": "鴻海"}]
    body = json.dumps(rows, ensure_ascii=False).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in esg.EXTRA_COMPANY_TOOLS if s.name == tool_name)
        out = create_company_tool(FastMCP("t"), spec, client=client)("2330")
    assert f"{domain_field}: {domain_value}" in out
    assert "公司名稱: 台積電" in out
    assert "鴻海" not in out  # fetch_company_data filters to the queried code


@pytest.mark.parametrize("tool_name", [row[0] for row in _KD_TABLE])
def test_extra_company_tool_empty_message(tool_name):
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in esg.EXTRA_COMPANY_TOOLS if s.name == tool_name)
        out = create_company_tool(FastMCP("t"), spec, client=client)("2330")
    assert out == "查無公司代號 2330的資料"
