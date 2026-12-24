"""Contract tests for the bawan.macro (twei-merge) tool registration.

Offline: the DB points at a temp file; no live API. Replaces twei's test_server.py
(port note: stock/bawan/2026-12-17-bawan-twei-merge-plan.md Task 4) — the fastmcp
equivalent checks tool existence, naming, schemas, and empty-DB callability.
"""

from pathlib import Path

import pytest

from bawan.platform.server import build_server

MACRO_TOOLS = {
    # unified macro_ prefix (user ruling m15163; supersedes m14535 bawan_twei_ infix)
    "macro_sync",
    "macro_sync_status",
    "macro_get_series",
    "macro_compare",
    "macro_latest",
    "macro_derive",
    "macro_business_cycle",
    "macro_market_valuation",
    "macro_market_sentiment",
    "macro_search_indicators",
    "macro_describe_indicator",
    "macro_export_momentum",
    "macro_term_structure",
    "macro_credit_conditions",
    "macro_global_environment",
}

GET_SERIES_PARAMS = {"source", "code", "start", "end", "dims", "limit"}
DERIVE_PARAMS = {"legs", "op", "window", "weights", "threshold"}
# tools that legitimately take no parameters (twei design: whole-dashboard reads)
NO_PARAM_TOOLS = {
    "macro_sync_status",
    "macro_business_cycle",
    "macro_export_momentum",
    "macro_term_structure",
    "macro_credit_conditions",
    "macro_market_valuation",
    "macro_market_sentiment",
    "macro_global_environment",
}


def _build(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("BAWAN_MACRO_DB", str(tmp_path / "macro-test.db"))
    return build_server()


async def test_all_fifteen_macro_tools_registered(monkeypatch, tmp_path):
    mcp = _build(monkeypatch, tmp_path)
    registered = {t.name for t in await mcp.list_tools()}
    assert MACRO_TOOLS <= registered
    assert (
        len(registered) == 278
    )  # 222 existing + 15 macro + 2 TA-Lib + 2 price-history (Phase 1) + 1 resample (§2C) + 1 portfolio_optimize (§2B) + 4 scheduler (§3D) + 3 options (§3c) + 1 options_iv_surface_live (§3C follow-up) + 3 factor (§15) + 1 symbols (rtk A1) + 1 generate_report (rtk A4) + 4 research_loop (rtk B1) + 1 export_signals (rtk B2) + 3 portfolio risk persistence (snapshot save / alerts list / ack) + 1 analyst (get_analyst_consensus) + 1 options_compute_payoffs (P1 roadmap Task 1) + 1 technical_detect_patterns (P1 roadmap Task 2) + 1 post_market_briefing (P1 roadmap Task 3) + 1 backtesting_from_screener (P1 roadmap Task 4) + 1 get_pe_river_chart (P2 roadmap Task 1) + 1 get_company_health_check (P2 roadmap Task 2) + 3 portfolio_price_alert_* (P2 roadmap Task 3) + 1 price_alert_check (P2 roadmap Task 4) + 1 screening_run_custom (P2 roadmap Task 6)


async def test_macro_tool_naming_convention():
    for name in MACRO_TOOLS:
        assert name.startswith("macro_"), name


@pytest.mark.parametrize("name", sorted(MACRO_TOOLS))
async def test_macro_tool_has_description_and_parameters(name, monkeypatch, tmp_path):
    server = _build(monkeypatch, tmp_path)
    tool = await server.get_tool(name)
    assert tool is not None, name
    assert tool.description and len(tool.description) > 20, name
    params = set(tool.parameters.get("properties", {}))
    if name == "macro_get_series":
        assert GET_SERIES_PARAMS <= params, (name, params)
    elif name == "macro_derive":
        assert DERIVE_PARAMS <= params, (name, params)
    elif name == "macro_sync":
        assert params == {"sources"}, (name, params)
    elif name in NO_PARAM_TOOLS:
        assert params == set(), (name, params)
    else:
        assert params, name  # every remaining tool exposes at least one documented parameter


async def test_offline_tools_answer_on_empty_db(monkeypatch, tmp_path):
    mcp = _build(monkeypatch, tmp_path)
    result = await mcp.call_tool("macro_sync_status", {})
    assert not result.is_error
    result = await mcp.call_tool("macro_search_indicators", {"query": "出口"})
    assert not result.is_error
    result = await mcp.call_tool("macro_latest", {"limit": 5})
    assert not result.is_error
    result = await mcp.call_tool("macro_get_series", {"source": "cbc", "code": "NOPE"})
    assert not result.is_error
