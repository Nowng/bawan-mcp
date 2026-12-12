"""Unit tests for the NDC (國家發展委員會) indicators source client (bawan/sources/ndc/indicators.py).

Faithful port of TWSEMCPServer/sources/ndc/indicators.py. Offline: the 6099 zip and 6100 CSV are canned in
tests/fixtures/ndc/ (representative rows shaped like the reference module's docstring); network calls use a
stub client.
"""
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.ndc.indicators import (
    BUSINESS_CYCLE_ZIP_URL,
    CACHE_TTL,
    PMI_CSV_URL,
    business_cycle,
    pmi,
)

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "ndc"


def _fixture(name: str) -> bytes:
    return (_FIXTURES / name).read_bytes()


class _StubClient:
    """Minimal stand-in for TWSEAPIClient recording calls and replaying canned replies."""

    def __init__(self, body: bytes = b""):
        self._body = body
        self.bytes_calls = []

    def fetch_bytes(self, url, timeout=None, cache_ttl=0):
        self.bytes_calls.append({"url": url, "timeout": timeout, "cache_ttl": cache_ttl})
        return self._body


def test_business_cycle_signal_table_columns_months_and_blank_values():
    table = business_cycle(_StubClient(_fixture("cycle.zip")), "signal")
    assert table.columns[0] == "領先指標綜合指數"
    assert table.columns[-2:] == ("景氣對策信號綜合分數", "景氣對策信號")
    first, yellow_blue, latest = table.rows
    # Oldest month first; "-" values become None.
    assert (first.year, first.month, first.values[-2:]) == (1982, 1, (None, None))
    # 燈號 colours are printed with a trailing space; the parser strips it.
    assert yellow_blue.values[-1] == "黃藍"
    assert (latest.year, latest.month, latest.values[-2:]) == (2026, 8, ("41", "紅"))


def test_business_cycle_coincident_blank_latest_values():
    table = business_cycle(_StubClient(_fixture("cycle.zip")), "coincident")
    # "" (the latest month's not-yet-published series) becomes None.
    assert table.rows[0].values[:3] == ("145.97", None, None)


def test_business_cycle_requests_zip_with_cache_ttl():
    client = _StubClient(_fixture("cycle.zip"))
    business_cycle(client, "signal")
    call = client.bytes_calls[0]
    assert call["url"] == BUSINESS_CYCLE_ZIP_URL
    assert call["timeout"] == 60
    assert call["cache_ttl"] == CACHE_TTL


def test_pmi_table_and_header_only_csv():
    table = pmi(_StubClient(_fixture("pmi.csv")))
    assert table.columns == ("PMI", "NMI")
    assert [(r.year, r.month, r.values) for r in table.rows] == [
        (2012, 7, ("47.1", None)),
        (2026, 9, ("63.4", "56.9")),
    ]
    # A CSV with only its header has no rows → None.
    assert pmi(_StubClient("\ufeffDate,PMI,NMI\n".encode("utf-8"))) is None


def test_ndc_format_changes_raise():
    # The zip does not contain the requested table.
    with pytest.raises(UpstreamFormatError, match="找不到 領先指標構成項目"):
        business_cycle(_StubClient(_fixture("cycle.zip")), "leading")
    # The download is not a zip (the link may have expired).
    with pytest.raises(UpstreamFormatError, match="不是 zip"):
        business_cycle(_StubClient(b"<html>moved</html>"), "signal")
    # The Date column was renamed.
    with pytest.raises(UpstreamFormatError, match="Date"):
        pmi(_StubClient("年月,PMI,NMI\n202609,63.4,56.9\n".encode("utf-8")))
    # The Date is no longer YYYYMM.
    with pytest.raises(UpstreamFormatError, match="YYYYMM"):
        pmi(_StubClient("Date,PMI,NMI\n2026-09,63.4,56.9\n".encode("utf-8")))
    # A row's column count does not match the header.
    with pytest.raises(UpstreamFormatError, match="資料列有 2 欄"):
        pmi(_StubClient("Date,PMI,NMI\n202609,63.4\n".encode("utf-8")))