"""Contract tests for the MOPS treasury-guarantees tools (D6, node
``bawan.marketdata.mops-treasury-guarantees``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP``; the render path runs the registered tool functions against
canned ``Buyback`` rows and canned legacy HTML tables (the B6/B1 gateways ``treasury_buybacks``,
``mops_legacy_post``, ``parse_html_tables`` and ``taipei_today`` are patched at the tool module's
boundary — the same seams the ported tools call them through). Verifies the faithful port of
``TWSEMCPServer/tools/mops/treasury_guarantees.py``.
"""

import asyncio
from datetime import datetime
from decimal import Decimal

import pytest
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from bawan.market_data.mops import treasury_guarantees
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.mops.t35sc09 import Buyback

TOOL_NAMES = {"get_treasury_stock_buybacks", "get_company_lending_and_guarantees"}


class _StubClient:
    pass


def _register():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"mops"}), registered=registered)
    treasury_guarantees.register_tools(registrar, client=_StubClient())
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


def _buyback(**overrides):
    fields = {
        "code": "2330", "name": "台積電", "resolution_date": "115/09/10", "purpose": "1",
        "amount_cap": Decimal("5000000000"), "planned_shares": 50000,
        "price_low": Decimal("900"), "price_high": Decimal("950"),
        "period_start": "115/09/12", "period_end": "115/11/11", "completed": "Y",
        "bought_shares": 48000, "cancelled_shares": None,
        "pct_of_planned": Decimal("96.00"), "bought_amount": Decimal("45000000"),
        "average_price": Decimal("937.50"), "pct_of_issued": Decimal("0.06"),
        "unfinished_reason": "",
    }
    fields.update(overrides)
    return Buyback(**fields)


def _patch_buybacks(monkeypatch, rows, calls=None, today=datetime(2026, 10, 5)):
    def fake_treasury_buybacks(client, market, start, end):
        if calls is not None:
            calls.append((market, start, end))
        return rows

    monkeypatch.setattr(treasury_guarantees, "treasury_buybacks", fake_treasury_buybacks)
    monkeypatch.setattr(treasury_guarantees, "taipei_today", lambda: today)


def _patch_lending(monkeypatch, html, tables, form_calls=None):
    def fake_mops_legacy_post(client, api_name, form):
        if form_calls is not None:
            form_calls.append((api_name, form))
        return html

    monkeypatch.setattr(treasury_guarantees, "mops_legacy_post", fake_mops_legacy_post)
    monkeypatch.setattr(treasury_guarantees, "parse_html_tables", lambda html: tables)


# --- registration ---


def test_registers_exactly_two_tools():
    _, registered = _register()
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"mops"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- buybacks: default window ---


def test_buybacks_default_window_is_last_90_days(monkeypatch):
    mcp, _ = _register()
    calls = []
    _patch_buybacks(monkeypatch, None, calls)
    out = _fn(mcp, "get_treasury_stock_buybacks")()
    assert calls == [("sii", "20260707", "20261005")]
    assert out == "查無符合條件的 20260707～20261005 上市公司庫藏股買回。"


def test_buybacks_explicit_window_and_market(monkeypatch):
    mcp, _ = _register()
    calls = []
    _patch_buybacks(monkeypatch, None, calls)
    out = _fn(mcp, "get_treasury_stock_buybacks")(
        start_date="20260101", end_date="20260201", market="otc")
    assert calls == [("otc", "20260101", "20260201")]
    assert out == "查無符合條件的 20260101～20260201 上櫃公司庫藏股買回。"


# --- buybacks: rendering ---


def test_buybacks_code_filter_and_full_rendering(monkeypatch):
    mcp, _ = _register()
    rows = [
        _buyback(),
        _buyback(code="2317", name="鴻海", resolution_date="115/09/11", purpose="3",
                 amount_cap=Decimal("1000000000"), planned_shares=20000,
                 price_low=Decimal("150"), price_high=Decimal("160"),
                 period_start="115/09/13", period_end="115/11/12", completed="N",
                 bought_shares=None, pct_of_planned=None, bought_amount=None,
                 average_price=None, pct_of_issued=None),
    ]
    _patch_buybacks(monkeypatch, rows)
    out = _fn(mcp, "get_treasury_stock_buybacks")(code="2330")
    assert out == (
        "共有 1 筆 20260707～20261005 上市公司庫藏股買回：\n"
        "\n"
        "2330 台積電 | 決議:115/09/10 | 目的:轉讓股份予員工 | 上限:5,000,000,000元 | "
        "預定:50,000股 @900～950 | 期間:115/09/12～115/11/11 | 是否執行完畢:Y | "
        "已買回:48,000股（佔預定 96.00%，佔已發行 0.06%） 金額:45,000,000 均價:937.50\n"
    )


def test_buybacks_unfinished_reason_appended(monkeypatch):
    mcp, _ = _register()
    rows = [_buyback(completed="N", bought_shares=1000,
                     pct_of_planned=Decimal("2.00"), bought_amount=Decimal("950000"),
                     average_price=Decimal("950.00"), pct_of_issued=Decimal("0.01"),
                     unfinished_reason="市場買回價格過高")]
    _patch_buybacks(monkeypatch, rows)
    out = _fn(mcp, "get_treasury_stock_buybacks")()
    assert out.endswith(
        "是否執行完畢:N | 已買回:1,000股（佔預定 2.00%，佔已發行 0.01%） "
        "金額:950,000 均價:950.00 | 未完畢原因:市場買回價格過高\n"
    )


def test_buybacks_running_buyback_has_no_result_section(monkeypatch):
    mcp, _ = _register()
    rows = [_buyback(completed="N", bought_shares=None, pct_of_planned=None,
                     bought_amount=None, average_price=None, pct_of_issued=None)]
    _patch_buybacks(monkeypatch, rows)
    out = _fn(mcp, "get_treasury_stock_buybacks")()
    assert out.endswith("期間:115/09/12～115/11/11 | 是否執行完畢:N\n")
    assert "已買回" not in out


def test_buybacks_unknown_purpose_renders_raw_code(monkeypatch):
    mcp, _ = _register()
    _patch_buybacks(monkeypatch, [_buyback(purpose="9")])
    out = _fn(mcp, "get_treasury_stock_buybacks")()
    assert "目的:9" in out


def test_buybacks_out_of_range_offset(monkeypatch):
    mcp, _ = _register()
    _patch_buybacks(monkeypatch, [_buyback(), _buyback(code="2317", name="鴻海")])
    out = _fn(mcp, "get_treasury_stock_buybacks")(limit=1, offset=5)
    assert out == "offset=5 已超出範圍， 20260707～20261005 上市公司庫藏股買回共 2 筆。"


# --- lending & guarantees ---


@pytest.mark.parametrize(("year", "month"), [("2026", ""), ("", "5")])
def test_lending_requires_year_and_month_together(monkeypatch, year, month):
    mcp, _ = _register()
    _patch_lending(monkeypatch, "", [])
    with pytest.raises(ToolError) as exc:
        _fn(mcp, "get_company_lending_and_guarantees")(code="2317", year=year, month=month)
    assert str(exc.value) == "請同時指定 year 與 month，或兩者都留空查詢最新月份"


@pytest.mark.parametrize("month", ["13", "0"])
def test_lending_month_must_be_1_to_12(monkeypatch, month):
    mcp, _ = _register()
    _patch_lending(monkeypatch, "", [])
    with pytest.raises(ToolError) as exc:
        _fn(mcp, "get_company_lending_and_guarantees")(code="2317", year="2026", month=month)
    assert str(exc.value) == "month 必須是 1～12"


def test_lending_latest_mode_form_and_no_data(monkeypatch):
    mcp, _ = _register()
    form_calls = []
    _patch_lending(monkeypatch, "<html>查無資料</html>", [], form_calls)
    out = _fn(mcp, "get_company_lending_and_guarantees")(code="2317")
    assert form_calls == [("ajax_t05st11",
                           {"co_id": "2317", "isnew": "true", "year": "", "month": ""})]
    assert out == "查無 2317 的背書保證與資金貸放資料（該月份可能尚未申報）"


def test_lending_explicit_year_converts_to_roc_zero_padded_month(monkeypatch):
    mcp, _ = _register()
    form_calls = []
    _patch_lending(monkeypatch, "<html>查無資料</html>", [], form_calls)
    _fn(mcp, "get_company_lending_and_guarantees")(code="2317", year="2026", month="5")
    assert form_calls == [("ajax_t05st11",
                           {"co_id": "2317", "isnew": "false", "year": "115", "month": "05"})]


def test_lending_unexpected_page_raises_query_failed(monkeypatch):
    mcp, _ = _register()
    _patch_lending(monkeypatch, "<html>系統維護中</html>", [])
    with pytest.raises(ToolError) as exc:
        _fn(mcp, "get_company_lending_and_guarantees")(code="2317")
    assert str(exc.value) == (
        "查詢失敗: 公開資訊觀測站回應非預期頁面（可能暫時限制存取或頁面改版），請稍後再試"
    )


def test_lending_renders_all_tables_with_headers(monkeypatch):
    mcp, _ = _register()
    tables = [
        [["本資料由 (上市)公司提供"]],
        [["月份", "115年05月"], ["單位", "新台幣仟元"]],
        [["資金貸放餘額"], ["本月餘額", "1,000"], ["最高限額", "5,000"]],
    ]
    _patch_lending(monkeypatch, "<html/>", tables)
    out = _fn(mcp, "get_company_lending_and_guarantees")(code="2317")
    assert out == (
        "【背書保證與資金貸放餘額】\n"
        "本資料由 (上市)公司提供\n"
        "\n"
        "月份 | 115年05月\n"
        "單位 | 新台幣仟元\n"
        "\n"
        "資金貸放餘額\n"
        "本月餘額 | 1,000\n"
        "最高限額 | 5,000"
    )
