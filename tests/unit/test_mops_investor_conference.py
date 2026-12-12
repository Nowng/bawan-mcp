"""Unit tests for the MOPS investor-conferences client (bawan/sources/mops/investor_conference.py:
ajax_t100sb02_1 legacy page). Faithful port of TWSEMCPServer/sources/mops/investor_conference.py.
Fully offline: canned HTML from tests/fixtures/mops/ replayed through a stub client."""
import re
from pathlib import Path
from typing import Any, Dict, List

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.mops.investor_conference import investor_conferences
from bawan.sources.mops.legacy import UNEXPECTED_PAGE

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "mops"


def _fixture(name: str) -> bytes:
    return (_FIXTURES / name).read_bytes()


class _StubClient:
    """Minimal stand-in for TWSEAPIClient recording calls and replaying canned replies."""

    def __init__(self, routes: Dict[str, Any] = None):
        self._routes = routes or {}
        self.bytes_calls: List[Dict[str, Any]] = []

    def fetch_bytes(self, url, data=None, params=None, headers=None, timeout=None,
                    method="GET", cache_ttl=0, session=None):
        self.bytes_calls.append({"url": url, "data": data, "params": params, "method": method,
                                 "cache_ttl": cache_ttl})
        reply = self._routes[url.rsplit("/", 1)[-1]]
        return reply(data) if callable(reply) else reply


# --- happy path --------------------------------------------------------------------

def test_sii_conferences_parsed():
    client = _StubClient({"ajax_t100sb02_1": _fixture("ajax_t100sb02_1_sii.html")})
    conferences = investor_conferences(client, "sii", 115, 1)
    assert len(conferences) == 2
    makalot, acc = conferences
    assert makalot.code == "1477"
    assert makalot.name == "聚陽"
    assert makalot.date == "115/01/08"
    assert makalot.time == "14:00"
    assert makalot.place == "線上法說會"
    assert makalot.summary == "介紹本公司之營運概況及經營策略等財務業務相關資料"
    assert makalot.file_zh == "147720251110M002.pdf"
    assert makalot.file_en == "147720251110E002.pdf"
    assert makalot.website == "http://www.makalot.com.tw"
    assert makalot.video == ""  # empty cell parses to ""
    assert makalot.other == "無"
    assert acc.code == "1102"
    assert acc.name == "亞泥"
    assert acc.summary == ""
    assert acc.file_en == ""
    assert acc.website == "www.acc.com.tw"


def test_rotc_alternate_website_header():
    conferences = investor_conferences(_StubClient({"ajax_t100sb02_1": _fixture("ajax_t100sb02_1_rotc.html")}),
                                       "rotc", 114, 7)
    assert len(conferences) == 1
    steminent = conferences[0]
    assert steminent.code == "7729"
    assert steminent.file_zh == "772920250716M001.pdf"
    assert steminent.video == ""  # rotc pages have no 影音連結資訊 column at all
    assert steminent.website.startswith("https://steminent.com/article/lists?")
    assert steminent.other.startswith("完整財務業務資訊")


# --- request shape ------------------------------------------------------------------

def test_form_fields_url_method_and_hidden_fields():
    forms: List[Dict[str, Any]] = []

    def record(data):
        forms.append(dict(data))
        return _fixture("ajax_t100sb02_1_sii.html")

    client = _StubClient({"ajax_t100sb02_1": record})
    investor_conferences(client, "otc", 115, 9, "1477")
    assert client.bytes_calls[0]["url"] == "https://mopsov.twse.com.tw/mops/web/ajax_t100sb02_1"
    assert client.bytes_calls[0]["method"] == "POST"
    assert client.bytes_calls[0]["cache_ttl"] == 600
    assert forms[0]["TYPEK"] == "otc"
    assert forms[0]["year"] == "115"
    assert forms[0]["month"] == "09"
    assert forms[0]["co_id"] == "1477"
    # every legacy ajax page is submitted with the SPA's hideTheKey fields
    assert {"encodeURIComponent", "step", "firstin", "off"} <= set(forms[0])


def test_month_and_code_default_to_empty():
    forms: List[Dict[str, Any]] = []

    def record(data):
        forms.append(dict(data))
        return _fixture("ajax_t100sb02_1_sii.html")

    investor_conferences(_StubClient({"ajax_t100sb02_1": record}), "sii", 115)
    assert forms[0]["month"] == ""
    assert forms[0]["co_id"] == ""


# --- edge cases ----------------------------------------------------------------------

def test_no_data_text_returns_empty():
    client = _StubClient({"ajax_t100sb02_1": "<html><center>查無資料</center></html>".encode("utf-8")})
    assert investor_conferences(client, "sii", 115, 1) == []


def test_unexpected_page_raises():
    client = _StubClient({"ajax_t100sb02_1": "<html><body><p>系統維護中</p></body></html>".encode("utf-8")})
    with pytest.raises(UpstreamFormatError, match=re.escape(UNEXPECTED_PAGE)):
        investor_conferences(client, "sii", 115, 1)


def test_row_width_mismatch_raises_upstream_format_error():
    html = _fixture("ajax_t100sb02_1_sii.html").decode("utf-8")
    html = html.replace("</table>", "<tr class='even'><td>1</td><td>2</td></tr></table>")
    client = _StubClient({"ajax_t100sb02_1": html.encode("utf-8")})
    with pytest.raises(UpstreamFormatError, match="資料列有 2 格，表頭有 12 欄"):
        investor_conferences(client, "sii", 115, 1)
