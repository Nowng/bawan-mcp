"""Contract tests for the MOPS dividend tool (D6, node ``bawan.marketdata.mops-dividend``).

Offline: registration is inspected through a real ``ToolRegistrar`` over ``FastMCP``; the tool's
bespoke logic (year conversion, range caps, row rendering) runs against a canned t05st09_2
reply with ``mops_post`` patched at the tool-module boundary. Verifies the faithful port of
``TWSEMCPServer/tools/mops/dividend.py``.
"""

import asyncio
from datetime import date

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.market_data.mops import dividend
from bawan.market_data.mops.dividend import KEY_COLUMNS, YEAR_TYPES, format_dividend_rows
from bawan.platform.registry import RegisteredTools, ToolRegistrar


class _StubClient:
    """register_tools only keeps the client; every upstream call is patched in these tests."""


def _register():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"mops"}), registered=registered)
    dividend.register_tools(registrar, client=_StubClient())
    return mcp, registered


def _fn(mcp, name="get_company_dividend"):
    """The registered tool's handle_api_errors wrapper, callable synchronously."""
    return asyncio.run(mcp.get_tool(name)).fn


def _titles(*names):
    return [{"main": n} for n in names]


_ROW = ["董事會通過", "113年度", "114/03/20", "114/06/18", "227,813,000",
        "<b>12.0</b>", "1.0", "0.5", "0", "0", "0"]


# --- registration ---


def test_registers_exactly_one_tool_with_mops_tag():
    _mcp, registered = _register()
    assert set(registered.tags) == {"get_company_dividend"}
    assert registered.tags["get_company_dividend"] == frozenset({"mops"})
    assert registered.structured == set()  # str-returning tool: no output schema


# --- format_dividend_rows (EARS: per-distribution rows, common and special stock) ---


def test_format_dividend_rows_common_stock():
    section = {"titles": _titles(*KEY_COLUMNS), "data": [_ROW]}
    lines = format_dividend_rows(section, "普通股")
    assert lines[0] == "〔普通股〕"
    assert len(lines) == 2
    row = lines[1]
    assert "決議（擬議）進度:董事會通過" in row
    assert "盈餘分配之現金股利（元/股）:12.0" in row  # HTML tag stripped
    assert "股東會日期:114/06/18" in row
    assert row.count(" | ") == len(KEY_COLUMNS) - 1


def test_format_dividend_rows_missing_column_is_na():
    names = [c for c in KEY_COLUMNS if c != "股東會日期"]
    section = {"titles": _titles(*names), "data": [["v"] * len(names)]}
    lines = format_dividend_rows(section, "普通股")
    assert "股東會日期:N/A" in lines[1]


def test_format_dividend_rows_special_stock_prefix():
    section = {"titles": _titles("特別股代號/名稱", *KEY_COLUMNS),
               "data": [["特別股甲", *["v"] * len(KEY_COLUMNS)]]}
    lines = format_dividend_rows(section, "特別股")
    assert lines[0] == "〔特別股〕"
    assert lines[1].startswith("特別股甲 | 決議（擬議）進度:v")


def test_format_dividend_rows_empty():
    assert format_dividend_rows({"titles": [], "data": []}, "普通股") == []
    assert format_dividend_rows({}, "普通股") == []


# --- the tool: request body, year conversion, caps (EARS: t05st09_2 POST, 10-year cap) ---


def _patch_mops_post(monkeypatch, result):
    calls = []

    def fake(client, api_name, body):
        calls.append((api_name, body))
        return result

    monkeypatch.setattr(dividend, "mops_post", fake)
    return calls


def test_posts_t05st09_2_with_converted_roc_years(monkeypatch):
    calls = _patch_mops_post(monkeypatch, None)
    mcp, _ = _register()
    out = _fn(mcp)(code=" 2330 ", start_year="2021", end_year="2025")
    api_name, body = calls[0]
    assert api_name == "t05st09_2"
    assert body == {"companyId": "2330", "dataType": "2", "firstYear": "110",
                    "lastYear": "114", "queryType": "2"}
    assert out == "查無 2330 在民國 110～114 年的股利分派資料"


def test_roc_year_string_passes_through(monkeypatch):
    calls = _patch_mops_post(monkeypatch, None)
    mcp, _ = _register()
    _fn(mcp)(code="2330", start_year="110")
    _, body = calls[0]
    assert body["firstYear"] == "110"
    assert body["lastYear"] == "110"  # end_year empty defaults to start_year


def test_year_type_board_maps_query_type(monkeypatch):
    calls = _patch_mops_post(monkeypatch, None)
    mcp, _ = _register()
    _fn(mcp)(code="2330", start_year="2024", year_type="board")
    _, body = calls[0]
    assert body["queryType"] == YEAR_TYPES["board"] == "1"


def test_default_range_covers_last_two_resolutions(monkeypatch):
    calls = _patch_mops_post(monkeypatch, None)
    mcp, _ = _register()
    _fn(mcp)(code="2330")
    _, body = calls[0]
    roc = date.today().year - 1911
    assert body["firstYear"] == str(roc - 1)
    assert body["lastYear"] == str(roc)


def test_start_after_end_raises(monkeypatch):
    _patch_mops_post(monkeypatch, None)
    mcp, _ = _register()
    with pytest.raises(ToolError, match="起始年度不可晚於結束年度"):
        _fn(mcp)(code="2330", start_year="2025", end_year="2024")


def test_span_over_ten_years_raises(monkeypatch):
    calls = _patch_mops_post(monkeypatch, None)
    mcp, _ = _register()
    with pytest.raises(ToolError, match="查詢區間最多 10 年"):
        _fn(mcp)(code="2330", start_year="2000", end_year="2020")
    assert calls == []  # rejected before any upstream call


# --- rendering (EARS: resolution progress, period, meeting dates, net profit, dividends) ---


def _canned_result():
    return {
        "companyAbbreviation": "台積電",
        "commonStock": {"titles": _titles(*KEY_COLUMNS), "data": [_ROW]},
        "specialStock": {},
    }


def test_renders_common_stock_history(monkeypatch):
    _patch_mops_post(monkeypatch, _canned_result())
    mcp, _ = _register()
    out = _fn(mcp)(code="2330", start_year="2024", end_year="2025")
    assert out.startswith("【台積電(2330) 股利分派歷史 民國113～114年（依股利所屬年度）】\n")
    assert "〔普通股〕" in out
    assert "特別股" not in out
    assert "盈餘分配之現金股利（元/股）:12.0" in out


def test_board_basis_header(monkeypatch):
    _patch_mops_post(monkeypatch, _canned_result())
    mcp, _ = _register()
    out = _fn(mcp)(code="2330", start_year="2024", year_type="board")
    assert "依董事會決議年度" in out


def test_result_without_rows_is_no_data(monkeypatch):
    _patch_mops_post(monkeypatch, {
        "companyAbbreviation": "台積電",
        "commonStock": {"titles": _titles(*KEY_COLUMNS), "data": []},
        "specialStock": {},
    })
    mcp, _ = _register()
    out = _fn(mcp)(code="2330", start_year="2024", end_year="2025")
    assert out == "查無 2330 在民國 113～114 年的股利分派資料"
