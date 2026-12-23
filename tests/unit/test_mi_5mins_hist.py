"""Unit tests for the MI_5MINS_HIST source client (bawan/sources/twse/mi_5mins_hist.py).

Faithful port of TWSEMCPServer/sources/twse/mi_5mins_hist.py. Offline: the stub client replays
the canned reply from tests/fixtures/twse/mi_5mins_hist.json (built from the module docstring's
example). Spec: bawan.marketdata.mi-5mins-hist.
"""
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.date_helper import taipei_today
from bawan.platform.errors import UpstreamFormatError
from bawan.sources.caching import month_cache_ttl
from bawan.sources.twse.mi_5mins_hist import (
    MI_5MINS_HIST_URL,
    IndexDay,
    IndexMonth,
    taiex_history,
)

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "twse"


def _fixture(name: str) -> dict:
    return json.loads((_FIXTURES / name).read_text(encoding="utf-8"))


class _StubClient:
    """Minimal stand-in for TWSEAPIClient recording calls and replaying canned replies."""

    def __init__(self, resp):
        self._resp = resp
        self.calls = []

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        self.calls.append({"url": url, "params": params, "cache_ttl": cache_ttl})
        return self._resp


# --- happy path ------------------------------------------------------------------------

def test_taiex_history_parses_the_fixture():
    client = _StubClient(_fixture("mi_5mins_hist.json"))
    month = taiex_history(client, "20250103")
    assert isinstance(month, IndexMonth)
    assert month == IndexMonth(date="20250103", title="114年01月 發行量加權股價指數歷史資料", days=[
        IndexDay(day=date(2025, 1, 2), open=Decimal("22975.71"), high=Decimal("23038.08"),
                 low=Decimal("22713.63"), close=Decimal("22832.06")),
        IndexDay(day=date(2025, 1, 3), open=Decimal("23150.00"), high=Decimal("23201.11"),
                 low=Decimal("23002.33"), close=Decimal("23105.22")),
    ])


def test_request_shape_with_and_without_date():
    client = _StubClient(_fixture("mi_5mins_hist.json"))
    taiex_history(client, "20250103")
    call = client.calls[0]
    assert call["url"] == MI_5MINS_HIST_URL
    assert call["params"] == {"response": "json", "date": "20250103"}
    assert call["cache_ttl"] == month_cache_ttl(2025, 1)
    taiex_history(client)
    assert client.calls[1]["params"] == {"response": "json"}
    assert client.calls[1]["cache_ttl"] == month_cache_ttl(taipei_today().year, taipei_today().month)


# --- edge cases -------------------------------------------------------------------------

def test_non_ok_reply_is_none():
    assert taiex_history(_StubClient({"stat": "很抱歉，沒有符合條件的資料!"}), "20250103") is None


def test_ok_without_data_is_an_empty_month():
    report = taiex_history(_StubClient({"stat": "OK", "date": "20250103", "title": "t"}), "20250103")
    assert (report.date, report.title, report.days) == ("20250103", "t", [])


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="MI_5MINS_HIST"):
        taiex_history(_StubClient([1, 2]), "20250103")


def test_ragged_row_is_an_error():
    reply = {"stat": "OK", "fields": ["日期", "開盤指數", "最高指數", "最低指數", "收盤指數"],
             "data": [["114/01/02", "1"]]}
    with pytest.raises(UpstreamFormatError, match="欄"):
        taiex_history(_StubClient(reply), "20250103")


def test_changed_date_column_is_an_error():
    reply = _fixture("mi_5mins_hist.json")
    reply["data"][0][0] = "2025-01-02"  # not the ROC "114/01/02" form
    with pytest.raises(UpstreamFormatError, match="日期格式已變更"):
        taiex_history(_StubClient(reply), "20250103")
