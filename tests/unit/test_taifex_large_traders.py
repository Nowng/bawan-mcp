"""P2b-faithful unit tests for bawan.sources.taifex.large_traders (port of sources/taifex/large_traders.py).

Stub-client tests: parsing + call shape, no HTTP.
"""
from datetime import date

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.taifex.large_traders import (
    FIELDS,
    LARGE_TRADER_FUT_DOWN_URL,
    LARGE_TRADER_OPT_DOWN_URL,
    LargeTraderPosition,
    futures_large_traders,
    option_large_traders,
)

# Row from the reference docstring (商品(契約) and 商品名稱 are space-padded by TAIFEX).
FUT_ROW = "2025/01/03,TX     ,臺股期貨(TX+MTX/4+TMF/20)           ,999999  ,0,28962,34725,38873,48543,85490"
OPT_ROW = "2025/01/03,TXO    ,臺指選擇權(TXO)                     ,999999  ,1,1234,5678,2345,6789,20000,買權"


class _StubClient:
    def __init__(self, csv_text):
        self.csv_text = csv_text
        self.calls = []

    def fetch_bytes(self, url, data=None, **kwargs):
        self.calls.append({"url": url, "data": data})
        return self.csv_text.encode("cp950")


def test_urls_and_fields():
    base = "https://www.taifex.com.tw/cht/3"
    assert LARGE_TRADER_FUT_DOWN_URL == f"{base}/largeTraderFutDown"
    assert LARGE_TRADER_OPT_DOWN_URL == f"{base}/largeTraderOptDown"
    assert len(FIELDS) == 10
    assert FIELDS[0] == "日期"
    assert FIELDS[-1] == "全市場未沖銷部位數"


def test_futures_large_traders_parses_and_strips_padding():
    client = _StubClient(",".join(FIELDS) + "\n" + FUT_ROW + "\n")
    result = futures_large_traders(client, date(2025, 1, 3), date(2025, 1, 3))
    assert len(result) == 1
    p = result[0]
    assert isinstance(p, LargeTraderPosition)
    assert p.day == date(2025, 1, 3)
    assert p.contract == "TX"          # padding stripped
    assert p.name == "臺股期貨(TX+MTX/4+TMF/20)"
    assert p.month == "999999"
    assert p.trader_type == "0"
    assert p.top5_buy == 28962
    assert p.top5_sell == 34725
    assert p.top10_buy == 38873
    assert p.top10_sell == 48543
    assert p.market_oi == 85490
    assert p.call_put == ""            # futures page has no 買賣權 column


def test_futures_large_traders_no_contract_filter():
    client = _StubClient(",".join(FIELDS) + "\n" + FUT_ROW + "\n")
    futures_large_traders(client, date(2025, 1, 3), date(2025, 1, 6))
    call = client.calls[0]
    assert call["url"] == LARGE_TRADER_FUT_DOWN_URL
    # The page ignores any field but the date range.
    assert call["data"] == {"queryStartDate": "2025/01/03", "queryEndDate": "2025/01/06"}


def test_option_large_traders_reads_call_put():
    client = _StubClient(",".join(FIELDS + ("買賣權",)) + "\n" + OPT_ROW + "\n")
    result = option_large_traders(client, date(2025, 1, 3), date(2025, 1, 3))
    p = result[0]
    assert p.call_put == "買權"
    assert p.trader_type == "1"
    assert client.calls[0]["url"] == LARGE_TRADER_OPT_DOWN_URL


def test_no_data_is_none():
    client = _StubClient("<!DOCTYPE HTML>DateTime error")
    assert futures_large_traders(client, date(2025, 1, 3), date(2025, 1, 3)) is None
    assert option_large_traders(client, date(2025, 1, 3), date(2025, 1, 3)) is None


def test_header_changed_raises():
    client = _StubClient("日期,wrong\na,b\n")
    with pytest.raises(UpstreamFormatError, match="欄位已變更"):
        futures_large_traders(client, date(2025, 1, 3), date(2025, 1, 3))
