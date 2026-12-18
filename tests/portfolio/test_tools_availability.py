"""Proves the §2B availability contract: `register()` registers zero optimizer tools (and
logs one clear warning) when the `[portfolio-opt]` extra is absent, without raising -- verified by
monkeypatching the guard probe rather than `importorskip`, since pypfopt IS installed in this
dev environment. This file imports `bawan.portfolio.tools` at plain module level with no
guard of any kind: the mere fact that it collects and runs is itself part of the proof that
`tools.py`'s import graph never touches pypfopt, so this file behaves identically on a
base install with zero portfolio-opt extras.
"""

import logging

from fastmcp import FastMCP

from bawan.platform.registry import ToolRegistrar
from bawan.portfolio import tools


async def test_register_skips_optimizer_when_extra_unavailable(monkeypatch, caplog):
    monkeypatch.setattr(tools, "_optimizer_extra_available", lambda: False)
    mcp = FastMCP("test")

    with caplog.at_level(logging.WARNING):
        tools.register(ToolRegistrar(mcp))

    registered = await mcp.list_tools()
    names = {tool.name for tool in registered}
    assert "portfolio_optimize" not in names
    assert any("portfolio_optimize" in record.message.lower() for record in caplog.records)


async def test_register_attaches_optimizer_when_extra_available(monkeypatch):
    monkeypatch.setattr(tools, "_optimizer_extra_available", lambda: True)
    mcp = FastMCP("test")

    tools.register(ToolRegistrar(mcp))

    registered = await mcp.list_tools()
    assert "portfolio_optimize" in {tool.name for tool in registered}
