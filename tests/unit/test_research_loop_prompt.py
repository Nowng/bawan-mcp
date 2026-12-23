"""Tests for the `run_research_loop` prompt (RD-Agent B3 port).

Mirrors `test_platform_prompts.py`'s registration pattern: monkeypatch the
module's own private probe alias rather than uninstalling anything.
"""
from fastmcp import FastMCP

from bawan.platform import prompts


async def test_register_attaches_all_four_when_extra_available(monkeypatch):
    monkeypatch.setattr(prompts, "_backtesting_extra_available", lambda: True)
    mcp = FastMCP("test")

    prompts.register(mcp)

    registered = await mcp.list_prompts()
    names = {p.name for p in registered}
    assert names == {
        "analyze_stock",
        "review_portfolio",
        "run_backtest_workflow",
        "run_research_loop",
    }


async def test_register_skips_gated_prompts_when_extra_unavailable(monkeypatch):
    monkeypatch.setattr(prompts, "_backtesting_extra_available", lambda: False)
    mcp = FastMCP("test")

    prompts.register(mcp)

    registered = await mcp.list_prompts()
    names = {p.name for p in registered}
    assert names == {"analyze_stock", "review_portfolio"}


async def test_run_research_loop_references_real_tool_names():
    text = await prompts.run_research_loop("tsla", "動能策略在科技股優於大盤")
    assert "TSLA" in text
    assert "動能策略在科技股優於大盤" in text
    # The loop's backbone tools must all appear verbatim (anti-hallucination
    # guard: the model should never have to guess a tool name).
    for tool_name in (
        "research_loop_create_experiment",
        "backtesting_list_strategies",
        "backtesting_run_backtest",
        "backtesting_optimize_strategy",
        "backtesting_export_signals",
        "factor_ic",
        "factor_quantile_returns",
        "factor_turnover",
        "backtesting_generate_report",
        "research_loop_record_finding",
        "research_loop_update_experiment",
    ):
        assert tool_name in text
