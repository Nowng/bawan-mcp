"""Contract tests for the TDCC shareholding-distribution tool (node ``bawan.chips.shareholding-distribution``).

Pins the reference behaviour of TWSEMCPServer/tools/tdcc/shareholding_distribution.py: the
``MAX_WEEKS`` / ``MAX_CACHED_WEEKS`` / ``TREND_BUDGET`` budgets, the 1–17 ``LEVELS`` labels and the
大戶／散戶 level tuples, the ``Field(ge=1, le=MAX_WEEKS)`` weeks constraint, the byte-exact latest-week
table (``summarize``) and weekly trend (``format_trend``), the weeks==1-vs-trend branch, the bounded
``week_cache`` (FIFO eviction + lock) and the 查無 message. Offline: stub clients replay a canned
TDCC open-data CSV (weeks==1) and the qryStock form/result HTML (weeks>1) through the real gateways.
"""

import asyncio
from decimal import Decimal
from pathlib import Path
from typing import List

import pytest
from fastmcp import FastMCP

from bawan.chips import shareholding_distribution
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.tdcc.levels import LevelHolding

TOOL_NAME = "get_shareholding_distribution"


class CsvStub:
    """Serves one canned open-data CSV body for every fetch_bytes (the weeks==1 path)."""

    def __init__(self, payload: bytes):
        self._payload = payload
        self.calls: List[dict] = []

    def fetch_bytes(self, url, **kwargs):
        self.calls.append({"url": url, **kwargs})
        return self._payload


class SeqStub:
    """Replays the given bodies in order (the last repeats); records every fetch_bytes call."""

    def __init__(self, *responses: bytes):
        self._responses = list(responses)
        self.calls: List[dict] = []

    def fetch_bytes(self, url, **kwargs):
        self.calls.append({"url": url, **kwargs})
        return self._responses.pop(0) if len(self._responses) > 1 else self._responses[-1]


class TrendStub:
    """Serves the form page on GET and one canned result per POST (the weeks>1 path); counts POSTs."""

    def __init__(self, form: bytes, results: List[bytes]):
        self._form = form
        self._results = list(results)
        self.calls: List[dict] = []
        self._post_i = 0

    def fetch_bytes(self, url, **kwargs):
        self.calls.append({"url": url, **kwargs})
        if kwargs.get("method") == "POST":
            body = self._results[self._post_i]
            self._post_i += 1
            return body.encode("utf-8")
        return self._form.encode("utf-8")

    @property
    def posts(self):
        return [c for c in self.calls if c.get("method") == "POST"]


def _register(client):
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"tdcc"}), registered=registered)
    shareholding_distribution.register_tools(registrar, client=client)
    return mcp, registered


def _tool(mcp, name):
    return asyncio.run(mcp.get_tool(name))


def _fn(mcp, name):
    return _tool(mcp, name).fn


# ---- input fixtures (identical to the reference-capture generator, so expected outputs match) ----

CSV = "\n".join([
    "資料日期,證券代號,持股分級,人數,股數,占集保庫存數比例%",
    "20261008,2330  ,1,2459344,287438824,1.10",
    "20261008,2330  ,2,1000000,500000000,2.00",
    "20261008,2330  ,3,500000,400000000,1.50",
    "20261008,2330  ,15,1482,21987181886,84.78",
    "20261008,2330  ,17,3007088,25932370067,100.00",
]).encode("utf-8-sig")

EMPTY_CSV = ("資料日期,證券代號,持股分級,人數,股數,占集保庫存數比例%\n"
             "20261008,9999  ,1,1,1,1.00\n").encode("utf-8-sig")

LEVELS_SET = [
    LevelHolding(1, 2459344, 287438824, Decimal("1.10")),
    LevelHolding(2, 1000000, 500000000, Decimal("2.00")),
    LevelHolding(3, 500000, 400000000, Decimal("1.50")),
    LevelHolding(15, 1482, 21987181886, Decimal("84.78")),
    LevelHolding(17, 3007088, 25932370067, Decimal("100.00")),
]
LEVELS_W2 = [
    LevelHolding(1, 2400000, 280000000, Decimal("1.05")),
    LevelHolding(2, 980000, 490000000, Decimal("1.95")),
    LevelHolding(3, 490000, 390000000, Decimal("1.45")),
    LevelHolding(15, 1400, 21000000000, Decimal("84.00")),
    LevelHolding(17, 2990000, 25800000000, Decimal("100.00")),
]

_HEADER_ROW = ("<tr><th>序</th><th>持股/單位數分級</th><th>人數</th><th>股數/單位數</th>"
               "<th>占集保庫存數比例 (%)</th></tr>")


def _result_table(rows):
    body = "".join(
        f"<tr><td>{seq}</td><td>{label}</td><td>{people}</td><td>{shares}</td><td>{pct}</td></tr>"
        for seq, label, people, shares, pct in rows
    )
    return "<table>" + _HEADER_ROW + body + "</table>"


def _table_for(rows_set):
    body = [(level, f"L{level}", f"{people:,}", f"{shares:,}", pct) for level, people, shares, pct in rows_set]
    body.append((17, "合計", "3,007,088", "25,932,370,067", "100.00"))
    return _result_table(body)


T1 = _table_for([(1, 2459344, 287438824, "1.10"), (2, 1000000, 500000000, "2.00"),
                 (3, 500000, 400000000, "1.50"), (15, 1482, 21987181886, "84.78")])
T2 = _table_for([(1, 2400000, 280000000, "1.05"), (2, 980000, 490000000, "1.95"),
                 (3, 490000, 390000000, "1.45"), (15, 1400, 21000000000, "84.00")])
FORM = ('<html><body><form method="post" action="/portal/zh/smWeb/qryStock">'
        '<input type="hidden" name="SYNCHRONIZER_TOKEN" value="tok-1">'
        '<input type="hidden" name="firDate" value="20261008">'
        '<select name="scaDate">'
        '<option value="20261008">2026-10-08</option>'
        '<option value="20261001">2026-10-01</option>'
        '</select><input type="submit" name="method" value="submit"></form></body></html>')
R1 = '<input type="hidden" name="SYNCHRONIZER_TOKEN" value="tok-2">' + T1
R2 = '<input type="hidden" name="SYNCHRONIZER_TOKEN" value="tok-3">' + T2
NO_DATA = ('<input type="hidden" name="SYNCHRONIZER_TOKEN" value="tok-2"><table>'
           + _HEADER_ROW + "<tr><td>查無此資料</td></tr></table>")


# ---- expected outputs (reference-capture generator: computed from the reference module's own formatting) ----

LATEST_OUT = (
    "【2330 集保戶股權分散表】資料日期: 2026-10-08\n"
    "1-999股: 人數 2,459,344 | 股數 287,438,824 | 占比 1.10%\n"
    "1-5張: 人數 1,000,000 | 股數 500,000,000 | 占比 2.00%\n"
    "5-10張: 人數 500,000 | 股數 400,000,000 | 占比 1.50%\n"
    "1000張以上: 人數 1,482 | 股數 21,987,181,886 | 占比 84.78%\n"
    "合計: 人數 3,007,088 | 股數 25,932,370,067 | 占比 100.00%\n"
    "\n"
    "千張大戶（1000張以上）: 84.78%（1,482 人）| "
    "400張以上大戶: 84.78%（1,482 人）| "
    "10張以下散戶: 4.60%（3,959,344 人）"
)

TREND_OUT = (
    "【2330 集保股權分散週趨勢】（共 2 週，由新到舊；pp＝百分點）\n"
    "\n"
    "2026-10-08 | 總人數 3,007,088 | 千張大戶 84.78%（1,482 人）| "
    "400張以上 84.78%（1,482 人）| 10張以下 4.60%（3,959,344 人） | "
    "較前週: 千張大戶 +0.78pp（+82 人）、400張以上 +0.78pp、"
    "10張以下 +0.15pp（+89,344 人）\n"
    "2026-10-01 | 總人數 3,007,088 | 千張大戶 84.00%（1,400 人）| "
    "400張以上 84.00%（1,400 人）| 10張以下 4.45%（3,870,000 人）"
)

SKIPPED_OUT = (
    "【2330 集保股權分散週趨勢】（共 2 週，由新到舊；pp＝百分點）\n"
    "\n"
    "2026-10-08 | 總人數 3,007,088 | 千張大戶 84.78%（1,482 人）| "
    "400張以上 84.78%（1,482 人）| 10張以下 4.60%（3,959,344 人） | "
    "較 09-24: 千張大戶 +0.00pp（+0 人）、400張以上 +0.00pp、"
    "10張以下 +0.00pp（+0 人）\n"
    "2026-09-24 | 總人數 3,007,088 | 千張大戶 84.78%（1,482 人）| "
    "400張以上 84.78%（1,482 人）| 10張以下 4.60%（3,959,344 人）"
)

MISSING = "查無證券代號 2330 的集保股權分散資料"

FORM3 = FORM.replace(
    '<option value="20261001">2026-10-01</option>',
    '<option value="20261001">2026-10-01</option><option value="20260924">2026-09-24</option>',
)
R3 = '<input type="hidden" name="SYNCHRONIZER_TOKEN" value="tok-4">' + T1


# --- registration & schema ---


def test_registers_the_tool_with_the_tdcc_tag():
    _, registered = _register(CsvStub(CSV))
    assert set(registered.tags) == {TOOL_NAME}
    assert registered.tags[TOOL_NAME] == frozenset({"tdcc"})
    assert registered.structured == set()


def test_tool_schema_pins_code_and_weeks():
    mcp, _ = _register(CsvStub(CSV))
    props = _tool(mcp, TOOL_NAME).parameters["properties"]
    assert set(props) == {"code", "weeks"}
    assert props["code"]["type"] == "string"
    assert props["weeks"]["type"] == "integer"
    assert props["weeks"]["default"] == 1
    assert props["weeks"]["minimum"] == 1
    assert props["weeks"]["maximum"] == 13  # Field(ge=1, le=MAX_WEEKS), MAX_WEEKS == 13


# --- module constants ---


def test_budget_constants():
    assert shareholding_distribution.MAX_WEEKS == 13
    assert shareholding_distribution.MAX_CACHED_WEEKS == 2048
    assert shareholding_distribution.TREND_BUDGET == 90


def test_levels_table_and_holder_groups():
    levels = shareholding_distribution.LEVELS
    assert len(levels) == 17
    assert levels[1] == "1-999股" and levels[15] == "1000張以上"
    assert levels[16] == "差異數調整" and levels[17] == "合計"
    assert shareholding_distribution.BIG_HOLDER_LEVELS == (15,)
    assert shareholding_distribution.BIG_HOLDER_400_LEVELS == (12, 13, 14, 15)
    assert shareholding_distribution.SMALL_HOLDER_LEVELS == (1, 2, 3)


# --- weeks == 1: the latest-week table ---


def test_latest_week_renders_byte_exact():
    client = CsvStub(CSV)
    mcp, _ = _register(client)
    assert _fn(mcp, TOOL_NAME)(code="2330") == LATEST_OUT
    assert len(client.calls) == 1
    call = client.calls[0]
    assert call["url"] == "https://opendata.tdcc.com.tw/getOD.ashx?id=1-5"
    assert call["timeout"] == 60 and call["cache_ttl"] == 3600


def test_latest_week_strips_the_code():
    mcp, _ = _register(CsvStub(CSV))
    assert _fn(mcp, TOOL_NAME)(code="  2330  ") == LATEST_OUT


def test_latest_week_missing_code_says_查無():
    mcp, _ = _register(CsvStub(EMPTY_CSV))
    assert _fn(mcp, TOOL_NAME)(code="2330") == MISSING


# --- weeks > 1: the weekly trend ---


def test_trend_renders_byte_exact_and_chains_tokens():
    client = TrendStub(FORM, [R1, R2])
    mcp, _ = _register(client)
    assert _fn(mcp, TOOL_NAME)(code="2330", weeks=2) == TREND_OUT
    assert len(client.posts) == 2
    first, second = (p["data"] for p in client.posts)
    assert first["SYNCHRONIZER_TOKEN"] == "tok-1"  # the token the form page issued
    assert first["scaDate"] == "20261008" and first["sqlMethod"] == "StockNo"
    assert first["stockNo"] == "2330" and first["firDate"] == "20261008"
    assert second["SYNCHRONIZER_TOKEN"] == "tok-2"  # the token the first reply issued
    assert second["scaDate"] == "20261001"


def test_trend_all_weeks_missing_says_查無():
    mcp, _ = _register(TrendStub(FORM, [NO_DATA, NO_DATA]))
    assert _fn(mcp, TOOL_NAME)(code="2330", weeks=2) == MISSING


def test_trend_skips_missing_week_and_names_the_week():
    mcp, _ = _register(TrendStub(FORM3, [R1, NO_DATA, R3]))
    assert _fn(mcp, TOOL_NAME)(code="2330", weeks=3) == SKIPPED_OUT


def test_week_cache_evicts_fifo(monkeypatch):
    # The cache is process-lifetime and bounded; shrink it so a 2-week trend evicts its first entry.
    monkeypatch.setattr(shareholding_distribution, "MAX_CACHED_WEEKS", 1)
    client = TrendStub(FORM, [R1, R2])
    mcp, _ = _register(client)
    assert _fn(mcp, TOOL_NAME)(code="2330", weeks=2) == TREND_OUT
    assert len(client.posts) == 2
