"""Contract tests for the bawan.macro (twei-merge) tool registration.

Offline: the DB points at a temp file; no live API. Replaces twei's test_server.py
(port note: stock/bawan/2026-12-17-bawan-twei-merge-plan.md Task 4) — the fastmcp
equivalent checks tool existence, naming, schemas, and empty-DB callability.
"""

from pathlib import Path

import pytest

from bawan.platform.server import build_server

MACRO_TOOLS = {
    # twei_ middle token: generic / easily-confused names (user ruling, plan §1)
    "bawan_twei_sync",
    "bawan_twei_sync_status",
    "bawan_twei_get_series",
    "bawan_twei_compare",
    "bawan_twei_latest",
    "bawan_twei_derive",
    "bawan_twei_business_cycle",
    "bawan_twei_market_valuation",
    "bawan_twei_market_sentiment",
    # direct bawan_ names: unambiguous within the 222-tool server
    "bawan_search_indicators",
    "bawan_describe_indicator",
    "bawan_export_momentum",
    "bawan_term_structure",
    "bawan_credit_conditions",
    "bawan_global_environment",
}

GET_SERIES_PARAMS = {"source", "code", "start", "end", "dims", "limit"}
DERIVE_PARAMS = {"legs", "op", "window", "weights", "threshold"}
# tools that legitimately take no parameters (twei design: whole-dashboard reads)
NO_PARAM_TOOLS = {
    "bawan_twei_sync_status",
    "bawan_twei_business_cycle",
    "bawan_export_momentum",
    "bawan_term_structure",
    "bawan_credit_conditions",
    "bawan_twei_market_valuation",
    "bawan_twei_market_sentiment",
    "bawan_global_environment",
}


def _build(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("BAWAN_MACRO_DB", str(tmp_path / "macro-test.db"))
    return build_server()


async def test_all_fifteen_macro_tools_registered(monkeypatch, tmp_path):
    mcp = _build(monkeypatch, tmp_path)
    registered = {t.name for t in await mcp.list_tools()}
    assert MACRO_TOOLS <= registered
    assert len(registered) == 237  # 222 existing + 15 macro


async def test_macro_tool_naming_convention():
    for name in MACRO_TOOLS:
        assert name.startswith("bawan_"), name
        assert "twei" in name or name in {
            "bawan_search_indicators",
            "bawan_describe_indicator",
            "bawan_export_momentum",
            "bawan_term_structure",
            "bawan_credit_conditions",
            "bawan_global_environment",
        }, name


@pytest.mark.parametrize("name", sorted(MACRO_TOOLS))
async def test_macro_tool_has_description_and_parameters(name, monkeypatch, tmp_path):
    server = _build(monkeypatch, tmp_path)
    tool = await server.get_tool(name)
    assert tool is not None, name
    assert tool.description and len(tool.description) > 20, name
    params = set(tool.parameters.get("properties", {}))
    if name == "bawan_twei_get_series":
        assert GET_SERIES_PARAMS <= params, (name, params)
    elif name == "bawan_twei_derive":
        assert DERIVE_PARAMS <= params, (name, params)
    elif name == "bawan_twei_sync":
        assert params == {"sources"}, (name, params)
    elif name in NO_PARAM_TOOLS:
        assert params == set(), (name, params)
    else:
        assert params, name  # every remaining tool exposes at least one documented parameter


async def test_offline_tools_answer_on_empty_db(monkeypatch, tmp_path):
    mcp = _build(monkeypatch, tmp_path)
    result = await mcp.call_tool("bawan_twei_sync_status", {})
    assert not result.is_error
    result = await mcp.call_tool("bawan_search_indicators", {"query": "出口"})
    assert not result.is_error
    result = await mcp.call_tool("bawan_twei_latest", {"limit": 5})
    assert not result.is_error
    result = await mcp.call_tool("bawan_twei_get_series", {"source": "cbc", "code": "NOPE"})
    assert not result.is_error