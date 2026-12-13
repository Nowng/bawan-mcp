"""P2b-faithful unit tests for bawan.sources.taifex.institutional (port of sources/taifex/institutional.py).

Stub-client tests: parsing + call shape, no HTTP. Covers all five download pages.
"""
from datetime import date
from decimal import Decimal

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.taifex import institutional as inst

# totalTableDateDown: 日期,身份別 + 12 figures in 百萬元.
TOTAL_ROW = ("2025/01/03,外資及陸資,32596,1284156.7,27454,1092168.0,5142,191988.7,"
             "183324,6101301.5,146420,5462769.7,36904,638531.8")
# futAndOptDateDown: 日期,身份別 + 期貨12(千元) + 選擇權12(千元).
SPLIT_FUT = ("5142","191988.7","27454","1092168.0","-22312","-900179.3","183324","6101301.5","146420","5462769.7","36904","638531.8")
SPLIT_OPT = ("27454","923456.1","21130","709876.5","6324","213579.6","92077","2815204.9","77127","2382367.9","14950","432837.0")
SPLIT_ROW = "2025/01/03,外資及陸資," + ",".join(SPLIT_FUT) + "," + ",".join(SPLIT_OPT)
# fut/optContractsDateDown: 日期,商品名稱,身份別 + 12 in 千元.
CONTRACT_ROW = ("2025/01/03,臺股期貨,自營商,27454,1092168.0,32596,1284156.7,-5142,-191988.7,"
                "183324,6101301.5,146420,5462769.7,36904,638531.8")
# callsAndPutsDateDown: 日期,商品名稱,買賣權別,身份別 + 12 in 千元 (買方/賣方 wording).
CALLS_ROW = ("2025/01/03,臺指選擇權,CALL,外資及陸資,27454,923456.1,21130,709876.5,6324,213579.6,"
             "92077,2815204.9,77127,2382367.9,14950,432837.0")


class _StubClient:
    def __init__(self, csv_text):
        self.csv_text = csv_text
        self.calls = []

    def fetch_bytes(self, url, data=None, **kwargs):
        self.calls.append({"url": url, "data": data})
        return self.csv_text.encode("cp950")


def _table(header_fields, row):
    return ",".join(header_fields) + "\n" + row + "\n"


# ---------------------------------------------------------------- field builders

def test_long_short_fields_unit_and_prefix():
    fields = inst.long_short_fields("百萬元")
    assert len(fields) == 12
    assert fields[1] == "多方交易契約金額(百萬元)"
    prefixed = inst.long_short_fields("千元", "期貨")
    assert prefixed[0] == "期貨多方交易口數"
    assert prefixed[1] == "期貨多方交易契約金額(千元)"


def test_buy_sell_fields():
    assert len(inst.BUY_SELL_FIELDS) == 12
    assert inst.BUY_SELL_FIELDS[0] == "買方交易口數"


def test_urls():
    base = "https://www.taifex.com.tw/cht/3"
    assert inst.TOTAL_TABLE_DATE_DOWN_URL == f"{base}/totalTableDateDown"
    assert inst.FUT_AND_OPT_DATE_DOWN_URL == f"{base}/futAndOptDateDown"
    assert inst.FUT_CONTRACTS_DATE_DOWN_URL == f"{base}/futContractsDateDown"
    assert inst.OPT_CONTRACTS_DATE_DOWN_URL == f"{base}/optContractsDateDown"
    assert inst.CALLS_AND_PUTS_DATE_DOWN_URL == f"{base}/callsAndPutsDateDown"


# ---------------------------------------------------------------- totals

def test_institutional_totals_parses():
    fields = ("日期", "身份別") + inst.long_short_fields("百萬元")
    client = _StubClient(_table(fields, TOTAL_ROW))
    result = inst.institutional_totals(client, date(2025, 1, 3), date(2025, 1, 3))
    assert len(result) == 1
    row = result[0]
    assert row.day == date(2025, 1, 3)
    assert row.identity == "外資及陸資"
    p = row.positions
    assert p.long_volume == 32596
    assert p.long_value == Decimal("1284156.7")
    assert p.short_volume == 27454
    assert p.net_volume == 5142
    assert p.net_oi == 36904
    assert p.net_oi_value == Decimal("638531.8")


def test_institutional_totals_no_data_is_none():
    fields = ("日期", "身份別") + inst.long_short_fields("百萬元")
    client = _StubClient("<!DOCTYPE HTML>DateTime error")
    assert inst.institutional_totals(client, date(2025, 1, 3), date(2025, 1, 3)) is None


# ---------------------------------------------------------------- split

def test_institutional_split_parses():
    futures, options = inst.long_short_fields("千元", "期貨"), inst.long_short_fields("千元", "選擇權")
    fields = ("日期", "身份別") + futures + options
    client = _StubClient(_table(fields, SPLIT_ROW))
    result = inst.institutional_split(client, date(2025, 1, 3), date(2025, 1, 3))
    row = result[0]
    assert row.futures.long_volume == 5142
    assert row.options.long_volume == 27454
    assert row.options.net_oi_value == Decimal("432837.0")


# ---------------------------------------------------------------- contract pages

def test_futures_contract_positions_posts_commodity_id():
    fields = ("日期", "商品名稱", "身份別") + inst.long_short_fields("千元")
    client = _StubClient(_table(fields, CONTRACT_ROW))
    result = inst.futures_contract_positions(client, date(2025, 1, 3), date(2025, 1, 3), code="TXF")
    assert result[0].contract == "臺股期貨"
    assert result[0].identity == "自營商"
    assert result[0].call_put == ""
    assert result[0].positions.long_volume == 27454
    assert client.calls[0]["url"] == inst.FUT_CONTRACTS_DATE_DOWN_URL
    assert client.calls[0]["data"]["commodityId"] == "TXF"


def test_option_contract_positions():
    fields = ("日期", "商品名稱", "身份別") + inst.long_short_fields("千元")
    client = _StubClient(_table(fields, CONTRACT_ROW))
    result = inst.option_contract_positions(client, date(2025, 1, 3), date(2025, 1, 3))
    assert result[0].positions.net_volume == -5142
    assert client.calls[0]["url"] == inst.OPT_CONTRACTS_DATE_DOWN_URL


def test_calls_puts_positions_reads_call_put():
    fields = ("日期", "商品名稱", "買賣權別", "身份別") + inst.BUY_SELL_FIELDS
    client = _StubClient(_table(fields, CALLS_ROW))
    result = inst.calls_puts_positions(client, date(2025, 1, 3), date(2025, 1, 3))
    row = result[0]
    assert row.call_put == "CALL"
    assert row.identity == "外資及陸資"
    assert row.positions.long_volume == 27454
    assert row.positions.net_volume == 6324
    assert client.calls[0]["url"] == inst.CALLS_AND_PUTS_DATE_DOWN_URL


def test_contract_page_header_changed_raises():
    client = _StubClient("日期,wrong\na,b\n")
    with pytest.raises(UpstreamFormatError, match="欄位已變更"):
        inst.futures_contract_positions(client, date(2025, 1, 3), date(2025, 1, 3))
