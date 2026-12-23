"""Contract tests for the company basic info tools (D2, node ``bawan.marketdata.company-basic-info``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the render path
runs against a scripted local server (``tests.helpers.scripted_server``). Verifies the faithful
port of the nine custom tools of ``TWSEMCPServer/tools/company/basic_info.py``, plus the three
P3e gap-list entries (get_market_disposal_stocks, get_company_profile,
get_company_eps_statistics) and, in closeout C (KF-C3), the six K-section Group B entries — all
ported from the file's SIMPLE_LIST_TOOLS factory bundle into the new ``EXTRA_LIST_TOOLS``
container. In closeout D (KF-E), the eleven remaining SIMPLE_BASIC_INFO_TOOLS entries (the
bundle minus the two P3e entries) are ported verbatim into the new ``EXTRA_COMPANY_TOOLS``
container.
"""

import json

import pytest
from fastmcp import FastMCP

from bawan.market_data.company import basic_info
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.factory import (
    MSG_NO_DATA,
    MSG_NO_DATA_FOR_CODE,
    create_company_tool,
    create_list_tool,
)
from bawan.platform.pagination import MSG_NO_MATCHING_DATA, MSG_OFFSET_OUT_OF_RANGE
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
    # P3e gap-list entries
    "get_market_disposal_stocks",
    "get_company_profile",
    "get_company_eps_statistics",
    # K-section Group B entries (closeout C, KF-C3)
    "get_companies_with_ownership_changes",
    "get_companies_ownership_changes_business_scope",
    "get_companies_ownership_changes_business_scope_trading",
    "get_company_ceo_dual_role",
    "get_companies_cumulative_voting",
    "get_company_shareholder_proposal_exercise",
    # K-section remainder (KF-E): the eleven EXTRA_COMPANY_TOOLS entries
    "get_company_major_shareholders",
    "get_company_daily_insider_trades_preannounced",
    "get_company_daily_insider_trades_untransferred",
    "get_company_sec_regulatory_penalties",
    "get_company_director_compensation",
    "get_company_supervisor_compensation",
    "get_company_consolidated_director_compensation",
    "get_company_consolidated_supervisor_compensation",
    "get_company_information_disclosure_violations",
    "get_public_company_profile",
    "get_company_governance_regulations",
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


def _register(client):
    registrar = _CaptureRegistrar()
    basic_info.register_tools(registrar, client=client)
    return registrar.tools


# --- register_tools wiring ---


def test_register_tools_registers_exactly_twenty_nine():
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


# --- P3e: get_market_disposal_stocks (spec-table, factory) ---


def test_market_disposal_stocks_renders_rows():
    body = json.dumps([
        {"Code": "2330", "Name": "台積電", "DispositionMeasures": "注意交易",
         "ReasonsOfDisposition": "累積次數達標準"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in basic_info.P3E_LIST_TOOLS if s.name == "get_market_disposal_stocks")
        out = create_list_tool(FastMCP("t"), spec, client=client)()
    assert out == (
        "共有 1 筆集中市場公布處置股票：\n\n"
        "- 台積電 (2330): 注意交易 - 累積次數達標準\n"
    )


def test_market_disposal_stocks_empty():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in basic_info.P3E_LIST_TOOLS if s.name == "get_market_disposal_stocks")
        out = create_list_tool(FastMCP("t"), spec, client=client)()
    assert out == "目前沒有集中市場公布處置股票資料。"


# --- P3e: get_company_profile / get_company_eps_statistics (spec-table, factory) ---


def test_company_profile_renders_properties():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電", "產業別": "半導體業", "董事長": "魏哲家"},
        {"公司代號": "2317", "公司名稱": "鴻海", "產業別": "其他"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in basic_info.P3E_COMPANY_TOOLS if s.name == "get_company_profile")
        out = create_company_tool(FastMCP("t"), spec, client=client)("2330")
    assert "公司名稱: 台積電" in out
    assert "產業別: 半導體業" in out
    assert "鴻海" not in out


def test_company_profile_missing_code():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in basic_info.P3E_COMPANY_TOOLS if s.name == "get_company_profile")
        out = create_company_tool(FastMCP("t"), spec, client=client)("9999")
    assert out == MSG_NO_DATA_FOR_CODE.format(query_target="公司代號 9999", data_type="資料")


def test_company_eps_statistics_renders_properties():
    body = json.dumps([
        {"公司代號": "2330", "公司名稱": "台積電", "產業別": "半導體業", "本期EPS(元)": "10.5"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in basic_info.P3E_COMPANY_TOOLS if s.name == "get_company_eps_statistics")
        out = create_company_tool(FastMCP("t"), spec, client=client)("2330")
    assert "公司名稱: 台積電" in out
    assert "本期EPS(元): 10.5" in out


# --- K-section Group B (closeout C, KF-C3): the six EXTRA_LIST_TOOLS entries ---
# Representative rows use each endpoint's documented field set (TWSEMCPServer
# tests/contract/tool_field_dependencies.py); expected strings are the verbatim
# port output of bawan.market_data.company.basic_info.EXTRA_LIST_TOOLS.

_K_OWNERSHIP = {"公司代號": "2330", "公司名稱": "台積電", "經營權異動日期": "1141201", "經營權異動說明": "董事會改組"}
_K_BIZ_SUSP = {"公司代號": "2330", "公司名稱": "台積電", "停止買賣開始日": "1141201"}
_K_BIZ_TRADING = {"公司代號": "2330", "公司名稱": "台積電", "變更交易開始日": "1141201"}
_K_CEO = {"公司代號": "2330", "公司名稱": "台積電", "董事長是否兼任總經理": "是"}
_K_CUMULATIVE = {"公司代號": "2330", "公司名稱": "台積電", "董監事選任方式": "全額連記法", "股東常(臨時)會日期-日期": "1140620"}
_K_PROPOSAL = {"公司代號": "2330", "公司名稱": "台積電", "召開股東會日期": "1140620",
               "股東依公司法第172條之1行使提案權-提案受理期間": "1140420至1140520", "提案內容": "修訂章程"}


def _run_extra(body, tool_name, **kwargs):
    payload = json.dumps(body, ensure_ascii=False).encode()
    with scripted_server((200, payload, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in basic_info.EXTRA_LIST_TOOLS if s.name == tool_name)
        return create_list_tool(FastMCP("t"), spec, client=client)(**kwargs)


def test_ownership_changes_renders_row():
    out = _run_extra([_K_OWNERSHIP], "get_companies_with_ownership_changes")
    assert out == "共有 1 筆上市公司經營權異動資料：\n\n- 台積電 (2330): 1141201\n  說明: 董事會改組\n"


def test_ownership_changes_empty_returns_no_data():
    out = _run_extra([], "get_companies_with_ownership_changes")
    assert out == MSG_NO_DATA.format(data_type="上市公司經營權異動")


def test_ownership_changes_name_filter_narrows():
    rows = [_K_OWNERSHIP, {"公司代號": "2317", "公司名稱": "鴻海", "經營權異動日期": "1141130", "經營權異動說明": "股權轉讓"}]
    out = _run_extra(rows, "get_companies_with_ownership_changes", name="台積")
    assert out == "共有 1 筆上市公司經營權異動資料：\n\n- 台積電 (2330): 1141201\n  說明: 董事會改組\n"


def test_ownership_changes_name_filter_no_match():
    out = _run_extra([_K_OWNERSHIP], "get_companies_with_ownership_changes", name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="上市公司經營權異動資料")


def test_ownership_business_scope_suspension_renders_row():
    out = _run_extra([_K_BIZ_SUSP], "get_companies_ownership_changes_business_scope")
    assert out == "共有 1 筆經營權異動且營業範圍重大變更停止買賣公司資料：\n\n- 台積電 (2330): 1141201\n"


def test_ownership_business_scope_suspension_empty_returns_no_data():
    out = _run_extra([], "get_companies_ownership_changes_business_scope")
    assert out == MSG_NO_DATA.format(data_type="經營權異動且營業範圍重大變更停止買賣公司")


def test_ownership_business_scope_trading_renders_row():
    out = _run_extra([_K_BIZ_TRADING], "get_companies_ownership_changes_business_scope_trading")
    assert out == "共有 1 筆經營權異動且營業範圍重大變更列為變更交易公司資料：\n\n- 台積電 (2330): 1141201\n"


def test_ownership_business_scope_trading_empty_returns_no_data():
    out = _run_extra([], "get_companies_ownership_changes_business_scope_trading")
    assert out == MSG_NO_DATA.format(data_type="經營權異動且營業範圍重大變更列為變更交易公司")


def test_ceo_dual_role_renders_row():
    out = _run_extra([_K_CEO], "get_company_ceo_dual_role")
    assert out == "共有 1 筆上市公司董事長兼任總經理資料：\n\n- 台積電 (2330): 是\n"


def test_ceo_dual_role_empty_returns_no_data():
    out = _run_extra([], "get_company_ceo_dual_role")
    assert out == MSG_NO_DATA.format(data_type="上市公司董事長兼任總經理")


def test_ceo_dual_role_name_filter_narrows():
    rows = [_K_CEO, {"公司代號": "2317", "公司名稱": "鴻海", "董事長是否兼任總經理": "否"}]
    out = _run_extra(rows, "get_company_ceo_dual_role", name="台積")
    assert out == "共有 1 筆上市公司董事長兼任總經理資料：\n\n- 台積電 (2330): 是\n"


def test_ceo_dual_role_name_filter_no_match():
    out = _run_extra([_K_CEO], "get_company_ceo_dual_role", name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="上市公司董事長兼任總經理資料")


def test_cumulative_voting_renders_row():
    out = _run_extra([_K_CUMULATIVE], "get_companies_cumulative_voting")
    assert out == "共有 1 筆上市公司採累積投票制選任董監事資料：\n\n- 台積電 (2330): 全額連記法 (股東會日期: 1140620)\n"


def test_cumulative_voting_empty_returns_no_data():
    out = _run_extra([], "get_companies_cumulative_voting")
    assert out == MSG_NO_DATA.format(data_type="上市公司採累積投票制選任董監事")


def test_cumulative_voting_name_filter_narrows():
    rows = [_K_CUMULATIVE, {"公司代號": "2317", "公司名稱": "鴻海", "董監事選任方式": "全額連記法", "股東常(臨時)會日期-日期": "1140515"}]
    out = _run_extra(rows, "get_companies_cumulative_voting", name="台積")
    assert out == "共有 1 筆上市公司採累積投票制選任董監事資料：\n\n- 台積電 (2330): 全額連記法 (股東會日期: 1140620)\n"


def test_cumulative_voting_name_filter_no_match():
    out = _run_extra([_K_CUMULATIVE], "get_companies_cumulative_voting", name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="上市公司採累積投票制選任董監事資料")


def test_shareholder_proposal_exercise_renders_row():
    out = _run_extra([_K_PROPOSAL], "get_company_shareholder_proposal_exercise")
    assert out == "共有 1 筆上市公司股東行使提案權資料：\n\n- 台積電 (2330): 股東會 1140620\n  提案受理期間: 1140420至1140520\n  提案內容: 修訂章程\n"


def test_shareholder_proposal_exercise_empty_returns_no_data():
    out = _run_extra([], "get_company_shareholder_proposal_exercise")
    assert out == MSG_NO_DATA.format(data_type="上市公司股東行使提案權")


def test_shareholder_proposal_exercise_name_filter_narrows():
    rows = [_K_PROPOSAL, {"公司代號": "2317", "公司名稱": "鴻海", "召開股東會日期": "1140515",
                          "股東依公司法第172條之1行使提案權-提案受理期間": "1140315至1140415", "提案內容": "承認個體報告"}]
    out = _run_extra(rows, "get_company_shareholder_proposal_exercise", name="台積")
    assert out == "共有 1 筆上市公司股東行使提案權資料：\n\n- 台積電 (2330): 股東會 1140620\n  提案受理期間: 1140420至1140520\n  提案內容: 修訂章程\n"


def test_shareholder_proposal_exercise_name_filter_no_match():
    out = _run_extra([_K_PROPOSAL], "get_company_shareholder_proposal_exercise", name="不存在")
    assert out == MSG_NO_MATCHING_DATA.format(data_type="上市公司股東行使提案權資料")


# --- K-section pagination (Limit/Offset → Page), Group B ---

def test_ceo_dual_role_paginates_with_span_and_more():
    rows = [
        _K_CEO,
        {"公司代號": "2317", "公司名稱": "鴻海", "董事長是否兼任總經理": "是"},
        {"公司代號": "2454", "公司名稱": "聯發科", "董事長是否兼任總經理": "否"},
    ]
    out = _run_extra(rows, "get_company_ceo_dual_role", limit=2)
    assert out == (
        "共有 3 筆上市公司董事長兼任總經理資料：（顯示第 1–2 筆）\n\n"
        "- 台積電 (2330): 是\n"
        "- 鴻海 (2317): 是\n"
        "\n... 還有 1 筆，使用 offset=2 查看更多"
    )


def test_cumulative_voting_offset_past_end_returns_out_of_range():
    rows = [_K_CUMULATIVE, {"公司代號": "2317", "公司名稱": "鴻海", "董監事選任方式": "全額連記法", "股東常(臨時)會日期-日期": "1140515"}]
    out = _run_extra(rows, "get_companies_cumulative_voting", offset=5)
    assert out == MSG_OFFSET_OUT_OF_RANGE.format(
        offset=5, data_type="上市公司採累積投票制選任董監事資料", count=2)


# --- K-section remainder (closeout D, KF-E): the eleven EXTRA_COMPANY_TOOLS entries ---
# Verbatim port of TWSEMCPServer/tools/company/basic_info.py:102-129
# SIMPLE_BASIC_INFO_TOOLS minus the two P3e entries (t187ap03_L get_company_profile,
# t187ap14_L get_company_eps_statistics). Spec node
# bawan.marketdata.company-basic-info-remainder-batch.

_KE_TRIPLES = [
    ("/opendata/t187ap02_L", "get_company_major_shareholders",
     "根據股票代號查詢上市公司持股逾10%大股東名單。"),
    ("/opendata/t187ap12_L", "get_company_daily_insider_trades_preannounced",
     "根據股票代號查詢上市公司每日內部人持股轉讓事前申報表-持股轉讓日報表。"),
    ("/opendata/t187ap13_L", "get_company_daily_insider_trades_untransferred",
     "根據股票代號查詢上市公司每日內部人持股轉讓事前申報表-持股未轉讓日報表。"),
    ("/opendata/t187ap22_L", "get_company_sec_regulatory_penalties",
     "根據股票代號查詢上市公司金管會證券期貨局裁罰案件專區。"),
    ("/opendata/t187ap29_A_L", "get_company_director_compensation",
     "根據股票代號查詢上市公司董事酬金相關資訊。"),
    ("/opendata/t187ap29_B_L", "get_company_supervisor_compensation",
     "根據股票代號查詢上市公司監察人酬金相關資訊。"),
    ("/opendata/t187ap29_C_L", "get_company_consolidated_director_compensation",
     "根據股票代號查詢上市公司合併報表董事酬金相關資訊。"),
    ("/opendata/t187ap29_D_L", "get_company_consolidated_supervisor_compensation",
     "根據股票代號查詢上市公司合併報表監察人酬金相關資訊。"),
    ("/opendata/t187ap23_L", "get_company_information_disclosure_violations",
     "根據股票代號查詢上市公司違反資訊申報、重大訊息及說明記者會規定專區。"),
    ("/opendata/t187ap03_P", "get_public_company_profile",
     "根據股票代號查詢公開發行公司基本資料。"),
    ("/opendata/t187ap32_L", "get_company_governance_regulations",
     "根據股票代號查詢上市公司公司治理之相關規程規則。"),
]


def test_extra_company_tools_bundle_shape():
    """11 verbatim (endpoint, name, description) triples, in reference order."""
    assert [(s.endpoint, s.name, s.description) for s in basic_info.EXTRA_COMPANY_TOOLS] == _KE_TRIPLES


# Representative (not live-probed) domain fields: the company factory renders every key
# generically (format_properties_with_values_multiline), so these assert the renderer +
# code-filter wiring, not the live API schema.
_KE_TABLE = [
    ("get_company_major_shareholders", "股東姓名", "王小明"),
    ("get_company_daily_insider_trades_preannounced", "轉讓事由", "轉讓"),
    ("get_company_daily_insider_trades_untransferred", "轉讓事由", "未轉讓"),
    ("get_company_sec_regulatory_penalties", "裁罰原因", "違反證券交易法"),
    ("get_company_director_compensation", "董事酬金", "1000"),
    ("get_company_supervisor_compensation", "監察人酬金", "500"),
    ("get_company_consolidated_director_compensation", "董事酬金", "2000"),
    ("get_company_consolidated_supervisor_compensation", "監察人酬金", "800"),
    ("get_company_information_disclosure_violations", "違規原因", "未依規定申報"),
    ("get_public_company_profile", "公司地址", "臺北市"),
    ("get_company_governance_regulations", "規程名稱", "公司治理守則"),
]


@pytest.mark.parametrize("tool_name,domain_field,domain_value", _KE_TABLE,
                         ids=[row[0] for row in _KE_TABLE])
def test_extra_company_tool_renders_properties(tool_name, domain_field, domain_value):
    rows = [{"公司代號": "2330", "公司名稱": "台積電", domain_field: domain_value},
            {"公司代號": "2317", "公司名稱": "鴻海"}]
    body = json.dumps(rows, ensure_ascii=False).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in basic_info.EXTRA_COMPANY_TOOLS if s.name == tool_name)
        out = create_company_tool(FastMCP("t"), spec, client=client)("2330")
    assert f"{domain_field}: {domain_value}" in out
    assert "公司名稱: 台積電" in out
    assert "鴻海" not in out  # fetch_company_data filters to the queried code


@pytest.mark.parametrize("tool_name", [row[0] for row in _KE_TABLE])
def test_extra_company_tool_empty_message(tool_name):
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in basic_info.EXTRA_COMPANY_TOOLS if s.name == tool_name)
        out = create_company_tool(FastMCP("t"), spec, client=client)("2330")
    assert out == MSG_NO_DATA_FOR_CODE.format(query_target="公司代號 2330", data_type="資料")
