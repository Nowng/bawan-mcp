"""P2b-faithful unit tests for bawan.sources.taifex.daily_report (port of sources/taifex/daily_report.py).

Stub-client tests: parsing + call shape (URL, POST form fields), no HTTP.
"""
from datetime import date
from decimal import Decimal

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.taifex.daily_report import (
    ALL_CONTRACTS,
    FUT_DATA_DOWN_URL,
    FUTURES_FIELDS,
    OPTIONS_FIELDS,
    OPT_DATA_DOWN_URL,
    QUOTE_FIELDS,
    REGULAR_SESSION,
    FuturesQuote,
    OptionQuote,
    futures_quotes,
    has_regular_session,
    option_quotes,
)

# Headers built from the reference field tuples (column_index finds columns BY NAME, so rows
# must align with the header the test serves). FUT row values from the reference docstring.
FUT_HEADER = list(FUTURES_FIELDS) + ["價差對單式委託成交量"]
FUT_ROW = ("2025/01/03,TX,202501  ,22935,23108,22905,22977,62488,22977,71366,"
           "22976,22980,一般,134,0.59%,")
# optDataDown: 履約價 + 買賣權 appended; from 2026 契約到期日.
OPT_HEADER = list(OPTIONS_FIELDS) + ["契約到期日"]
OPT_ROW = ("2025/01/03,TXO,202501,22935,23108,22905,22977,62488,22977,71366,22976,22980,"
           "一般,20500.0000,買權,2026/01/14,")


class _StubClient:
    def __init__(self, csv_text):
        self.csv_text = csv_text
        self.calls = []

    def fetch_bytes(self, url, data=None, **kwargs):
        self.calls.append({"url": url, "data": data, **kwargs})
        return self.csv_text.encode("cp950")


def _fut_table():
    return ",".join(FUT_HEADER) + "\n" + FUT_ROW + "\n"


def _opt_table():
    return ",".join(OPT_HEADER) + "\n" + OPT_ROW + "\n"


# ---------------------------------------------------------------- URLs / field tuples

def test_urls_and_constants():
    assert FUT_DATA_DOWN_URL == "https://www.taifex.com.tw/cht/3/futDataDown"
    assert OPT_DATA_DOWN_URL == "https://www.taifex.com.tw/cht/3/optDataDown"
    assert ALL_CONTRACTS == "all"
    assert REGULAR_SESSION == "一般"
    assert len(FUTURES_FIELDS) == len(QUOTE_FIELDS) + 2
    assert len(OPTIONS_FIELDS) == len(QUOTE_FIELDS) + 2


# ---------------------------------------------------------------- futures_quotes

def test_futures_quotes_parses_row():
    client = _StubClient(_fut_table())
    quotes = futures_quotes(client, "TX", date(2025, 1, 3), date(2025, 1, 3))
    assert len(quotes) == 1
    q = quotes[0]
    assert q.day == date(2025, 1, 3)
    assert q.contract == "TX"
    assert q.month == "202501"
    assert q.open == Decimal("22935")
    assert q.high == Decimal("23108")
    assert q.low == Decimal("22905")
    assert q.close == Decimal("22977")
    assert q.change == Decimal("134")
    assert q.change_pct == "0.59%"
    assert q.volume == 62488
    assert q.settlement == Decimal("22977")
    assert q.open_interest == 71366
    assert q.best_bid == Decimal("22976")
    assert q.best_ask == Decimal("22980")
    assert q.session == "一般"


def test_futures_quotes_dash_values_are_none():
    row = FUT_ROW.replace(",134,0.59%", ",-,-")
    table = ",".join(FUT_HEADER) + "\n" + row + "\n"
    quotes = futures_quotes(_StubClient(table), ALL_CONTRACTS, date(2025, 1, 3), date(2025, 1, 3))
    assert quotes[0].change is None
    assert quotes[0].change_pct == "-"


def test_futures_quotes_no_data_is_none():
    client = _StubClient("<!DOCTYPE HTML>DateTime error")
    assert futures_quotes(client, "TX", date(2025, 1, 3), date(2025, 1, 3)) is None


def test_futures_quotes_posts_expected_form():
    client = _StubClient(_fut_table())
    futures_quotes(client, "TX", date(2025, 1, 3), date(2025, 1, 6))
    call = client.calls[0]
    assert call["url"] == FUT_DATA_DOWN_URL
    assert call["data"] == {"queryStartDate": "2025/01/03", "queryEndDate": "2025/01/06",
                            "down_type": "1", "commodity_id": "TX", "commodity_id2": ""}


def test_futures_quotes_header_changed_raises():
    client = _StubClient("日期,wrong\na,b\n")
    with pytest.raises(UpstreamFormatError, match="欄位已變更"):
        futures_quotes(client, "TX", date(2025, 1, 3), date(2025, 1, 3))


# ---------------------------------------------------------------- option_quotes

def test_option_quotes_parses_row():
    client = _StubClient(_opt_table())
    quotes = option_quotes(client, "TXO", date(2025, 1, 3), date(2025, 1, 3))
    assert len(quotes) == 1
    q = quotes[0]
    assert q.day == date(2025, 1, 3)
    assert q.contract == "TXO"
    assert q.month == "202501"
    assert q.strike == Decimal("20500.0000")
    assert q.call_put == "買權"
    assert q.open == Decimal("22935")
    assert q.volume == 62488
    assert q.session == "一般"
    assert isinstance(q, OptionQuote)


def test_option_quotes_posts_expected_form():
    client = _StubClient(_opt_table())
    option_quotes(client, ALL_CONTRACTS, date(2025, 1, 3), date(2025, 1, 6))
    call = client.calls[0]
    assert call["url"] == OPT_DATA_DOWN_URL
    assert call["data"] == {"queryStartDate": "2025/01/03", "queryEndDate": "2025/01/06",
                            "down_type": "1", "commodity_id": "all", "commodity_id2": ""}


# ---------------------------------------------------------------- has_regular_session

def test_has_regular_session():
    client = _StubClient(_fut_table())
    quotes = futures_quotes(client, "TX", date(2025, 1, 3), date(2025, 1, 3))
    assert has_regular_session(quotes) is True

    overnight = FUT_ROW.replace(",一般,", ",盤後,")
    table = ",".join(FUT_HEADER) + "\n" + overnight + "\n"
    quotes = futures_quotes(_StubClient(table), "TX", date(2025, 1, 3), date(2025, 1, 3))
    assert has_regular_session(quotes) is False
