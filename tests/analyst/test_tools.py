"""Tests for bawan.analyst tools: registration, Chinese formatting, miss path.

Offline: fixture-driven (no network). The registered tool closure is exercised
through its extracted core (get_consensus_text) plus a FastMCP registration check.
"""

import json
import re
from pathlib import Path

import pytest
from fastmcp import FastMCP

from bawan.analyst import register_tools
from bawan.analyst.tools import format_consensus, get_consensus_text
from bawan.platform.errors import InvalidArgument
from bawan.platform.registry import RegisteredTools, ToolRegistrar, source_tags
from bawan.sources.yahoo_analyst.client import parse_consensus

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "yahoo_analyst"


def _consensus(name: str = "quoteSummary_2330_tw.json", symbol: str = "2330.TW"):
    payload = json.loads((FIXTURES / name).read_text(encoding="utf-8"))
    return parse_consensus(payload, symbol)


class _FakeClient:
    """Stands in for YahooAnalystClient; returns a canned result."""

    def __init__(self, result):
        self._result = result

    def get_consensus(self, symbol: str):
        return self._result


# ---------------------------------------------------------------- registration


def test_tool_registered_with_yahoo_tag():
    mcp = FastMCP("analyst-test")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=source_tags("bawan.analyst"), registered=registered)
    register_tools(registrar, client=_FakeClient(_consensus()))
    assert "get_analyst_consensus" in registered.tags
    assert registered.tags["get_analyst_consensus"] == frozenset({"yahoo"})


async def test_tool_description_and_params():
    mcp = FastMCP("analyst-test")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=source_tags("bawan.analyst"), registered=registered)
    register_tools(registrar, client=_FakeClient(_consensus()))
    tool = await mcp.get_tool("get_analyst_consensus")
    assert tool is not None
    assert tool.description and len(tool.description) > 20
    assert set(tool.parameters.get("properties", {})) == {"symbol"}


# ---------------------------------------------------------------- format_consensus


def test_format_consensus_chinese_and_complete():
    text = format_consensus(_consensus())
    # 來源標註＋第三方聲明
    assert "Yahoo Finance" in text
    assert "第三方彙總" in text
    # 覆蓋人數、評等（中文映射，不得洩漏原始英文 key）
    assert "35" in text
    assert "強烈買進" in text
    assert "strong_buy" not in text
    assert "recommendation" not in text.lower()
    # 目標價與 EPS 數字（quantize 到小數第二位）
    assert "3422.71" in text  # targetMeanPrice
    assert "3358.00" in text  # targetMedianPrice
    assert "33.14" in text  # 0q EPS avg
    assert "2120" in text  # currentPrice
    assert "+61.4" in text  # 隱含空間 (3422.7144/2120-1)
    # 快照/查詢時間
    assert re.search(r"\d{4}-\d{2}-\d{2}", text)


def test_format_consensus_tolerates_missing_fields():
    """缺欄位（全 None）不得抛錯、不得補 0：只輸出有資料的行＋來源標註。"""
    c = _consensus("quoteSummary_3529_two.json", "3529.TWO")
    text = format_consensus(c)
    assert "Yahoo Finance" in text
    assert "3792.86" in text  # 3529.TWO targetMeanPrice


# ---------------------------------------------------------------- miss path


def test_miss_raises_invalid_argument():
    with pytest.raises(InvalidArgument, match="Yahoo 查無此代號"):
        get_consensus_text(_FakeClient(None), "9999")


def test_blank_symbol_rejected():
    with pytest.raises(InvalidArgument, match="股票代號"):
        get_consensus_text(_FakeClient(_consensus()), "   ")
