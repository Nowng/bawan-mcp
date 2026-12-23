"""Proves the B1 availability contract: research_loop registers unconditionally
(no `[backtesting]`-style extra gate -- pure SQLAlchemy + stdlib) with honest
write annotations, and the registry sees the domain with an empty source-tag set.

The plain module-level imports below (registry, tools, service, db) are
themselves part of the proof: the import graph never touches vectorbt, so this
file behaves identically on a base install with zero backtesting extras.
"""

from fastmcp import FastMCP

from bawan.platform.registry import ToolRegistrar, discover_tool_modules, source_tags
from bawan.research_loop import tools

TOOL_NAMES = {
    "research_loop_create_experiment",
    "research_loop_list_experiments",
    "research_loop_update_experiment",
    "research_loop_record_finding",
}


def test_domain_is_discovered():
    assert "bawan.research_loop" in discover_tool_modules()


def test_source_tags_is_the_empty_set():
    # scheduler precedent: an empty tag set IS the declaration -- the domain
    # only reads/writes local bawan.db and no external data source.
    assert source_tags("bawan.research_loop") == frozenset()


async def test_registers_four_write_tools_without_any_extra_gate():
    mcp = FastMCP("test")
    registrar = ToolRegistrar(mcp, tags=source_tags("bawan.research_loop"))
    tools.configure(None)  # registration needs no live service
    tools.register(registrar)

    registered = await mcp.list_tools()
    assert {tool.name for tool in registered} == TOOL_NAMES
    for tool in registered:
        assert tool.annotations.read_only_hint is False
