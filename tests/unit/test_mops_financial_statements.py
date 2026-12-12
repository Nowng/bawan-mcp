"""Unit tests for the MOPS financial-statements client (bawan/sources/mops/financial_statements.py).

Faithful port of TWSEMCPServer/sources/mops/financial_statements.py. Fully offline: canned MOPS
JSON replies from tests/fixtures/mops/ replayed through a stub client; edge cases built inline.
"""
import json
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.mops.financial_statements import financial_statement

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "mops"


def _fixture(name: str) -> Dict[str, Any]:
    return json.loads((_FIXTURES / name).read_bytes().decode("utf-8"))


class _StubClient:
    """Minimal stand-in for TWSEAPIClient recording calls and replaying canned replies."""

    def __init__(self, routes: Dict[str, Any] = None):
        self._routes = routes or {}
        self.json_calls: List[Dict[str, Any]] = []

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        self.json_calls.append({"url": url, "json_body": json_body, "cache_ttl": cache_ttl})
        reply = self._routes[url.rsplit("/", 1)[-1]]
        return reply(json_body) if callable(reply) else reply


def _reply(titles: List[Dict[str, Any]], rows: List[List[str]]) -> Dict[str, Any]:
    return {"code": 200, "message": "查詢成功",
            "result": {"companyAbbreviation": "測試公司", "reportType": "合併", "titles": titles,
                       "reportList": rows}}


# --- happy path --------------------------------------------------------------------

def test_latest_income_query_body_and_columns():
    client = _StubClient({"t164sb04": _fixture("t164sb04_income.json")})
    stmt = financial_statement(client, "income", "2330")
    assert client.json_calls[0]["url"] == "https://mops.twse.com.tw/mops/api/t164sb04"
    assert client.json_calls[0]["json_body"] == {"companyId": "2330", "dataType": "1", "year": "",
                                                 "season": "", "subsidiaryCompanyId": ""}
    assert stmt.name == "台積電"
    assert stmt.report_type == "合併"
    assert stmt.columns == ("114年第2季 金額", "114年第2季 %", "113年第2季 金額", "113年第2季 %",
                            "114年01月01日至114年06月30日 金額", "114年01月01日至114年06月30日 %",
                            "113年01月01日至113年06月30日 金額", "113年01月01日至113年06月30日 %")


def test_income_lines_levels_headings_and_decimals():
    client = _StubClient({"t164sb04": _fixture("t164sb04_income.json")})
    stmt = financial_statement(client, "income", "2330", 114, 2)
    assert client.json_calls[0]["json_body"] == {"companyId": "2330", "dataType": "2", "year": "114",
                                                 "season": "2", "subsidiaryCompanyId": ""}
    lines = {ln.item: ln for ln in stmt.lines}
    revenue = lines["營業收入合計"]
    assert revenue.level == 0
    assert not revenue.is_heading
    assert revenue.values[:4] == (Decimal("933791869"), Decimal("100.00"), Decimal("673510177"),
                                  Decimal("100.00"))
    expenses = lines["營業費用"]
    assert expenses.is_heading
    assert all(value is None for value in expenses.values)
    assert lines["推銷費用"].level == 2
    assert not lines["推銷費用"].is_heading
    assert lines["其他收益及費損淨額"].level == 1
    assert lines["其他收益及費損淨額"].values[:4] == (Decimal("562739"), Decimal("0.06"),
                                                     Decimal("-1273626"), Decimal("-0.19"))
    assert lines["基本每股盈餘"].values[:4] == (Decimal("15.36"), None, Decimal("9.56"), None)


def test_kind_selects_the_api_and_body():
    client = _StubClient({"t164sb03": _fixture("t164sb04_income.json"),
                          "t164sb05": _fixture("t164sb05_cashflow.json")})
    financial_statement(client, "balance", "2330", 114, 2)
    financial_statement(client, "cashflow", "2330", 102, 4)
    assert [call["url"].rsplit("/", 1)[-1] for call in client.json_calls] == ["t164sb03", "t164sb05"]
    assert client.json_calls[0]["json_body"]["dataType"] == "2"
    assert client.json_calls[1]["json_body"] == {"companyId": "2330", "dataType": "2", "year": "102",
                                                 "season": "4", "subsidiaryCompanyId": ""}


def test_cashflow_columns_and_negative_amounts():
    stmt = financial_statement(_StubClient({"t164sb05": _fixture("t164sb05_cashflow.json")}),
                               "cashflow", "2330")
    assert stmt.columns == ("114年度 金額", "113年度 金額")
    assert stmt.lines[0].is_heading  # 營業活動之現金流量－間接法
    assert stmt.lines[2].item == "利息收入"
    assert stmt.lines[2].values == (Decimal("-105739081"), Decimal("-87213399"))


# --- edge cases --------------------------------------------------------------------

def test_no_matching_data_returns_none():
    reply = {"code": 406, "message": "查無相符資料", "result": None}
    assert financial_statement(_StubClient({"t164sb04": reply}), "income", "2330", 119, 1) is None


def test_empty_report_list_returns_none():
    reply = _fixture("t164sb04_income.json")
    reply["result"]["reportList"] = []
    assert financial_statement(_StubClient({"t164sb04": reply}), "income", "2330") is None


def test_row_width_mismatch_raises_upstream_format_error():
    titles = [{"main": "會計項目"}, {"main": "114年第1季 金額"}]
    client = _StubClient({"t164sb04": _reply(titles, [["營業收入合計", "1", "2"]])})
    with pytest.raises(UpstreamFormatError, match="資料列與 titles 對不上"):
        financial_statement(client, "income", "2330", 114, 1)


def test_non_numeric_cell_raises_upstream_format_error():
    titles = [{"main": "會計項目"}, {"main": "114年第1季 金額"}]
    client = _StubClient({"t164sb04": _reply(titles, [["營業收入合計", "abc"]])})
    with pytest.raises(UpstreamFormatError, match="數字格式已變更"):
        financial_statement(client, "income", "2330", 114, 1)


def test_changed_titles_raise_upstream_format_error():
    titles = [{"main": "項目"}, {"main": "金額"}]  # the 會計項目 column is gone
    client = _StubClient({"t164sb04": _reply(titles, [["營業收入合計", "1"]])})
    with pytest.raises(UpstreamFormatError, match="欄位已變更"):
        financial_statement(client, "income", "2330", 114, 1)
