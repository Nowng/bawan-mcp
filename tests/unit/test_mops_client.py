"""Unit tests for the MOPS client core (bawan/sources/mops/client.py).

Faithful port of TWSEMCPServer/utils/mops.py. Offline: parsing tests use canned HTML;
network tests use a stub client. Spec: bawan.marketdata.mops-client.
"""
import pytest

from bawan.sources.mops.client import (
    MOPS_API_BASE,
    MOPS_CACHE_TTL,
    MOPS_LEGACY_BASE,
    MOPS_LEGACY_HIDDEN_FIELDS,
    MopsQueryError,
    flatten_titles,
    leaf_titles,
    mops_legacy_post,
    mops_post,
    parse_html_table,
    parse_html_tables,
    to_roc_year,
)


class _StubClient:
    """Minimal stand-in for TWSEAPIClient recording calls and replaying canned replies."""

    def __init__(self, json_resp=None, bytes_resp=b""):
        self._json = json_resp
        self._bytes = bytes_resp
        self.json_calls = []
        self.bytes_calls = []

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        self.json_calls.append({"url": url, "json_body": json_body, "cache_ttl": cache_ttl})
        return self._json

    def fetch_bytes(self, url, data=None, params=None, headers=None, timeout=None,
                    method="GET", cache_ttl=0, session=None):
        self.bytes_calls.append({"url": url, "data": data, "method": method, "cache_ttl": cache_ttl})
        return self._bytes


# --- parse_html_table -----------------------------------------------------------

_TABLE_HTML = """
<html><body>
<table id="t1">
  <tr><th>公司</th><th>營收</th></tr>
  <tr><td>台積電</td><td>  100  </td></tr>
  <tr><td>聯發科</td><td>200</td></tr>
</table>
</body></html>
"""


def test_parse_html_table_returns_rows_as_text_cells():
    rows = parse_html_table(_TABLE_HTML, "t1")
    assert rows == [["公司", "營收"], ["台積電", "100"], ["聯發科", "200"]]


def test_parse_html_table_normalizes_whitespace():
    rows = parse_html_table("<table id='x'><tr><td>  a   b  </td></tr></table>", "x")
    assert rows == [["a b"]]


def test_parse_html_table_missing_id_returns_empty():
    assert parse_html_table(_TABLE_HTML, "nope") == []


# --- parse_html_tables ----------------------------------------------------------

_TWO_TABLES_HTML = """
<html><body>
<table id="a"><tr><td>1</td><td>2</td></tr></table>
<table id="b"><tr><td>3</td></tr><tr><td>4</td></tr></table>
</body></html>
"""


def test_parse_html_tables_returns_every_top_level_table():
    tables = parse_html_tables(_TWO_TABLES_HTML)
    assert tables == [[["1", "2"]], [["3"], ["4"]]]


# --- mops_post code branches ----------------------------------------------------

def test_mops_post_code_200_returns_result():
    client = _StubClient(json_resp={"code": 200, "message": "查詢成功", "result": {"a": 1}})
    out = mops_post(client, "t164sb03", {"firstin": "1"})
    assert out == {"a": 1}
    call = client.json_calls[0]
    assert call["url"] == f"{MOPS_API_BASE}/t164sb03"
    assert call["json_body"] == {"firstin": "1"}
    assert call["cache_ttl"] == MOPS_CACHE_TTL


def test_mops_post_code_406_returns_none():
    client = _StubClient(json_resp={"code": 406, "result": None})
    assert mops_post(client, "t164sb03", {}) is None


def test_mops_post_other_code_raises_query_error():
    client = _StubClient(json_resp={"code": 500, "message": "查無此公司"})
    with pytest.raises(MopsQueryError) as exc:
        mops_post(client, "t164sb03", {})
    assert exc.value.code == 500
    assert "查無此公司" in str(exc.value)


def test_mops_post_non_dict_raises_value_error():
    client = _StubClient(json_resp="not-a-dict")
    with pytest.raises(ValueError):
        mops_post(client, "t164sb03", {})


# --- mops_legacy_post -----------------------------------------------------------

def test_mops_legacy_post_merges_hidden_fields_and_decodes():
    client = _StubClient(bytes_resp="<html>ok</html>".encode("utf-8"))
    out = mops_legacy_post(client, "ajax_t35sc09", {"co_id": "1234"})
    assert out == "<html>ok</html>"
    call = client.bytes_calls[0]
    assert call["url"] == f"{MOPS_LEGACY_BASE}/ajax_t35sc09"
    assert call["method"] == "POST"
    assert call["cache_ttl"] == MOPS_CACHE_TTL
    # hidden fields merged, form field present
    for k, v in MOPS_LEGACY_HIDDEN_FIELDS.items():
        assert call["data"][k] == v
    assert call["data"]["co_id"] == "1234"


# --- helpers --------------------------------------------------------------------

def test_to_roc_year():
    assert to_roc_year("2025") == 114
    assert to_roc_year("114") == 114
    assert to_roc_year(2025) == 114


def test_flatten_titles_and_leaf_titles():
    titles = [{"main": "114年第2季", "sub": [{"main": "金額"}, {"main": "%"}]}]
    assert flatten_titles(titles) == ["114年第2季 金額", "114年第2季 %"]
    assert leaf_titles(titles) == ["金額", "%"]
