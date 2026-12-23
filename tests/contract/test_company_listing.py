"""Contract tests for the company-listing tool group (D1, node ``bawan.marketdata.company-listing``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP`` (``RegisteredTools`` collects the tool names); the render path
runs against a scripted local server (``tests.helpers.scripted_server``). Verifies the faithful port
of ``TWSEMCPServer/tools/company/listing.py``.
"""

import json

from fastmcp import FastMCP

# Ruling (D2-register-count): D1's exact-count assertion is scoped to the LISTING MODULE
# (not the package) because D2 legitimately extends ``company/__init__.py`` to delegate to
# basic_info/esg/financials/news as well (19 package-level tools). The package-level wiring is
# covered by each module's own exact-count contract test; a package-total assertion would be
# brittle against future group additions.
from bawan.market_data.company.listing import (
    LISTING_TOOLS,
    _date,
    normalize_local_application,
    register_tools,
)
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.factory import MSG_NO_DATA, create_list_tool
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from tests.helpers import scripted_server

# --- normalize_local_application (EARS #1: shifted-row remap) ---


def test_normalize_remapped_shifted_row():
    # ApplicationDate holds a company NAME (non-digit) -> shifted layout -> remap each served key's
    # value to the next actual key; the regulator-approval ListingDate column is absent -> "".
    row = {
        "Code": "1",                       # served key holds the leading 序號
        "Company": "2330",                 # served key holds the stock code
        "ApplicationDate": "台積電",        # served key holds the company NAME
        "Chairman": "1140101",             # served key holds the application date
        "AmountofCapital ": "5000000000",
        "CommitteeDate": "1131220",
        "ApprovedDate": "1140102",
        "AgreementDate": "1140115",
        "ListingDate": "1140203",
    }
    fixed = normalize_local_application(row)
    assert fixed["No"] == "1"
    assert fixed["Code"] == "2330"
    assert fixed["Company"] == "台積電"
    assert fixed["ApplicationDate"] == "1140101"
    assert fixed["Chairman"] == "5000000000"
    assert fixed["ApprovedDate"] == "1140115"   # served AgreementDate
    assert fixed["AgreementDate"] == "1140203"  # served ListingDate
    assert fixed["ListingDate"] == ""           # not in this layout
    assert row["Company"] == "2330"             # original untouched


def test_normalize_passes_correct_row_through():
    # ApplicationDate all digits -> already correct -> returned unchanged (identity).
    row = {"Code": "2330", "Company": "台積電", "ApplicationDate": "1140101"}
    assert normalize_local_application(row) is row


def test_normalize_empty_application_date_passes_through():
    # Missing ApplicationDate -> "" -> all() over empty is True -> passthrough.
    row = {"Code": "2330"}
    assert normalize_local_application(row) is row


# --- _date helper ---


def test_date_converts_seven_digit_roc():
    assert _date("1151020") == "2026-10-20"  # ROC 115 = 2026
    assert _date("0860123") == "1997-01-23"  # ROC 086 = 1997


def test_date_blank_and_non_roc():
    assert _date("") == "—"
    assert _date(None) == "—"
    assert _date("12345") == "12345"  # not 7 digits -> passthrough
    assert _date("abc") == "abc"


# --- LISTING_TOOLS structure (EARS #2: four tools via the factory) ---


def test_listing_tools_has_four_specs():
    assert len(LISTING_TOOLS) == 4
    assert {s.endpoint for s in LISTING_TOOLS} == {
        "/company/applylistingForeign",
        "/company/newlisting",
        "/company/suspendListingCsvAndHtml",
        "/company/applylistingLocal",
    }
    assert {s.name for s in LISTING_TOOLS} == {
        "get_foreign_companies_applying_for_listing",
        "get_recently_listed_companies",
        "get_suspended_listed_companies",
        "get_local_companies_applying_for_listing",
    }


def test_local_tool_carries_normalize():
    local = next(s for s in LISTING_TOOLS if s.endpoint == "/company/applylistingLocal")
    assert local.normalize is normalize_local_application


# --- register_tools wiring (EARS #2) ---


class _StubClient:
    def fetch_data(self, endpoint, **kwargs):
        return []


def test_register_tools_registers_exactly_four():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"twse"}), registered=registered)
    register_tools(registrar, client=_StubClient())
    assert set(registered.tags) == {
        "get_foreign_companies_applying_for_listing",
        "get_local_companies_applying_for_listing",
        "get_recently_listed_companies",
        "get_suspended_listed_companies",
    }


# --- end-to-end render through the factory (scripted local server) ---


def test_recently_listed_renders_formatted_rows():
    body = json.dumps([
        {"Company": "台積電", "Code": "2330", "ApprovedListingDate": "1140203"},
        {"Company": "聯發科", "Code": "2454", "ApprovedListingDate": "1131220"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in LISTING_TOOLS if s.name == "get_recently_listed_companies")
        out = create_list_tool(FastMCP("t"), spec, client=client)()
        assert "台積電" in out
        assert "2330" in out
        assert "2025-02-03" in out  # ApprovedListingDate 1140203 -> AD


def test_local_tool_renders_shifted_rows_normalized():
    # Shifted local rows -> normalize remaps -> formatter reads the true keys, so the company name
    # (served under ApplicationDate) shows as Company.
    body = json.dumps([
        {"Code": "1", "Company": "2330", "ApplicationDate": "台積電", "Chairman": "1140101",
         "AmountofCapital ": "5000000000", "CommitteeDate": "1131220", "ApprovedDate": "1140102",
         "AgreementDate": "1140115", "ListingDate": "1140203"},
    ]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in LISTING_TOOLS if s.name == "get_local_companies_applying_for_listing")
        out = create_list_tool(FastMCP("t"), spec, client=client)()
        assert "台積電" in out  # proves normalize ran (else Company would read "2330")
        assert "2330" in out


def test_empty_data_returns_no_data_message():
    with scripted_server((200, json.dumps([]).encode(), "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        spec = next(s for s in LISTING_TOOLS if s.name == "get_recently_listed_companies")
        out = create_list_tool(FastMCP("t"), spec, client=client)()
        assert out == MSG_NO_DATA.format(data_type="最近上市公司")
