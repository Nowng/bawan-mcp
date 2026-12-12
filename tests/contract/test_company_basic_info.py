"""Contract tests for the company basic info tools (D2, node ``bawan.marketdata.company-basic-info``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the render path
runs against a scripted local server (``tests.helpers.scripted_server``). Verifies the faithful
port of the nine custom tools of ``TWSEMCPServer/tools/company/basic_info.py`` (the SIMPLE_LIST /
SIMPLE_BASIC_INFO_TOOLS bundles are deferred per the P2a conflict-#1 scope decision).
"""

import json

from fastmcp import FastMCP

from bawan.market_data.company import basic_info
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.factory import MSG_NO_DATA
from bawan.platform.pagination import MSG_NO_MATCHING_DATA
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from tests.helpers import scripted_server

EXPECTED_TOOLS = {
    "get_company_board_insufficient_shares",
    "get_companies_with_independent_directors",
    "get_companies_with_csr_reports_103",
    "get_company_board_insufficient_shares_consecutive",
    "get_company_shareholder_meeting_announcements",
    "get_company_shareholder_meeting_announcements_by_code",
    "get_company_shareholder_meeting_dates",
    "get_companies_with_business_scope_changes",
    "get_company_board_pledged_shares",
}


class _StubClient:
    def fetch_data(self, endpoint, **kwargs):
        return []


class _CaptureRegistrar:
    """Duck-typed ``mcp`` that keeps each decorated tool function under its name."""

    def __init__(self):
        self.tools = {}

    def tool(self, fn):
        self.tools[fn.__name__] = fn
        return fn


def _register(client):
    registrar = _CaptureRegistrar()
    basic_info.register_tools(registrar, client=client)
    return registrar.tools


# --- register_tools wiring ---


def test_register_tools_registers_exactly_nine():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    basic_info.register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == EXPECTED_TOOLS


# --- get_company_board_insufficient_shares ---


def test_board_insufficient_shares_filters_and_renders():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電", "全體董事不足股數": "500", "全體監察人不足股數": ""},
        {"公司代號": "2317", "公司名稱": "鴻海", "全體董事不足股數": "", "全體監察人不足股數": "300"},
        {"公司代號": "2412", "公司名稱": "中華電", "全體董事不足股數": "", "全體監察人不足股數": ""},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_board_insufficient_shares"]()
    assert out == (
        "共有 2 筆董監事持股不足法定成數資料：\n\n"
        "- 台積電 (2330): 董事不足 500 股\n"
        "- 鴻海 (2317): 監察人不足 300 股\n"
    )


def test_board_insufficient_shares_name_filter_no_match():
    # Reference returns MSG_NO_DATA when data is empty; to reach the name
    # filter, serve a row that has NO deficient shares (deficient list empty).
    row = {"公司代號": "2330", "公司名稱": "台積電", "全體董事不足股數": "", "全體監察人不足股數": ""}
    with scripted_server((200, json.dumps([row]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_board_insufficient_shares"](name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="董監事持股不足法定成數資料")


def test_board_insufficient_shares_empty_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_board_insufficient_shares"]()
    assert out == MSG_NO_DATA.format(data_type="董監事持股不足法定成數")


# --- get_companies_with_independent_directors ---


def test_independent_directors_dedupes_and_sorts_by_code():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電"},
        {"公司代號": "2330", "公司名稱": "台積電"},   # duplicate dropped
        {"公司代號": "2317", "公司名稱": "鴻海"},
        {"公司代號": "N/A", "公司名稱": "幽靈公司"},   # placeholder dropped
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_independent_directors"]()
    assert out == (
        "共有 2 家公司具有獨立董監事資料：\n\n"
        "- 鴻海 (2317)\n"
        "- 台積電 (2330)\n"
    )


def test_independent_directors_name_filter_no_match():
    # Serve a real row so the empty-data MSG_NO_DATA branch is not hit;
    # the name filter then drops everything -> MSG_NO_MATCHING_DATA.
    row = {"公司代號": "2330", "公司名稱": "台積電"}
    with scripted_server((200, json.dumps([row]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_independent_directors"](name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="上市公司獨立董監事兼任情形")


def test_independent_directors_empty_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_independent_directors"]()
    assert out == MSG_NO_DATA.format(data_type="上市公司獨立董監事兼任情形")


# --- get_companies_with_csr_reports_103 ---


def test_csr103_dead_source_returns_unavailable_notice():
    # The 103-year CSR endpoint now redirects to a 404 HTML page; json() fails with ValueError.
    html = b"<html><body>maintenance</body></html>"
    with scripted_server((200, html, "text/html")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_csr_reports_103"]()
    assert out == (
        "查無 103 年度 CSR 報告名單：來源端點已由 TWSE 下架（轉址至 404）。\n"
        "建議改查近年永續報告（ESG）相關端點，或至公司官網/公告查詢。"
    )


def test_csr103_valid_rows_render():
    body = json.dumps([{"公司代號": "2330", "公司名稱": "台積電", "其他欄位": "N/A"}]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_csr_reports_103"]()
    assert out == "共有 1 筆103年度需編製CSR報告書公司：\n\n- 台積電 (2330)\n"


# --- get_company_board_insufficient_shares_consecutive ---


def test_consecutive_months_lists_nonempty_fields():
    body = json.dumps([
        {"公司名稱": "樣板", "連續不足達3個月": "2330,2317", "連續不足達4個月": ""}
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_board_insufficient_shares_consecutive"]()
    assert out == (
        "董監事持股不足法定成數連續達 3 個月以上的公司：\n\n"
        "連續不足達3個月: 2330,2317\n"
    )


def test_consecutive_empty_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_board_insufficient_shares_consecutive"]()
    assert out == MSG_NO_DATA.format(data_type="")


# --- get_company_shareholder_meeting_announcements ---


def test_announcements_render_name_header_and_meaningful_fields():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電",
         "股東常(臨時)會日期-日期": "1150613",
         "股東常(臨時)會日期-常或臨時": "常",
         "出表日期": "1150101"}
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_shareholder_meeting_announcements"]()
    assert out == (
        "共有 1 筆上市公司股東會公告資料：\n\n"
        "【台積電 (2330)】\n"
        "   股東常(臨時)會日期-日期: 1150613\n"
        "   股東常(臨時)會日期-常或臨時: 常\n"
        "\n"
    )


def test_announcements_only_invalid_rows_returns_message():
    body = json.dumps([
        {"公司代號": "N/A", "公司名稱": "N/A",
         "股東常(臨時)會日期-日期": "", "股東常(臨時)會日期-常或臨時": ""}
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_shareholder_meeting_announcements"]()
    assert out == "查無有效的股東會公告資料。"


# --- get_company_shareholder_meeting_announcements_by_code ---


def test_announcements_by_code_match():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電",
         "股東常(臨時)會日期-日期": "1150613",
         "股東常(臨時)會日期-常或臨時": "常",
         "出表日期": "1150101"}
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_shareholder_meeting_announcements_by_code"](code="2330")
    assert out == (
        "台積電 (2330) 股東會公告資訊：\n\n"
        "股東常(臨時)會日期-日期: 1150613\n"
        "股東常(臨時)會日期-常或臨時: 常"
    )


def test_announcements_by_code_missing():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_shareholder_meeting_announcements_by_code"](code="9999")
    assert out == "查無股票代碼 9999 的股東會公告資料。"


# --- get_company_shareholder_meeting_dates ---


def test_meeting_dates_render():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電",
         "開會日期": "1150613", "開會地點": "台北市",
         "是否採電子投票": "是", "股東常(臨時)會": "股東常會"}
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_shareholder_meeting_dates"]()
    assert "- 台積電 (2330): 股東常會 - 1150613 at 台北市, 電子投票: 是\n" in out


# --- get_companies_with_business_scope_changes ---


def test_business_scope_truncates_long_description():
    long_desc = "長" * 120
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電", "年度": "114", "季別": "3",
         "營業範圍重大變更說明": long_desc}
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_companies_with_business_scope_changes"]()
    assert f"- 台積電 (2330): 114Q3\n  變更說明: {long_desc[:100]}...\n" in out


# --- get_company_board_pledged_shares ---


def test_pledged_shares_renders_only_nonempty_rows():
    body = json.dumps([
        {"百分比": "10-20", "公司名稱": "台積電,鴻海"},
        {"百分比": "20-30", "公司名稱": ""},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_board_pledged_shares"]()
    assert out == (
        "董監事質權設定占實際持有股數資料：\n\n"
        "質權比例 10-20%：\n"
        "台積電,鴻海\n"
        "\n"
    )


def test_pledged_shares_empty_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        tools = _register(client)
        out = tools["get_company_board_pledged_shares"]()
    assert out == MSG_NO_DATA.format(data_type="")