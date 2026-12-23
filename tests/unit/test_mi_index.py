"""Unit tests for the MI_INDEX source client (bawan/sources/twse/mi_index.py).

Faithful port of TWSEMCPServer/sources/twse/mi_index.py. Offline: the stub client replays the
canned replies from tests/fixtures/twse/mi_index_quote.json (每日收盤行情 table: HTML directions,
"--" prices, X = 除權息) and mi_index_ind.json (index board: 價格指數／報酬指數 tables, signed
percentages, 特殊處理註記, placeholder table). Spec: bawan.marketdata.mi-index.
"""
import json
from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.caching import day_cache_ttl
from bawan.sources.twse.mi_index import (
    MI_INDEX_URL,
    IndexBoard,
    IndexQuote,
    IndexTable,
    QuoteTable,
    StockQuote,
    index_quotes,
    stock_quotes,
    strip_tags,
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


# --- strip_tags --------------------------------------------------------------------------

def test_strip_tags_removes_html_and_keeps_the_text():
    assert strip_tags("<p style= color:red>+</p>") == "+"
    assert strip_tags("<p style ='color:green'>-</p>") == "-"
    assert strip_tags("<p> </p>") == ""
    assert strip_tags("<p>X</p>") == "X"
    assert strip_tags("5.00") == "5.00"


# --- stock_quotes --------------------------------------------------------------------------

def test_stock_quotes_parses_the_quote_table():
    client = _StubClient(_fixture("mi_index_quote.json"))
    table = stock_quotes(client)
    assert isinstance(table, QuoteTable)
    assert table.date == "20260930"
    assert table.group == "全部(不含權證、牛熊證、可展延牛熊證)"
    tsmc, tcement, csdc, etf = table.quotes
    assert isinstance(tsmc, StockQuote)
    assert tsmc.code == "2330" and tsmc.name == "台積電"
    assert tsmc.volume == 34282491 and tsmc.transactions == 83797 and tsmc.value == 85388527300
    assert (tsmc.open, tsmc.high, tsmc.low, tsmc.close) == (
        Decimal("2495.00"), Decimal("2510.00"), Decimal("2480.00"), Decimal("2480.00"))
    assert tsmc.direction == "+" and tsmc.change_points == Decimal("5.00")
    assert tsmc.change == Decimal("5.00")
    assert tsmc.pe == Decimal("28.75")
    # a day without trades: "--" prices/amounts are None, direction blank, change kept as published
    assert tcement.open is None and tcement.volume == 1000
    assert tcement.direction == "" and tcement.change == Decimal("0.00")
    assert tcement.pe is None
    # direction "-" flips the sign of the unsigned 漲跌價差
    assert csdc.direction == "-" and csdc.change == Decimal("-0.15")
    # "X" = 除權息
    assert etf.code == "0056" and etf.direction == "X"


def test_stock_quotes_industry_group():
    reply = _fixture("mi_index_quote.json")
    reply["tables"][1]["title"] = "115年09月30日 每日收盤行情(半導體業)"
    table = stock_quotes(_StubClient(reply), "24", "20260930")
    assert table.group == "半導體業"


def test_stock_quotes_request_shape():
    client = _StubClient(_fixture("mi_index_quote.json"))
    stock_quotes(client)
    call = client.calls[0]
    assert call["url"] == MI_INDEX_URL
    assert call["params"] == {"response": "json", "type": "ALLBUT0999"}
    assert call["cache_ttl"] == day_cache_ttl("")
    stock_quotes(client, "24", "20260930")
    assert client.calls[1]["params"] == {"response": "json", "type": "24", "date": "20260930"}
    assert client.calls[1]["cache_ttl"] == day_cache_ttl("20260930")


def test_stock_quotes_non_trading_day_is_none():
    reply = {"stat": "很抱歉，沒有符合條件的資料!", "date": "20261004"}
    assert stock_quotes(_StubClient(reply)) is None


def test_stock_quotes_without_a_quote_table_is_none():
    # the IND reply has no 每日收盤行情 table
    assert stock_quotes(_StubClient(_fixture("mi_index_ind.json"))) is None


def test_stock_quotes_empty_table_is_none():
    reply = {"stat": "OK", "date": "20260930",
             "tables": [{"title": "115年09月30日 每日收盤行情(全部)", "fields": [], "data": []}]}
    assert stock_quotes(_StubClient(reply)) is None


# --- index_quotes ---------------------------------------------------------------------------

def test_index_quotes_parses_the_index_board():
    client = _StubClient(_fixture("mi_index_ind.json"))
    board = index_quotes(client, "20260930")
    assert isinstance(board, IndexBoard)
    assert board.date == "20260930"
    # the placeholder table (no title, no rows) is skipped
    assert len(board.tables) == 2
    price, ret = board.tables
    assert isinstance(price, IndexTable)
    assert price.title == "115年09月30日 價格指數(臺灣證券交易所)"
    assert price.quotes == [
        IndexQuote(name="發行量加權股價指數", close=Decimal("26000.50"), direction="+",
                   change_points=Decimal("120.30"), change_pct=Decimal("0.46"), note=""),
        IndexQuote(name="半導體類指數", close=Decimal("1491.44"), direction="-",
                   change_points=Decimal("3.37"), change_pct=Decimal("-0.23"), note="註"),
    ]
    # direction "-" flips the sign of the unsigned 漲跌點數; 漲跌百分比(%) stays as published
    assert price.quotes[1].change == Decimal("-3.37")
    assert ret.title == "報酬指數(跨市場)"
    # the name column is 報酬指數 in the return tables — still the first column
    assert ret.quotes[0].name == "臺灣生技報酬指數"
    assert ret.quotes[0].change == Decimal("87.69")


def test_index_quotes_request_shape():
    client = _StubClient(_fixture("mi_index_ind.json"))
    index_quotes(client, "20260930")
    call = client.calls[0]
    assert call["url"] == MI_INDEX_URL
    assert call["params"] == {"response": "json", "type": "IND", "date": "20260930"}
    assert call["cache_ttl"] == day_cache_ttl("20260930")


def test_index_quotes_non_trading_day_is_none():
    assert index_quotes(_StubClient({"stat": "很抱歉，沒有符合條件的資料!"}), "20260930") is None


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="MI_INDEX"):
        stock_quotes(_StubClient("nope"))
    with pytest.raises(UpstreamFormatError, match="MI_INDEX"):
        index_quotes(_StubClient([1, 2]))
