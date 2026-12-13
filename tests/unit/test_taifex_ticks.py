"""P2b-faithful unit tests for bawan.sources.taifex.ticks (port of sources/taifex/ticks.py).

The ticks gateway zips a real cp950 CSV per trading day; tests build those zips in-test and serve
them through a stub client that records URLs. No HTTP.
"""
import io
import zipfile
from datetime import date

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.taifex import ticks

HEADER = "成交日期,商品代號,到期月份(週別),成交時間,成交價格,成交數量(B+S),近月價格,遠月價格,開盤集合競價"
ROWS = (
    "20261021,BRF    ,202612     ,202827,3521,22,-,-,",
    "20261021,TX     ,202611     ,084500,22935,3,-,-,",
    "20261022,TXF    ,202610/202611,134414,3751.8,2,-,-,",  # calendar spread: excluded from trades()
)


def _zip_body(rows=ROWS, header=HEADER) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("Daily.csv", (header + "\n" + "\n".join(rows) + "\n").encode("cp950"))
    return buf.getvalue()


class _StubClient:
    def __init__(self, pages_html, zips=None):
        self.pages_html = pages_html
        self.zips = zips or {}
        self.calls = []

    def fetch_bytes(self, url, **kwargs):
        self.calls.append({"url": url, **kwargs})
        if url in self.zips:
            return self.zips[url]
        return self.pages_html.encode("utf-8")


PAGE = '<a href="/file/taifex/Dailydownload/DailydownloadCSV/Daily_2026_10_21.zip">20261021</a>' \
       '<a href="/file/taifex/Dailydownload/DailydownloadCSV/Daily_2026_10_22.zip">20261022</a>'


def test_urls_and_constants():
    assert ticks.PAGE_URL == "https://www.taifex.com.tw/cht/3/dlFutPrevious30DaysSalesData"
    assert ticks.ZIP_BASE == "https://www.taifex.com.tw/file/taifex/Dailydownload/DailydownloadCSV"
    assert ticks.PAGE_CACHE_TTL == 600
    assert ticks.ZIP_CACHE_TTL == 6 * 3600


def test_trading_days_newest_first():
    client = _StubClient(PAGE)
    days = ticks.trading_days(client)
    assert days == ["20261022", "20261021"]
    assert client.calls[0]["headers"] is ticks.TAIFEX_HEADERS
    assert client.calls[0]["cache_ttl"] == ticks.PAGE_CACHE_TTL


def test_trading_days_no_links_raises():
    client = _StubClient("<html>redesigned</html>")
    with pytest.raises(UpstreamFormatError, match="找不到任何檔案連結"):
        ticks.trading_days(client)


def test_trades_filters_contract_and_spreads():
    zip_url = f"{ticks.ZIP_BASE}/Daily_2026_10_21.zip"
    client = _StubClient(PAGE, {zip_url: _zip_body()})
    trades = ticks.trades(client, "20261021", "TX")
    assert len(trades) == 1
    t = trades[0]
    assert t.date == "20261021"
    assert t.month == "202611"
    assert t.time == 84500
    assert t.price == 22935.0
    assert t.volume == 3
    # BRF row exists too; TXF spread row is on the 22nd but contract filter + spread rule exclude it.
    trades = ticks.trades(client, "20261021", "BRF")
    assert len(trades) == 1 and trades[0].price == 3521.0


def test_trades_excludes_calendar_spreads():
    zip_url = f"{ticks.ZIP_BASE}/Daily_2026_10_22.zip"
    client = _StubClient(PAGE, {zip_url: _zip_body()})
    assert ticks.trades(client, "20261022", "TXF") == []  # month "202610/202611" contains "/"


def test_trades_zip_url_and_ttl():
    zip_url = f"{ticks.ZIP_BASE}/Daily_2026_10_21.zip"
    client = _StubClient(PAGE, {zip_url: _zip_body()})
    ticks.trades(client, "20261021", "TX")
    call = client.calls[-1]
    assert call["url"] == zip_url
    assert call["cache_ttl"] == ticks.ZIP_CACHE_TTL


def test_trades_not_a_zip_raises():
    zip_url = f"{ticks.ZIP_BASE}/Daily_2026_10_21.zip"
    client = _StubClient(PAGE, {zip_url: b"not a zip file"})
    with pytest.raises(UpstreamFormatError, match="不是 zip"):
        ticks.trades(client, "20261021", "TX")


def test_trades_bad_number_raises():
    bad = HEADER + "\n" + "20261021,TX     ,202611     ,0845abc,22935,3,-,-,\n"
    zip_url = f"{ticks.ZIP_BASE}/Daily_2026_10_21.zip"
    client = _StubClient(PAGE, {zip_url: _zip_body(rows=[bad.split("\n", 1)[1]])})
    with pytest.raises(UpstreamFormatError, match="格式已變更"):
        ticks.trades(client, "20261021", "TX")


def test_products_sorted_unique():
    zip_url = f"{ticks.ZIP_BASE}/Daily_2026_10_21.zip"
    # The real site's per-day zip holds only that day's rows; the stub serves day-specific content.
    day_rows = [r for r in ROWS if r.startswith("20261021")]
    client = _StubClient(PAGE, {zip_url: _zip_body(rows=day_rows)})
    assert ticks.products(client, "20261021") == ["BRF", "TX"]
