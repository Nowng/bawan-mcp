"""Unit tests for the SITCA (投信投顧公會) client core (bawan/sources/sitca/client.py).

Faithful port of TWSEMCPServer/utils/sitca.py. Offline: parsing tests use canned HTML from
tests/fixtures/sitca/; network tests use a stub client. Spec: bawan.marketdata.sitca-client.
"""
from pathlib import Path

import pytest

from bawan.sources.sitca.client import (
    SITCA_ETF_BASE,
    SITCA_INDUSTRY_BASE,
    available_months,
    fund_name_key,
    holdings_by_class,
    holdings_months,
    parse_holdings,
    query_rows,
)

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "sitca"


def _fixture(name: str) -> bytes:
    return (_FIXTURES / name).read_bytes()


class _StubClient:
    """Minimal stand-in for TWSEAPIClient recording calls and replaying canned replies."""

    def __init__(self, bytes_resp: bytes = b""):
        self._bytes = bytes_resp
        self.bytes_calls = []

    def fetch_bytes(self, url, data=None, params=None, headers=None, timeout=None,
                    method="GET", cache_ttl=0, session=None):
        self.bytes_calls.append({"url": url, "data": data, "params": params, "method": method})
        return self._bytes


# --- available_months --------------------------------------------------------------

def test_available_months_parses_ddlym_options_newest_first():
    client = _StubClient(_fixture("etf_info.html"))
    months = available_months(client, "etf_info.aspx")
    assert months == ["202406", "202405", "202404"]
    assert client.bytes_calls[0]["url"] == f"{SITCA_ETF_BASE}/etf_info.aspx"


def test_available_months_raises_when_select_missing():
    client = _StubClient(b"<html><body><p>no select here</p></body></html>")
    with pytest.raises(ValueError):
        available_months(client, "etf_info.aspx")


# --- query_rows --------------------------------------------------------------------

def test_query_rows_returns_header_plus_numeric_rows_dropping_total():
    client = _StubClient(_fixture("etf_result.html"))
    rows = query_rows(client, "etf_info2.aspx", "202406")
    assert rows[0] == ["序號", "證券代號", "基金名稱", "基金統編"]
    # 合計 row (empty 序號) dropped; the "-" code row (numeric 序號=3) kept.
    assert [r[0] for r in rows] == ["序號", "1", "2", "3"]
    assert rows[3][1] == "-"


def test_query_rows_passes_code_and_fund_id_filters():
    client = _StubClient(_fixture("etf_result.html"))
    query_rows(client, "etf_info2.aspx", "202406", code="0050")
    params = client.bytes_calls[0]["params"]
    assert params["txtemcode"] == "0050,"
    assert params["txtYM"] == "202406"
    query_rows(client, "etf_info2.aspx", "202403", fund_id="53470123")
    params = client.bytes_calls[1]["params"]
    assert params["txtfund"] == "53470123,"
    assert params["txtemcode"] == ""


def test_query_rows_returns_empty_when_grid_header_not_xuhao():
    client = _StubClient(b"<table id='ctl00_ContentPlaceHolder1_GridView1'><tr><td>Wrong</td></tr></table>")
    assert query_rows(client, "etf_info2.aspx", "202406") == []


# --- holdings_months ---------------------------------------------------------------

def test_holdings_months_dedups_and_sorts_newest_first():
    client = _StubClient(_fixture("holdings_page.html"))
    months = holdings_months(client, "IN2629.aspx")
    # fixture lists 202406 twice + 202403 → dedup + reverse sort
    assert months == ["202406", "202403"]


def test_holdings_months_raises_when_select_missing():
    client = _StubClient(b"<html><body>nothing</body></html>")
    with pytest.raises(ValueError):
        holdings_months(client, "IN2629.aspx")


# --- parse_holdings (rowspan continuation) -----------------------------------------

def test_parse_holdings_groups_rows_with_rowspan_continuation():
    html = _fixture("holdings_full.html").decode("utf-8")
    header, funds = parse_holdings(html)
    assert header == ["基金名稱", "股票代號", "股票名稱", "持股數", "市值"]
    # 成長基金A spans 2 rows (rowspan): first row has fund name, continuation row is one cell short.
    assert funds["成長基金A"] == [
        ["2330", "台積電", "1000", "500000"],
        ["2317", "鴻海", "2000", "300000"],
    ]
    assert funds["價值基金B"] == [["2454", "聯發科", "500", "400000"]]
    assert funds["穩定基金C-美元"] == [
        ["2881", "富邦金", "800", "60000"],
        ["2882", "國泰金", "700", "55000"],
    ]


def test_parse_holdings_returns_empty_without_dtheader():
    assert parse_holdings("<html><body>no table</body></html>") == ([], {})


# --- fund_name_key -----------------------------------------------------------------

def test_fund_name_key_strips_disclaimer():
    assert fund_name_key("元大臺灣50ETF (本基金之配息來源可能為本金)") == "元大臺灣50ETF"


def test_fund_name_key_strips_share_class_suffix():
    assert fund_name_key("穩定基金C-美元") == "穩定基金C"
    assert fund_name_key("統一檔-新台幣(配息)") == "統一檔"


def test_fund_name_key_drops_whitespace():
    assert fund_name_key("  成長基金A  ") == "成長基金A"


# --- holdings_by_class (ASP.NET postback flow) -------------------------------------

def test_holdings_by_class_performs_three_request_postback_flow():
    client = _StubClient(_fixture("holdings_full.html"))
    header, funds = holdings_by_class(client, "IN2630.aspx", "202406", "AH11")
    # GET page → POST period → POST query = 3 requests
    assert len(client.bytes_calls) == 3
    assert client.bytes_calls[0]["method"] == "GET"
    assert client.bytes_calls[0]["url"] == f"{SITCA_INDUSTRY_BASE}/IN2630.aspx"
    # Period postback targets the ddlQ_YM control.
    assert client.bytes_calls[1]["method"] == "POST"
    assert client.bytes_calls[1]["data"]["__EVENTTARGET"] == "ctl00$ContentPlaceHolder1$ddlQ_YM"
    assert client.bytes_calls[1]["data"]["ctl00$ContentPlaceHolder1$ddlQ_YM"] == "202406"
    # Query postback carries the class + the query button.
    assert client.bytes_calls[2]["method"] == "POST"
    assert client.bytes_calls[2]["data"]["ctl00$ContentPlaceHolder1$ddlQ_Class"] == "AH11"
    assert client.bytes_calls[2]["data"]["ctl00$ContentPlaceHolder1$BtnQuery"] == "查詢"
    # Final result is the parsed multi-fund holdings table.
    assert header == ["基金名稱", "股票代號", "股票名稱", "持股數", "市值"]
    assert set(funds) == {"成長基金A", "價值基金B", "穩定基金C-美元"}
