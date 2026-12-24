"""Contract tests for ``get_company_health_check`` (P2 Task 2, node ``bawan.market_data.health-check-tool``).

Offline: no MCP server process, no live API. Registration is inspected through a
capture registrar; the happy/error paths run the captured tool function against
monkeypatched MOPS source functions (``financial_statement``/``mops_post``/``board_holdings``).
"""

from decimal import Decimal

import pytest
from fastmcp import FastMCP

from bawan.market_data.mops import health_check
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.mops.financial_statements import FinancialStatement, StatementLine
from bawan.sources.mops.insiders import BoardHolding, BoardHoldings

TOOL_NAME = "get_company_health_check"


class _CaptureRegistrar:
    """Duck-typed ``mcp`` that keeps each decorated tool function under its name."""

    def __init__(self):
        self.tools = {}

    def tool(self, fn=None, **kwargs):
        if fn is None:
            return lambda f: self._add(f)
        return self._add(fn)

    def _add(self, fn):
        self.tools[fn.__name__] = fn
        return fn


def _line(item: str, *values) -> StatementLine:
    return StatementLine(item=item, level=0, values=tuple(values))


def _income_latest() -> FinancialStatement:
    return FinancialStatement(
        name="台積電",
        report_type="合併",
        columns=("114年第3季 金額", "114年第3季 %"),
        lines=[
            _line("營業收入淨額", Decimal("1000000"), Decimal("100")),
            _line("營業毛利（毛損）", Decimal("300000"), Decimal("30")),
            _line("本期稅後淨利", Decimal("150000"), Decimal("15")),
            _line("本期稅前淨利", Decimal("180000"), Decimal("18")),
            _line("利息費用", Decimal("10000"), Decimal("1")),
            _line("基本每股盈餘", Decimal("10"), None),
        ],
    )


def _income_quarter(roc_year: int, season: int) -> FinancialStatement:
    # 每一季固定金額 → 近四季/前四季總和相同（趨勢 0、YoY 0），測試可預期
    return FinancialStatement(
        name="台積電",
        report_type="合併",
        columns=(f"{roc_year}年第{season}季 金額",),
        lines=[
            _line("營業收入淨額", Decimal("1000")),
            _line("營業毛利（毛損）", Decimal("300")),
            _line("本期稅後淨利", Decimal("150")),
            _line("基本每股盈餘", Decimal("10")),
        ],
    )


def _balance() -> FinancialStatement:
    return FinancialStatement(
        name="台積電",
        report_type="合併",
        columns=("114年第3季 金額",),
        lines=[
            _line("流動資產合計", Decimal("400000")),
            _line("流動負債合計", Decimal("200000")),
            _line("負債總計", Decimal("500000")),
            _line("資產總計", Decimal("1000000")),
        ],
    )


def _cashflow() -> FinancialStatement:
    return FinancialStatement(
        name="台積電",
        report_type="合併",
        columns=("114年度 金額",),
        lines=[_line("營業活動之淨現金流入（流出）", Decimal("200000"))],
    )


def _patch_sources(monkeypatch, *, balance=True, cashflow=True, dividends=True, board=True):
    def _fake_statement(client, kind, code, roc_year=None, season=None):
        if kind == "income":
            return _income_latest() if roc_year is None else _income_quarter(roc_year, season)
        if kind == "balance":
            return _balance() if balance else None
        return _cashflow() if cashflow else None

    def _fake_mops_post(client, api_name, body):
        if not dividends:
            return {}
        return {"commonStock": {
            "titles": [
                {"main": "股利所屬年（季）度"},
                {"main": "盈餘分配之現金股利（元/股）"},
                {"main": "法定盈餘公積發放之現金（元/股）"},
                {"main": "資本公積發放之現金（元/股）"},
            ],
            "data": [
                ("112年度", "5", "0", "0"),
                ("113年度", "6", "1", "0"),
                ("114年度", "7", "0", "0"),
            ],
        }}

    def _fake_board(client, code):
        if not board:
            return None
        titles = ["董事長本人", "獨立董事", "獨立董事", "獨立董事"]
        return BoardHoldings(
            name="台積電", yymm="11509", columns=("持股數",),
            holdings=[BoardHolding(title=t, name="王", values=("1000",)) for t in titles],
            totals={}, note="", reason="",
        )

    monkeypatch.setattr(health_check, "financial_statement", _fake_statement)
    monkeypatch.setattr(health_check, "mops_post", _fake_mops_post)
    monkeypatch.setattr(health_check, "board_holdings", _fake_board)


def _criteria(result: dict) -> dict:
    return {c["id"]: c for d in result["dimensions"] for c in d["criteria"]}


# --- registration ---


def test_capture_registrar_receives_tool():
    cap = _CaptureRegistrar()
    health_check.register_tools(cap, client=object())
    assert TOOL_NAME in cap.tools


@pytest.mark.asyncio
async def test_registered_on_fastmcp_with_read_only_annotations():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse", "tpex"}), registered=registered)
    health_check.register_tools(registrar, client=object())
    assert TOOL_NAME in registered.tags
    tool = next(t for t in await mcp.list_tools() if t.name == TOOL_NAME)
    assert tool.annotations.read_only_hint is True
    assert tool.annotations.destructive_hint is False
    assert tool.annotations.idempotent_hint is True


# --- error contract（P1 慣例：回 dict、例外不 raise）---


def test_no_statement_returns_error_dict(monkeypatch):
    monkeypatch.setattr(health_check, "financial_statement", lambda *a, **kw: None)
    cap = _CaptureRegistrar()
    health_check.register_tools(cap, client=object())
    result = cap.tools[TOOL_NAME]("2330")
    assert result["status"] == "error"
    assert "查無" in result["error"]


def test_upstream_exception_returns_error_dict(monkeypatch):
    def _boom(*args, **kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(health_check, "financial_statement", _boom)
    cap = _CaptureRegistrar()
    health_check.register_tools(cap, client=object())
    result = cap.tools[TOOL_NAME]("2330")
    assert result["status"] == "error"
    assert "boom" in result["error"]


# --- happy path ---


def test_success_shape(monkeypatch):
    _patch_sources(monkeypatch)
    cap = _CaptureRegistrar()
    health_check.register_tools(cap, client=object())
    result = cap.tools[TOOL_NAME]("2330")
    assert result["status"] == "success"
    assert result["symbol"] == "2330"
    assert result["company_name"] == "台積電"
    assert result["grade"] in {"A", "B", "C", "D"}
    assert 0 <= result["total_score"] <= 100
    assert len(result["dimensions"]) == 5

    crit = _criteria(result)
    assert crit["gross_margin_level"]["value"] == pytest.approx(30.0)
    assert crit["net_margin_level"]["value"] == pytest.approx(15.0)
    assert crit["interest_coverage"]["value"] == pytest.approx(19.0)
    assert crit["ocf_to_net_income"]["value"] == pytest.approx(200000 / 150000)
    assert crit["debt_ratio"]["value"] == pytest.approx(50.0)
    assert crit["current_ratio"]["value"] == pytest.approx(200.0)
    assert crit["revenue_yoy"]["value"] == pytest.approx(0.0)
    assert crit["profit_yoy"]["value"] == pytest.approx(0.0)
    assert crit["gross_margin_trend"]["value"] == pytest.approx(0.0)
    assert crit["dividend_stability"]["value"] == 3.0  # 近 5 年中 3 年有配現股
    assert crit["independent_director_ratio"]["value"] == pytest.approx(0.75)
    assert crit["director_shareholding_change"]["status"] == "insufficient_data"
    assert any("董監持股" in note for note in result["data_notes"])


# --- 缺料路徑：部分來源缺席仍 success、對應準則 insufficient_data ---


def test_missing_sections_flag_insufficient_data(monkeypatch):
    _patch_sources(monkeypatch, balance=False, cashflow=False, dividends=False, board=False)
    cap = _CaptureRegistrar()
    health_check.register_tools(cap, client=object())
    result = cap.tools[TOOL_NAME]("2330")
    assert result["status"] == "success"
    crit = _criteria(result)
    assert crit["debt_ratio"]["status"] == "insufficient_data"
    assert crit["current_ratio"]["status"] == "insufficient_data"
    assert crit["ocf_to_net_income"]["status"] == "insufficient_data"
    assert crit["dividend_stability"]["status"] == "insufficient_data"
    assert crit["payout_ratio"]["status"] == "insufficient_data"
    assert crit["independent_director_ratio"]["status"] == "insufficient_data"
    assert crit["gross_margin_level"]["value"] == pytest.approx(30.0)  # 損益表仍在
    joined = "；".join(result["data_notes"])
    assert "資產負債表" in joined and "現金股利" in joined
