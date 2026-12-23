# follow-up B (integration gate) — offline unit tests for the fetch_or_skip /
# fetch_bytes_or_skip / records_or_skip skip/fail split and the TAIFEX CSV-fallback
# classifier (contract §7.5). Adapted from TWSEMCPServer/tests/helpers.py under
# bawan/2026-12-15-bawan-integration-ksection-design.md §1.
"""The live helpers' transient-skip taxonomy, exercised offline with a stubbed client.

These tests are deliberately NOT marked `integration`: they never touch the network —
they verify the skip/fail split itself so the live tier's taxonomy is trustworthy.
"""

import json
from types import SimpleNamespace

import pytest
import requests

from tests.integration import helpers
from tests.integration.helpers import _is_taifex_csv_fallback, fetch_or_skip

TWSE_URL = "https://openapi.twse.com.tw/v1/exchangeReport/MI_INDEX"
TAIFEX_URL = (
    "https://openapi.taifex.com.tw/futures/api/v3/static/v1/static/MonthOptionDailyQuote"
)


class _StubClient:
    """Minimal stand-in for TWSEAPIClient: fetch_json raises a canned exception."""

    def __init__(self, exc: BaseException) -> None:
        self._exc = exc
        self.calls: list[tuple[str, dict]] = []

    def fetch_json(self, url: str, **kwargs):
        self.calls.append((url, kwargs))
        raise self._exc


def _patch(monkeypatch, exc: BaseException) -> _StubClient:
    stub = _StubClient(exc)
    monkeypatch.setattr(helpers, "TWSEAPIClient", SimpleNamespace(get_instance=lambda: stub))
    return stub


def _http_error(status: int) -> requests.HTTPError:
    resp = requests.Response()
    resp.status_code = status
    return requests.HTTPError(response=resp)


def test_http_5xx_skips(monkeypatch):
    _patch(monkeypatch, _http_error(503))
    with pytest.raises(pytest.skip.Exception) as ei:
        fetch_or_skip(TWSE_URL)
    assert "503" in str(ei.value)


def test_http_404_raises(monkeypatch):
    _patch(monkeypatch, _http_error(404))
    with pytest.raises(requests.HTTPError):
        fetch_or_skip(TWSE_URL)


def test_connection_error_skips(monkeypatch):
    _patch(monkeypatch, requests.ConnectionError("refused"))
    with pytest.raises(pytest.skip.Exception) as ei:
        fetch_or_skip(TWSE_URL)
    assert "Cannot reach upstream" in str(ei.value)


def test_chunked_encoding_error_skips(monkeypatch):
    _patch(monkeypatch, requests.exceptions.ChunkedEncodingError("cut off"))
    with pytest.raises(pytest.skip.Exception) as ei:
        fetch_or_skip(TWSE_URL)
    assert "dropped mid-response" in str(ei.value)


def test_json_decode_error_empty_body_skips(monkeypatch):
    _patch(monkeypatch, json.JSONDecodeError("Expecting value", "", 0))
    with pytest.raises(pytest.skip.Exception) as ei:
        fetch_or_skip(TWSE_URL)
    assert "empty body" in str(ei.value)


def test_json_decode_error_nonempty_body_raises(monkeypatch):
    # A non-empty body that is not JSON (e.g. an HTML maintenance page) is a permanent
    # format change, not transient — it must fail the test, not skip.
    _patch(monkeypatch, json.JSONDecodeError("Expecting value", "<html>oops</html>", 0))
    with pytest.raises(json.JSONDecodeError):
        fetch_or_skip(TWSE_URL)


def test_taifex_csv_fallback_skips(monkeypatch):
    # TAIFEX's host intermittently serves a dataset's CSV form — transient, per the
    # measured note in _is_taifex_csv_fallback's docstring.
    doc = "Date,Val\n2026-08-28,1.0\n"
    _patch(monkeypatch, json.JSONDecodeError("Expecting value", doc, 0))
    with pytest.raises(pytest.skip.Exception) as ei:
        fetch_or_skip(TAIFEX_URL)
    assert helpers.TAIFEX_OPENAPI_HOST in str(ei.value)


def test_taifex_csv_fallback_true_for_csv():
    assert _is_taifex_csv_fallback(TAIFEX_URL, "Date,Open,High,Low\n2026-08-28,1,2,3\n")


def test_taifex_csv_fallback_false_for_json():
    assert not _is_taifex_csv_fallback(TAIFEX_URL, '{"a": 1}')
    assert not _is_taifex_csv_fallback(TAIFEX_URL, "[1, 2]")


def test_taifex_csv_fallback_false_for_other_host():
    assert not _is_taifex_csv_fallback(TWSE_URL, "Date,Val\n")


class _StubBytesClient:
    """Minimal stand-in for TWSEAPIClient: fetch_bytes raises a canned exception or returns bytes."""

    def __init__(self, exc: BaseException | None = None, body: bytes = b"") -> None:
        self._exc = exc
        self._body = body
        self.calls: list[tuple[str, dict]] = []

    def fetch_bytes(self, url: str, **kwargs):
        self.calls.append((url, kwargs))
        if self._exc is not None:
            raise self._exc
        return self._body


def _patch_bytes(monkeypatch, exc: BaseException | None = None, body: bytes = b"") -> _StubBytesClient:
    stub = _StubBytesClient(exc, body)
    monkeypatch.setattr(helpers, "TWSEAPIClient", SimpleNamespace(get_instance=lambda: stub))
    return stub


def test_fetch_bytes_5xx_skips(monkeypatch):
    _patch_bytes(monkeypatch, _http_error(503))
    with pytest.raises(pytest.skip.Exception) as ei:
        helpers.fetch_bytes_or_skip(TWSE_URL)
    assert "503" in str(ei.value)


def test_fetch_bytes_404_raises(monkeypatch):
    _patch_bytes(monkeypatch, _http_error(404))
    with pytest.raises(requests.HTTPError):
        helpers.fetch_bytes_or_skip(TWSE_URL)


def test_fetch_bytes_connection_error_skips(monkeypatch):
    _patch_bytes(monkeypatch, requests.ConnectionError("refused"))
    with pytest.raises(pytest.skip.Exception) as ei:
        helpers.fetch_bytes_or_skip(TWSE_URL)
    assert "Cannot reach upstream" in str(ei.value)


def test_fetch_bytes_chunked_encoding_error_skips(monkeypatch):
    _patch_bytes(monkeypatch, requests.exceptions.ChunkedEncodingError("cut off"))
    with pytest.raises(pytest.skip.Exception) as ei:
        helpers.fetch_bytes_or_skip(TWSE_URL)
    assert "dropped mid-response" in str(ei.value)


def test_fetch_bytes_empty_body_skips(monkeypatch):
    _patch_bytes(monkeypatch, body=b"   ")
    with pytest.raises(pytest.skip.Exception) as ei:
        helpers.fetch_bytes_or_skip(TWSE_URL)
    assert "empty body" in str(ei.value)


def test_fetch_bytes_nonempty_body_returns(monkeypatch):
    _patch_bytes(monkeypatch, body=b"Date,Open\n2026-08-28,1\n")
    assert helpers.fetch_bytes_or_skip(TWSE_URL) == b"Date,Open\n2026-08-28,1\n"


def test_records_or_skip_passes_list_through():
    rows = [{"Code": "2330"}]
    assert helpers.records_or_skip(rows, "src") is rows


def test_records_or_skip_empty_list_skips():
    with pytest.raises(pytest.skip.Exception):
        helpers.records_or_skip([], "src")


def test_records_or_skip_non_list_fails():
    with pytest.raises(AssertionError):
        helpers.records_or_skip({"a": 1}, "src")
