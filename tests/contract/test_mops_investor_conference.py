"""Contract tests for the MOPS investor-conference tool (D6, node
``bawan.marketdata.mops-investor-conference``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP``; the render path runs the registered tool function against
canned ``Conference`` rows (the B6 gateway ``investor_conferences`` is patched at the tool
module's boundary, the same seam the ported tool calls it through). Verifies the faithful port
of ``TWSEMCPServer/tools/mops/investor_conference.py``.
"""

import asyncio

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.market_data.mops import investor_conference
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.mops.investor_conference import Conference


TOOL_NAMES = {"get_investor_conferences"}


class _StubClient:
    pass


def _register():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"mops"}), registered=registered)
    investor_conference.register_tools(registrar, client=_StubClient())
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


def _conf(code="2330", name="台積電", date="115/05/03", time="14:00", place="台北",
          summary="", file_zh="", file_en="", website=""):
    return Conference(code=code, name=name, date=date, time=time, place=place, summary=summary,
                      file_zh=file_zh, file_en=file_en, website=website, video="", other="")


def _patch_gateway(monkeypatch, rows, calls=None):
    def fake_investor_conferences(client, market, roc_year, month=None, code=""):
        if calls is not None:
            calls.append((market, roc_year, month, code))
        return rows

    monkeypatch.setattr(investor_conference, "investor_conferences", fake_investor_conferences)


# --- registration ---


def test_registers_exactly_one_tool():
    _, registered = _register()
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"mops"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- input validation ---


@pytest.mark.parametrize("month", ["13", "0", "-1"])
def test_month_must_be_1_to_12(monkeypatch, month):
    mcp, _ = _register()
    _patch_gateway(monkeypatch, [])
    with pytest.raises(ToolError) as exc:
        _fn(mcp, "get_investor_conferences")(year="2026", month=month)
    assert str(exc.value) == "month 必須是 1～12"


# --- rendering ---


def test_rows_sorted_by_date_under_scoped_header(monkeypatch):
    mcp, _ = _register()
    calls = []
    _patch_gateway(monkeypatch, [
        _conf(code="2317", name="鴻海", date="115/05/20", time="10:00"),
        _conf(date="115/05/03", time="14:00", place="台北", summary="摘要内容"),
    ], calls)
    out = _fn(mcp, "get_investor_conferences")(year="2026", month="5", code="2330")
    assert calls == [("sii", 115, 5, "2330")]
    assert out == (
        "【法人說明會 上市 民國115年05月 2330】（共 2 筆）\n\n"
        "115/05/03 14:00 | 2330 台積電 | 地點:台北\n"
        "  摘要:摘要内容\n"
        "  簡報:- / - | 網站:-\n"
        "115/05/20 10:00 | 2317 鴻海 | 地點:台北\n"
        "  摘要:\n"
        "  簡報:- / - | 網站:-"
    )


def test_roc_year_passes_through_and_month_code_optional(monkeypatch):
    mcp, _ = _register()
    calls = []
    _patch_gateway(monkeypatch, [], calls)
    out = _fn(mcp, "get_investor_conferences")(year="115")
    assert calls == [("sii", 115, None, "")]
    assert out == "查無 上市 民國115年 的法人說明會資料"


def test_market_label_in_scope(monkeypatch):
    mcp, _ = _register()
    calls = []
    _patch_gateway(monkeypatch, [], calls)
    out = _fn(mcp, "get_investor_conferences")(year="2026", month="5", market="otc")
    assert calls == [("otc", 115, 5, "")]
    assert out == "查無 上櫃 民國115年05月 的法人說明會資料"


def test_no_data_for_month_and_code(monkeypatch):
    mcp, _ = _register()
    _patch_gateway(monkeypatch, [])
    out = _fn(mcp, "get_investor_conferences")(year="2026", month="5", code="2330")
    assert out == "查無 上市 民國115年05月 2330 的法人說明會資料"


def test_out_of_range_offset(monkeypatch):
    mcp, _ = _register()
    _patch_gateway(monkeypatch, [_conf(), _conf(code="2317", name="鴻海", date="115/05/20")])
    out = _fn(mcp, "get_investor_conferences")(year="2026", month="5", code="2330", limit=1, offset=5)
    assert out == "offset=5 已超出範圍，上市 民國115年05月 2330 的法說會資料共 2 筆。"


def test_pagination_span_and_more_footer(monkeypatch):
    mcp, _ = _register()
    _patch_gateway(monkeypatch, [_conf(), _conf(code="2317", name="鴻海", date="115/05/20")])
    out = _fn(mcp, "get_investor_conferences")(year="2026", month="5", code="2330", limit=1, offset=0)
    assert out == (
        "【法人說明會 上市 民國115年05月 2330】（共 2 筆，顯示第 1–1 筆）\n\n"
        "115/05/03 14:00 | 2330 台積電 | 地點:台北\n"
        "  摘要:\n"
        "  簡報:- / - | 網站:-\n"
        "\n... 還有 1 筆，使用 offset=1 查看更多"
    )


def test_place_and_summary_truncated_files_and_website_rendered(monkeypatch):
    mcp, _ = _register()
    _patch_gateway(monkeypatch, [
        _conf(place="地" * 70, summary="摘" * 250, file_zh="zh.pdf", website="https://example.com"),
    ])
    out = _fn(mcp, "get_investor_conferences")(year="2026", month="5", code="2330")
    assert out == (
        "【法人說明會 上市 民國115年05月 2330】（共 1 筆）\n\n"
        f"115/05/03 14:00 | 2330 台積電 | 地點:{'地' * 60}...\n"
        f"  摘要:{'摘' * 200}...\n"
        "  簡報:zh.pdf / - | 網站:https://example.com"
    )
