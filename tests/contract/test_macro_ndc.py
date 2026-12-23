"""Contract tests for the macro NDC indicator tool group (D8, node ``bawan.marketdata.macro-ndc-indicators``).

Offline: no MCP server process, no live API. Registration is inspected through a real ``ToolRegistrar``
over ``FastMCP`` (``RegisteredTools`` collects the tool names); the render path runs against a scripted
local server (``tests.helpers.scripted_server``) with the B5 NDC source URLs monkeypatched to it.
Verifies the faithful port of ``TWSEMCPServer/tools/macro/ndc_indicators.py`` (2 tools).
"""

import asyncio
import io
import zipfile

from fastmcp import FastMCP

from bawan.market_data.macro import ndc_indicators as macro_ndc
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.ndc import indicators as ndc_source
from bawan.sources.ndc.indicators import MonthlyTable, MonthRow
from tests.helpers import scripted_server

# --- canned NDC payloads (reference shapes: 6099 zip of CSVs; 6100 CSV Date,PMI,NMI) ---

SIGNAL_CSV = (
    "Date,景氣對策信號綜合分數,景氣對策信號\n"
    "202607,35,黃紅\n"
    "202608,33,黃紅\n"
    "202609,,\n"  # latest month not yet published -> "" -> None -> "-"
)
LEADING_CSV = "Date,領先指標綜合指數\n202608,140.58\n"
PMI_CSV = "Date,PMI,NMI\n202608,61.2,55.0\n202609,63.4,56.9\n"


def _cycle_zip(*members):
    """A 6099-shaped zip: UTF-8 (BOM) CSVs keyed by their CYCLE_TABLES file name."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, text in members:
            zf.writestr(name, text.encode("utf-8-sig"))
    return buf.getvalue()


class _StubClient:
    """Registration never issues HTTP; a stub keeps the registration tests offline."""

    def fetch_bytes(self, *args, **kwargs):
        raise AssertionError("no HTTP expected during registration")


# --- registration (EARS: two tools, text-only, tagged) ---


def test_module_registers_both_tools():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"ndc"}), registered=registered)
    macro_ndc.register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == {"get_business_cycle_indicators", "get_taiwan_pmi"}  # names + count
    assert registered.tags["get_business_cycle_indicators"] == frozenset({"ndc"})  # tags applied
    assert registered.structured == set()  # str tools -> output_schema=None (text-only)


# --- format_monthly_table (pure: last N months, newest first, blank for unpublished) ---


def test_format_monthly_table_newest_first_and_blank():
    table = MonthlyTable(
        columns=("PMI", "NMI"),
        rows=[
            MonthRow(year=2026, month=8, values=("60.1", "55.2")),
            MonthRow(year=2026, month=9, values=("63.4", "56.9")),
            MonthRow(year=2026, month=10, values=(None, "57.0")),
        ],
    )
    out = macro_ndc.format_monthly_table(table, 2, "測試")
    assert out == (
        "【測試】（最近 2 個月，空白表示尚未公布）\n"
        "2026-10 | PMI:- | NMI:57.0\n"  # newest first; None -> "-"
        "2026-09 | PMI:63.4 | NMI:56.9"  # months=2 slices the last two rows
    )


# --- render path through the tools (scripted NDC server) ---


def test_business_cycle_renders_signal_table(monkeypatch):
    body = _cycle_zip(("景氣指標與燈號.csv", SIGNAL_CSV))
    with scripted_server((200, body, "application/zip")) as (base, _srv):
        monkeypatch.setattr(ndc_source, "BUSINESS_CYCLE_ZIP_URL", f"{base}/cycle.zip")
        client = TWSEAPIClient(base_url=base, user_agent="test")
        mcp = FastMCP("t")
        macro_ndc.register_tools(ToolRegistrar(mcp, tags=frozenset({"ndc"})), client=client)
        text = asyncio.run(
            mcp.call_tool("get_business_cycle_indicators", {"months": 2})
        ).content[0].text
    assert text == (
        "【國發會 景氣指標與燈號】（最近 2 個月，空白表示尚未公布）\n"
        "2026-09 | 景氣對策信號綜合分數:- | 景氣對策信號:-\n"
        "2026-08 | 景氣對策信號綜合分數:33 | 景氣對策信號:黃紅"
    )


def test_business_cycle_table_selector_picks_other_csv(monkeypatch):
    body = _cycle_zip(
        ("景氣指標與燈號.csv", SIGNAL_CSV),
        ("領先指標構成項目.csv", LEADING_CSV),
    )
    with scripted_server((200, body, "application/zip")) as (base, _srv):
        monkeypatch.setattr(ndc_source, "BUSINESS_CYCLE_ZIP_URL", f"{base}/cycle.zip")
        client = TWSEAPIClient(base_url=base, user_agent="test")
        mcp = FastMCP("t")
        macro_ndc.register_tools(ToolRegistrar(mcp, tags=frozenset({"ndc"})), client=client)
        text = asyncio.run(
            mcp.call_tool("get_business_cycle_indicators", {"months": 1, "table": "leading"})
        ).content[0].text
    assert text == (
        "【國發會 領先指標構成項目】（最近 1 個月，空白表示尚未公布）\n"
        "2026-08 | 領先指標綜合指數:140.58"
    )


def test_pmi_renders_newest_first(monkeypatch):
    with scripted_server((200, PMI_CSV.encode("utf-8-sig"), "text/csv")) as (base, _srv):
        monkeypatch.setattr(ndc_source, "PMI_CSV_URL", f"{base}/pmi.csv")
        client = TWSEAPIClient(base_url=base, user_agent="test")
        mcp = FastMCP("t")
        macro_ndc.register_tools(ToolRegistrar(mcp, tags=frozenset({"ndc"})), client=client)
        text = asyncio.run(mcp.call_tool("get_taiwan_pmi", {"months": 2})).content[0].text
    assert text == (
        "【臺灣採購經理人指數（PMI 製造業／NMI 非製造業）】（最近 2 個月，空白表示尚未公布）\n"
        "2026-09 | PMI:63.4 | NMI:56.9\n"
        "2026-08 | PMI:61.2 | NMI:55.0"
    )


def test_business_cycle_no_data_returns_message(monkeypatch):
    # Header-only CSV -> the B5 client yields None -> the tool's not-found message.
    body = _cycle_zip(("景氣指標與燈號.csv", "Date,景氣對策信號綜合分數,景氣對策信號\n"))
    with scripted_server((200, body, "application/zip")) as (base, _srv):
        monkeypatch.setattr(ndc_source, "BUSINESS_CYCLE_ZIP_URL", f"{base}/cycle.zip")
        client = TWSEAPIClient(base_url=base, user_agent="test")
        mcp = FastMCP("t")
        macro_ndc.register_tools(ToolRegistrar(mcp, tags=frozenset({"ndc"})), client=client)
        text = asyncio.run(mcp.call_tool("get_business_cycle_indicators", {})).content[0].text
    assert text == "目前沒有國發會景氣指標資料。"


def test_pmi_no_data_returns_message(monkeypatch):
    with scripted_server((200, "Date,PMI,NMI\n".encode("utf-8-sig"), "text/csv")) as (base, _srv):
        monkeypatch.setattr(ndc_source, "PMI_CSV_URL", f"{base}/pmi.csv")
        client = TWSEAPIClient(base_url=base, user_agent="test")
        mcp = FastMCP("t")
        macro_ndc.register_tools(ToolRegistrar(mcp, tags=frozenset({"ndc"})), client=client)
        text = asyncio.run(mcp.call_tool("get_taiwan_pmi", {})).content[0].text
    assert text == "目前沒有臺灣採購經理人指數資料。"
