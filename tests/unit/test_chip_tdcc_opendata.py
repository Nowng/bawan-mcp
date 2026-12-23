"""Unit tests for the TDCC open-data 1-5 集保戶股權分散表 source (bawan/sources/tdcc/opendata.py).

Faithful port of TWSEMCPServer/sources/tdcc/opendata.py. Offline: a stub client replays a small
UTF-8-BOM CSV bytes fixture (the real file is ~2.3 MB, ~70,000 rows, 17 持股分級 levels per
security, only the latest week) — no network.
"""
import dataclasses
from datetime import date
from decimal import Decimal

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.tdcc.levels import LevelHolding
from bawan.sources.tdcc.opendata import (
    CACHE_TTL,
    FIELDS,
    SOURCE,
    URL,
    Distribution,
    latest_distribution,
)

_HEADER = "資料日期,證券代號,持股分級,人數,股數,占集保庫存數比例%"
_CSV = "\n".join([
    _HEADER,
    "20261008,2330  ,1,2459344,287438824,1.10",
    "20261008,2330  ,2,1000000,500000000,2.00",
    "",
    "20261008,2330  ,17,3007088,25932370067,100.00",
    "20261008,0050  ,1,500000,600000000,0.50",
    "",
])
_CSV_BOM = _CSV.encode("utf-8-sig")  # the real file is UTF-8 with BOM; the port decodes "utf-8-sig"


class _StubClient:
    def __init__(self, payload: bytes):
        self._payload = payload
        self.calls = []

    def fetch_bytes(self, url, **kwargs):
        self.calls.append({"url": url, **kwargs})
        return self._payload


def test_constants():
    assert URL == "https://opendata.tdcc.com.tw/getOD.ashx?id=1-5"
    assert CACHE_TTL == 3600
    assert SOURCE == "集保股權分散表 CSV"
    assert FIELDS == ("資料日期", "證券代號", "持股分級", "人數", "股數", "占集保庫存數比例%")


def test_request_shape():
    client = _StubClient(_CSV_BOM)
    latest_distribution(client, "2330")
    assert client.calls == [{"url": URL, "timeout": 60, "cache_ttl": CACHE_TTL}]


def test_parses_the_fixture():
    dist = latest_distribution(_StubClient(_CSV_BOM), "2330")
    assert isinstance(dist, Distribution)
    assert dist.date == date(2026, 10, 8)
    assert dist.levels == [
        LevelHolding(level=1, people=2459344, shares=287438824, pct=Decimal("1.10")),
        LevelHolding(level=2, people=1000000, shares=500000000, pct=Decimal("2.00")),
        LevelHolding(level=17, people=3007088, shares=25932370067, pct=Decimal("100.00")),
    ]


def test_code_is_matched_against_the_padded_column():
    # 證券代號 is space-padded to six characters in the file; the lookup code is not.
    dist = latest_distribution(_StubClient(_CSV_BOM), "0050")
    assert dist is not None
    assert dist.levels == [LevelHolding(level=1, people=500000, shares=600000000, pct=Decimal("0.50"))]


def test_no_rows_for_the_code_is_none():
    assert latest_distribution(_StubClient(_CSV_BOM), "9999") is None


def test_distribution_is_frozen():
    dist = latest_distribution(_StubClient(_CSV_BOM), "2330")
    with pytest.raises(dataclasses.FrozenInstanceError):
        dist.date = date(2026, 1, 1)


def test_empty_file_is_an_error():
    with pytest.raises(UpstreamFormatError, match="是空檔案"):
        latest_distribution(_StubClient(b""), "2330")


def test_changed_header_is_an_error():
    body = "資料日期,證券代號,人數,股數,占集保庫存數比例%\n20261008,2330,1,2,3.0\n".encode("utf-8-sig")
    with pytest.raises(UpstreamFormatError, match="欄位已變更，找不到 \\['持股分級'\\]"):
        latest_distribution(_StubClient(body), "2330")


def test_row_width_mismatch_is_an_error():
    body = (_CSV + "20261008,2330,3\n").encode("utf-8-sig")
    with pytest.raises(UpstreamFormatError, match="資料列有 3 欄，表頭有 6 欄"):
        latest_distribution(_StubClient(body), "2330")


def test_bad_numbers_are_an_error():
    body = (_HEADER + "\n20261008,2330  ,一,2,3,4.0\n").encode("utf-8-sig")
    with pytest.raises(UpstreamFormatError, match="數字格式已變更"):
        latest_distribution(_StubClient(body), "2330")


def test_bad_date_is_an_error():
    body = (_HEADER + "\n2026-10-08,2330  ,1,2,3,4.0\n").encode("utf-8-sig")
    with pytest.raises(UpstreamFormatError, match="資料日期格式已變更"):
        latest_distribution(_StubClient(body), "2330")


def test_blank_lines_in_the_data_are_skipped():
    # The fixture carries blank lines between rows; they are skipped, not parsed as rows.
    dist = latest_distribution(_StubClient(_CSV_BOM), "2330")
    assert [h.level for h in dist.levels] == [1, 2, 17]


def test_blank_only_file_reads_as_an_empty_header():
    # csv.reader yields [] per blank line, so rows[0] is the empty header: a column error, not 是空檔案.
    with pytest.raises(UpstreamFormatError, match="欄位已變更，找不到 \\['資料日期'.*目前欄位：\\[\\]"):
        latest_distribution(_StubClient(b"\n\n"), "2330")
