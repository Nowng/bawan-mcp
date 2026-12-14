"""prompts.register_all_prompts 的單元測試（不打網路）。

prompts/ 下每個模組放一個 prompt（唯一的公開函式：名稱＝prompt 名稱、docstring＝說明、參數＝引數），
自動發現註冊，server.py 不再逐一列出。prompt 的 tags 由它點名的工具（`get_xxx(...)`）的來源算出，
依來源開關工具時（tools.show_only_sources）prompt 才會跟著它的工具走。
"""
# P3d port: verbatim from TWSEMCPServer/tests/unit/test_prompt_registration_unit.py (spec node bawan.prompts.registry).
# Import adaptations per bawan/p3d-porting-contract.md §1; all other lines identical.

import importlib
import inspect
import types

import pytest
from fastmcp import FastMCP

from bawan import prompts  # R6: reference's `import prompts`; from-form per ruff PLR0402
from bawan.platform.server import build_server

pytestmark = pytest.mark.offline

# What clients see: renaming a prompt breaks whoever picks it by name.
PROMPT_NAMES = {
    "stock_trend_analysis_prompt", "foreign_investment_analysis", "market_hotspot_monitoring",
    "dividend_investment_strategy", "investment_screening", "taifex_derivatives", "institutional_flow",
    "company_fundamental_healthcheck", "pre_trade_risk_scan",
}


@pytest.fixture
async def registered():
    """R6 adaptation: TWSE's live-server fixture (``asyncio.run(server.mcp.list_prompts())``)
    becomes ``build_server()`` + ``await mcp.list_prompts()`` (asyncio_mode = "auto")."""
    mcp = build_server()
    return {p.name: p for p in await mcp.list_prompts()}


def test_every_prompt_module_is_registered(registered):
    """R6 adaptation: the server ALSO exposes the 3 workflow prompts (bawan/platform/prompts.py),
    so the 9 template names are a subset, not equality; the workflows live outside bawan/prompts/."""
    assert PROMPT_NAMES <= set(registered)
    assert len(prompts.discover_prompt_modules()) == len(PROMPT_NAMES)


def test_a_prompt_is_its_module_s_function(registered):
    """名稱、說明、引數都直接來自函式本身."""
    for module_path in prompts.discover_prompt_modules():
        fn = prompts.prompt_of(importlib.import_module(module_path))
        prompt = registered[fn.__name__]
        assert prompt.description == inspect.getdoc(fn), module_path
        assert [a.name for a in prompt.arguments] == list(inspect.signature(fn).parameters), module_path


@pytest.mark.xfail(strict=True, reason=(
    "P3d contract §5 documented delta (impl-map R6): TWSE expects pre_trade_risk_scan tags "
    "{twse,tpex,mops}, but bawan's domain-granular SOURCE_TAGS tag the refs "
    "get_company_board_shareholdings/get_company_insider_holding_changes via bawan.chips "
    "{tdcc,twse,tpex,mops} (registry.py:57), so the union gains tdcc. taifex_derivatives "
    "{taifex} and institutional_flow {twse,tpex,taifex,mops,tdcc} match TWSE. Expected values "
    "kept per §5 — do NOT edit; delta documented in the P3d Task B report."
))
def test_prompt_tags_come_from_the_tools_they_name(registered):
    assert registered["taifex_derivatives"].tags == {"taifex"}
    assert registered["institutional_flow"].tags == {"twse", "tpex", "taifex", "mops", "tdcc"}
    assert registered["pre_trade_risk_scan"].tags == {"twse", "tpex", "mops"}


def test_tags_are_the_union_of_the_named_tools_sources():
    tool_tags = {"get_a": frozenset({"twse"}), "get_b": frozenset({"twse", "tpex"}), "get_c": frozenset({"taifex"})}
    text = "先呼叫 `get_a()`，再 `get_b(code=\"2330\")`；get_c 沒有反引號、不算點名。"
    assert prompts.prompt_tags(text, tool_tags) == {"twse", "tpex"}
    assert prompts.prompt_tags("沒有點名任何工具", tool_tags) == frozenset()


def test_naming_an_unregistered_tool_is_an_error():
    with pytest.raises(LookupError, match=r"\['get_gone'\]"):
        prompts.prompt_tags("`get_a()` `get_gone()`", {"get_a": frozenset({"twse"})})


def test_registration_stops_on_a_prompt_naming_an_unregistered_tool():
    with pytest.raises(LookupError, match=r"prompts\.\w+: prompt names tools that are not registered"):
        prompts.register_all_prompts(FastMCP("probe"), {})


def _module(code: str) -> types.ModuleType:
    module = types.ModuleType("prompts.probe")
    exec(code, module.__dict__)
    return module


def test_a_prompt_module_defines_exactly_one_public_function():
    assert prompts.prompt_of(_module("from textwrap import dedent\ndef _helper(): pass\ndef p() -> str: return ''")).__name__ == "p"
    with pytest.raises(ImportError, match="exactly one public function"):
        prompts.prompt_of(_module("x = 1"))
    with pytest.raises(ImportError, match=r"\['p', 'q'\]"):
        prompts.prompt_of(_module("def p() -> str: return ''\ndef q() -> str: return ''"))
