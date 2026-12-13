"""P2b-faithful unit tests for bawan.sources.taifex.download (port of TWSEMCPServer/sources/taifex/download.py).

Exercised over HTTP through tests/helpers.scripted_server (do_POST + request recording) so the
form encoding, URL, and cp950 decoding are tested as they travel the wire.
"""
from datetime import date
from decimal import Decimal

import pytest
import requests

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.taifex.download import count, download_table, number, trade_date
from bawan.sources.taifex.helpers import TAIFEX_DOWNLOAD_BASE

CSV = "交易日期,契約,成交量\n2025/01/03,TX,1234\n".encode("cp950")
BAD_CSV = "日期, Wrong\n".encode("cp950")
FIELDS = ("交易日期", "契約", "成交量")


class _LiveClient:
    """Minimal stand-in with the requests surface download_table uses."""

    def fetch_bytes(self, url, data=None, **kwargs):
        resp = requests.request(kwargs.pop("method", "POST"), url, data=data, timeout=60)
        resp.raise_for_status()
        return resp.content


def test_download_table_posts_form_and_parses():
    from tests.helpers import scripted_server
    with scripted_server((200, CSV, "text/csv")) as (base_url, srv):
        url = base_url + "/futDataDown"
        table = download_table(_LiveClient(), url, "futDataDown", FIELDS,
                               date(2025, 1, 3), date(2025, 1, 6), down_type="1", commodity_id="TX", commodity_id2="")
        assert table is not None
        col, rows = table
        assert col == {"交易日期": 0, "契約": 1, "成交量": 2}
        assert rows == [["2025/01/03", "TX", "1234"]]

        (request,) = srv.state["requests"]
        assert request["method"] == "POST"
        assert request["path"] == "/futDataDown"
        body = request["body"].decode()
        assert "queryStartDate=2025%2F01%2F03" in body
        assert "queryEndDate=2025%2F01%2F06" in body
        assert "down_type=1" in body
        assert "commodity_id=TX" in body
        assert "commodity_id2=" in body


def test_download_table_url_uses_taifex_download_base():
    assert TAIFEX_DOWNLOAD_BASE == "https://www.taifex.com.tw/cht/3"
    assert f"{TAIFEX_DOWNLOAD_BASE}/futDataDown".endswith("/futDataDown")


def test_download_table_rejected_query_is_none():
    from tests.helpers import scripted_server
    with scripted_server((200, b"<!DOCTYPE HTML>DateTime error", "text/html")) as (base_url, srv):
        assert download_table(_LiveClient(), base_url + "/futDataDown", "futDataDown", FIELDS,
                              date(2025, 1, 3), date(2025, 1, 6)) is None


def test_download_table_missing_field_raises():
    from tests.helpers import scripted_server
    with scripted_server((200, CSV, "text/csv")) as (base_url, srv):
        with pytest.raises(UpstreamFormatError, match="欄位已變更"):
            download_table(_LiveClient(), base_url + "/x", "x", ("交易日期", "不存在欄位"),
                           date(2025, 1, 3), date(2025, 1, 6))


# ---------------------------------------------------------------- scalar readers

def test_number_parses_decimals_and_dash():
    assert number("22935") == Decimal("22935")
    assert number("22935.5") == Decimal("22935.5")
    assert number("-") is None
    assert number("") is None


def test_count_parses_ints_and_dash():
    assert count("62488") == 62488
    assert count("-") is None
    assert count("") is None


def test_trade_date_parses_slash_format():
    assert trade_date("2025/01/03", "futDataDown") == date(2025, 1, 3)
    with pytest.raises(UpstreamFormatError, match="futDataDown"):
        trade_date("-", "futDataDown")


def test_trade_date_raises_when_empty():
    with pytest.raises(UpstreamFormatError):
        trade_date("", "x")
