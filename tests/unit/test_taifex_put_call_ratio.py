"""P2b-faithful unit tests for bawan.sources.taifex.put_call_ratio (port of sources/taifex/put_call_ratio.py).

Stub-client tests: parsing + call shape, no HTTP.
"""
from datetime import date
from decimal import Decimal

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.taifex.put_call_ratio import (
    FIELDS,
    PC_RATIO_DOWN_URL,
    PutCallRatioDay,
    put_call_ratios,
)

# Row from the reference docstring: one empty cell wider than the header (trailing comma).
ROW = "2021/01/04,409683,362995,112.86,291020,209950,138.61,"


class _StubClient:
    def __init__(self, csv_text):
        self.csv_text = csv_text
        self.calls = []

    def fetch_bytes(self, url, data=None, **kwargs):
        self.calls.append({"url": url, "data": data})
        return self.csv_text.encode("cp950")


def test_url_and_fields():
    assert PC_RATIO_DOWN_URL == "https://www.taifex.com.tw/cht/3/pcRatioDown"
    assert FIELDS == ("日期", "賣權成交量", "買權成交量", "買賣權成交量比率%",
                      "賣權未平倉量", "買權未平倉量", "買賣權未平倉量比率%")


def test_put_call_ratios_parses_row_wider_than_header():
    client = _StubClient(",".join(FIELDS) + "\n" + ROW + "\n")
    result = put_call_ratios(client, date(2021, 1, 4), date(2021, 1, 4))
    assert len(result) == 1
    day = result[0]
    assert isinstance(day, PutCallRatioDay)
    assert day.day == date(2021, 1, 4)
    assert day.put_volume == 409683
    assert day.call_volume == 362995
    assert day.volume_ratio == Decimal("112.86")
    assert day.put_oi == 291020
    assert day.call_oi == 209950
    assert day.oi_ratio == Decimal("138.61")


def test_put_call_ratios_posts_date_range_only():
    client = _StubClient(",".join(FIELDS) + "\n" + ROW + "\n")
    put_call_ratios(client, date(2021, 1, 4), date(2021, 1, 8))
    assert client.calls[0]["data"] == {"queryStartDate": "2021/01/04", "queryEndDate": "2021/01/08"}


def test_no_data_is_none():
    client = _StubClient("<!DOCTYPE HTML>DateTime error")
    assert put_call_ratios(client, date(2021, 1, 4), date(2021, 1, 8)) is None


def test_header_changed_raises():
    client = _StubClient("日期,wrong\na,b\n")
    with pytest.raises(UpstreamFormatError, match="欄位已變更"):
        put_call_ratios(client, date(2021, 1, 4), date(2021, 1, 4))
