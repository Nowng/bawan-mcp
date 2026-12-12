"""Contract tests for the MOPS financial-statements tools (D6, node
``bawan.marketdata.mops-financial-statements-tools``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP``; the render path runs the registered tool functions against
canned ``FinancialStatement`` objects (the B6 gateway ``financial_statement`` is patched at the
tool module's boundary, the same seam the ported tools call it through). Verifies the faithful
port of ``TWSEMCPServer/tools/mops/financial_statements.py``.
"""

import asyncio
from decimal import Decimal

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.market_data.mops import financial_statements
from bawan.market_data.mops.financial_statements import STATEMENTS, format_statement
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.mops.financial_statements import FinancialStatement, StatementLine


TOOL_NAMES = {
    "get_company_income_statement",
    "get_company_balance_sheet",
    "get_company_cash_flow_statement",
}


class _StubClient:
    pass


def _register():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"mops"}), registered=registered)
    financial_statements.register_tools(registrar, client=_StubClient())
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


def _statement(report_type="合併",
               columns=("114年第2季 金額", "114年第2季 %"),
               values=(Decimal("1234567"), Decimal("54.65"))):
    return FinancialStatement(
        name="台積電",
        report_type=report_type,
        columns=tuple(columns),
        lines=[
            StatementLine(item="流動資產", level=0, values=(None, None)),
            StatementLine(item="現金及約當現金", level=1, values=tuple(values)),
            StatementLine(item="流動負債", level=0, values=(None, None)),
            StatementLine(item="流動負債合計", level=1, values=(None, None)),
        ],
    )


def _patch_gateway(monkeypatch, statement, calls=None):
    def fake_financial_statement(client, kind, code, roc_year, season):
        if calls is not None:
            calls.append((kind, code, roc_year, season))
        return statement

    monkeypatch.setattr(financial_statements, "financial_statement", fake_financial_statement)


# --- registration ---


def test_registers_exactly_three_tools():
    _, registered = _register()
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"mops"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- period handling ---


def test_income_with_year_and_season_converts_to_roc_and_calls_gateway(monkeypatch):
    mcp, _ = _register()
    calls = []
    _patch_gateway(monkeypatch, _statement(), calls)
    out = _fn(mcp, "get_company_income_statement")(code="2330", year="2025", season=2)
    assert calls == [("income", "2330", 114, 2)]
    assert out.startswith("【台積電(2330) 合併綜合損益表】")


def test_roc_year_passes_through(monkeypatch):
    mcp, _ = _register()
    calls = []
    _patch_gateway(monkeypatch, _statement(), calls)
    _fn(mcp, "get_company_balance_sheet")(code="2330", year="114", season=4)
    assert calls == [("balance", "2330", 114, 4)]


def test_default_queries_latest_quarter_with_no_year(monkeypatch):
    mcp, _ = _register()
    calls = []
    _patch_gateway(monkeypatch, None, calls)
    out = _fn(mcp, "get_company_balance_sheet")(code="2330")
    assert calls == [("balance", "2330", None, 0)]
    assert out == "查無 2330 在最新一季的資產負債表（可能尚未公告，或代號有誤）"


@pytest.mark.parametrize(("year", "season"), [("2025", 0), ("", 3), ("2025", 5)])
def test_year_and_season_must_come_together(monkeypatch, year, season):
    mcp, _ = _register()

    def fake_financial_statement(client, kind, code, roc_year, _season):
        raise AssertionError("gateway must not be called for an invalid period")

    monkeypatch.setattr(financial_statements, "financial_statement", fake_financial_statement)
    with pytest.raises(ToolError) as exc:
        _fn(mcp, "get_company_income_statement")(code="2330", year=year, season=season)
    assert str(exc.value) == "請同時指定 year 與 season（1～4），或兩者都留空查詢最新一季"


def test_no_data_names_the_period_and_statement(monkeypatch):
    mcp, _ = _register()
    _patch_gateway(monkeypatch, None)
    out = _fn(mcp, "get_company_cash_flow_statement")(code="2317", year="2025", season=3)
    assert out == "查無 2317 在114 年第 3 季的現金流量表（可能尚未公告，或代號有誤）"


# --- rendering ---


def test_income_renders_thousands_amounts_and_plain_percent(monkeypatch):
    mcp, _ = _register()
    _patch_gateway(monkeypatch, _statement())
    out = _fn(mcp, "get_company_income_statement")(code="2330", year="2025", season=2)
    assert out == (
        "【台積電(2330) 合併綜合損益表】（單位：新台幣仟元；每股盈餘為元）\n"
        "欄位: 114年第2季 金額 | 114年第2季 %\n"
        "\n"
        "〔流動資產〕\n"
        "現金及約當現金: 1,234,567 | 54.65\n"
        "〔流動負債〕\n"
        "〔流動負債合計〕"
    )


def test_balance_sheet_uses_plain_unit_header(monkeypatch):
    mcp, _ = _register()
    _patch_gateway(monkeypatch, _statement(report_type="合併", columns=("114年第2季 金額",),
                                           values=(Decimal("1234567"),)))
    out = _fn(mcp, "get_company_balance_sheet")(code="2330", year="2025", season=2)
    assert out.startswith("【台積電(2330) 合併資產負債表】（單位：新台幣仟元）\n")
    assert "現金及約當現金: 1,234,567" in out


def test_format_statement_percent_column_keeps_published_scale():
    stmt = FinancialStatement(
        name="測試",
        report_type="合併",
        columns=("114年第2季 金額", "114年第2季 %"),
        lines=[
            StatementLine(item="所得稅（利益）損失", level=1,
                          values=(Decimal("-1362.67"), Decimal("-3.21"))),
        ],
    )
    out = format_statement(stmt, "2330", STATEMENTS["income"])
    assert out.endswith("所得稅（利益）損失: -1,362.67 | -3.21")
    assert "（單位：新台幣仟元；每股盈餘為元）" in out
