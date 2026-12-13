"""P2b-faithful unit tests for bawan.sources.taifex.helpers (port of TWSEMCPServer/utils/taifex.py).

Fidelity contract: bawan/p2a-d-porting-contract.md. Every behavior asserted here exists in the
reference; assertions are the reference's own documented cases.
"""
from datetime import date, datetime, timedelta
from decimal import Decimal

import pytest

from bawan.sources.taifex import helpers
from bawan.sources.taifex.helpers import (
    TAIFEX_CACHE_TTL,
    TAIFEX_DOWNLOAD_BASE,
    TAIFEX_HEADERS,
    LATEST_LOOKBACK_DAYS,
    LATEST_LOOKUP_BUDGET,
    ParsedCsv,
    SSF_LISTS_CACHE_TTL,
    SSF_LISTS_URL,
    decode_and_parse_csv,
    download_form,
    fetch_period,
    is_contract_code,
    is_stock_code,
    parse_date_range,
    parse_yyyymmdd,
    stock_futures_contracts,
)

# ---------------------------------------------------------------- constants

def test_taifex_download_base_and_headers():
    assert TAIFEX_DOWNLOAD_BASE == "https://www.taifex.com.tw/cht/3"
    assert TAIFEX_HEADERS["User-Agent"].startswith("Mozilla/5.0")
    assert TAIFEX_HEADERS["Accept"] == "application/json"
    assert TAIFEX_CACHE_TTL == 300
    assert LATEST_LOOKBACK_DAYS == 12
    assert LATEST_LOOKUP_BUDGET == 60
    assert SSF_LISTS_URL == "https://openapi.taifex.com.tw/v1/SSFLists"
    assert SSF_LISTS_CACHE_TTL == 6 * 3600


def test_taipei_today_re_exported():
    # Reference re-exports taipei_today from utils.taifex for tools.
    assert helpers.taipei_today is not None
    assert isinstance(helpers.taipei_today(), date)


# ---------------------------------------------------------------- dates

def test_parse_yyyymmdd():
    assert parse_yyyymmdd("20250103") == datetime(2025, 1, 3)


def test_parse_date_range_usable():
    assert parse_date_range("20250101", "20250131", 62) == (datetime(2025, 1, 1), datetime(2025, 1, 31))


def test_parse_date_range_start_after_end():
    result = parse_date_range("20250201", "20250101", 62)
    assert isinstance(result, str)
    assert "不可晚於" in result


def test_parse_date_range_span_cap():
    result = parse_date_range("20250101", "20250401", 62)
    assert isinstance(result, str)
    assert "查詢區間不可超過 62 天" in result


# ---------------------------------------------------------------- CSV decoding

def test_decode_and_parse_csv_rows():
    body = "交易日期,契約\n2025/01/03,TX\n2025/01/06,TX\n".encode("cp950")
    header, rows = decode_and_parse_csv(body)
    assert header == ["交易日期", "契約"]
    assert rows == [["2025/01/03", "TX"], ["2025/01/06", "TX"]]


def test_decode_and_parse_csv_rejected_query_is_none():
    # TAIFEX answers rejected queries with an HTML alert page, not an error status.
    assert decode_and_parse_csv(b"<!DOCTYPE HTML><html>DateTime error</html>") is None
    assert decode_and_parse_csv(b"<html>nothing here</html>") is None


def test_decode_and_parse_csv_header_only_is_none():
    assert decode_and_parse_csv("交易日期,契約\n".encode("cp950")) is None


def test_decode_and_parse_csv_tolerates_trailing_comma_mismatch():
    # optDataDown: trailing comma in the header row not present in data rows.
    body = "契約,到期月份,履約價,\nTX,202501,20500.0000\n".encode("cp950")
    header, rows = decode_and_parse_csv(body)
    assert len(header) == len(rows[0]) + 1
    assert rows[0] == ["TX", "202501", "20500.0000"]


def test_decode_and_parse_csv_cp950_extension_chars():
    # cp950 (Microsoft's Big5), not strict big5: 碁 in 宏碁期貨.
    body = "商品名稱\n宏碁期貨\n".encode("cp950")
    header, rows = decode_and_parse_csv(body)
    assert rows[0][0] == "宏碁期貨"


def test_decode_and_parse_csv_skips_blank_and_short_rows():
    # Reference: min_cols = max(len(header) - 1, 1); blank lines parse as [] and drop out.
    body = "日期,身份別,備註\n2025-01-03,外資及陸資,x\n\n短\n".encode("cp950")
    header, rows = decode_and_parse_csv(body)
    assert rows == [["2025-01-03", "外資及陸資", "x"]]


# ---------------------------------------------------------------- download_form

def test_download_form():
    form = download_form(date(2025, 1, 3), date(2025, 1, 6), down_type="1")
    assert form == {"queryStartDate": "2025/01/03", "queryEndDate": "2025/01/06", "down_type": "1"}


# ---------------------------------------------------------------- code predicates

def test_is_contract_code():
    assert is_contract_code("TX")
    assert is_contract_code("TXF")
    assert is_contract_code("MXF")
    assert not is_contract_code("臺股期貨")


def test_is_stock_code():
    assert is_stock_code("2330")
    assert is_stock_code("0050")
    assert is_stock_code("00878")
    assert not is_stock_code("TXF")


# ---------------------------------------------------------------- stock_futures_contracts

class _StubClient:
    def __init__(self, payload):
        self.payload = payload
        self.calls = []

    def fetch_json(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return self.payload


def test_stock_futures_contracts_maps_and_filters():
    payload = [
        {"Contract": "CDF", "StockCode": "2330", "StockName": "台積電"},
        {"Contract": "QFF", "StockCode": "2330", "StockName": "台積電"},
        {"Contract": "ETF", "StockCode": "0050", "StockName": "元大台灣50"},
    ]
    client = _StubClient(payload)
    assert stock_futures_contracts(client, "2330") == [("CDF", "台積電"), ("QFF", "台積電")]
    url, kwargs = client.calls[0]
    assert url == SSF_LISTS_URL
    assert kwargs["headers"] is TAIFEX_HEADERS
    assert kwargs["cache_ttl"] == SSF_LISTS_CACHE_TTL


def test_stock_futures_contracts_bad_shape_raises():
    client = _StubClient({"not": "a list"})
    with pytest.raises(ValueError, match="SSFLists 回傳格式已變更"):
        stock_futures_contracts(client, "2330")


# ---------------------------------------------------------------- fetch_period

def test_fetch_period_explicit_range(monkeypatch):
    calls = []

    def fetch(start, end):
        calls.append((start, end))
        return "data"

    monkeypatch.setattr(helpers, "taipei_today", lambda: date(2025, 1, 6))
    fetched, label, error = fetch_period(fetch, "20250101", "20250103", 62)
    assert (fetched, label, error) == ("data", "20250101～20250103", None)
    assert calls == [(datetime(2025, 1, 1), datetime(2025, 1, 3))]


def test_fetch_period_bad_range_returns_message():
    fetched, label, error = fetch_period(lambda s, e: "x", "20250201", "20250101", 62)
    assert fetched is None
    assert error is not None and "不可晚於" in error


def test_fetch_period_latest_day_walks_back(monkeypatch):
    today = date(2025, 1, 6)
    monkeypatch.setattr(helpers, "taipei_today", lambda: today)
    seen = []

    def fetch(start, end):
        seen.append(start)
        return "data" if start <= today - timedelta(days=3) else None  # 3 empty days first

    fetched, label, error = fetch_period(fetch, "", "", 62)
    assert fetched == "data"
    assert label == "20250103（最新交易日）"
    assert error is None
    assert len(seen) == 4  # today + 3 walk-back days


def test_fetch_period_exhausted_lookback(monkeypatch):
    today = date(2025, 1, 6)
    monkeypatch.setattr(helpers, "taipei_today", lambda: today)
    seen = []

    def fetch(start, end):
        seen.append(start)
        return None  # nothing ever published

    fetched, label, error = fetch_period(fetch, "", "", 62)
    assert (fetched, label, error) == (None, "最新交易日", None)
    assert len(seen) == LATEST_LOOKBACK_DAYS


def test_fetch_period_is_complete_skips_partial_day(monkeypatch):
    today = date(2025, 1, 6)
    monkeypatch.setattr(helpers, "taipei_today", lambda: today)
    calls = []

    def fetch(start, end):
        calls.append(start)
        return "partial"  # never "complete"

    fetched, label, error = fetch_period(fetch, "", "", 62, is_complete=lambda p: p == "complete")
    assert (fetched, label, error) == (None, "最新交易日", None)
    assert len(calls) == LATEST_LOOKBACK_DAYS
