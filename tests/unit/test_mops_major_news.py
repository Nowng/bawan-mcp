"""Unit tests for the MOPS major-news clients (bawan/sources/mops/major_news.py: t05st01 重大訊息
查詢 + t05st02 市場重大訊息公告). Faithful port of TWSEMCPServer/sources/mops/major_news.py. Fully
offline: canned MOPS JSON replies from tests/fixtures/mops/ replayed through a stub client."""
import json
from pathlib import Path
from typing import Any, Dict, List

from bawan.sources.mops.major_news import (
    NewsLink,
    company_news,
    market_news,
    news_detail,
)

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


# --- company_news (t05st01) -----------------------------------------------------------

def test_company_news_announcements():
    news = company_news(_StubClient({"t05st01": _fixture("t05st01.json")}), "2330", 115)
    assert news.name == "台積電"
    eps, other = news.announcements
    assert eps.code == "2330"
    assert eps.name == "台積電"
    assert eps.date == "115/10/15"
    assert eps.time == "15:21:38"
    assert eps.subject == "台積公司2026年第三季每股盈餘新台幣29.43元"
    assert eps.link == NewsLink(api_name="t05st01_detail",
                                parameters={"companyId": "2330", "marketKind": "sii",
                                            "enterDate": "1151015", "serialNumber": "1"})
    assert eps.market == "sii"
    # a "?" 詳細資料 cell is not a link object
    assert other.link is None
    assert other.market == ""


def test_company_news_body_and_url():
    client = _StubClient({"t05st01": _fixture("t05st01.json")})
    company_news(client, "2330", 115)
    assert client.json_calls[0]["url"] == "https://mops.twse.com.tw/mops/api/t05st01"
    assert client.json_calls[0]["json_body"] == {"companyId": "2330", "year": "115", "month": "all",
                                                 "firstDay": "", "lastDay": ""}


# --- market_news (t05st02) --------------------------------------------------------------

def test_market_news_parsed():
    client = _StubClient({"t05st02": _fixture("t05st02.json")})
    announcements = market_news(client, "20261021")
    assert len(announcements) == 1
    announcement = announcements[0]
    assert announcement.code == "3712"
    assert announcement.name == "永崴投控"
    assert announcement.market == "otc"
    # the 主旨 cell keeps its embedded newline — list rows are not stripped
    assert announcement.subject == "公告本公司115年第一次\r\n股東臨時會重要決議事項"
    assert announcement.link == NewsLink(api_name="t05st02_detail",
                                         parameters={"companyId": "3712", "marketKind": "otc",
                                                     "enterDate": "1151021", "serialNumber": "1"})
    assert client.json_calls[0]["url"] == "https://mops.twse.com.tw/mops/api/t05st02"
    assert client.json_calls[0]["json_body"] == {"year": "115", "month": "10", "day": "21"}


# --- news_detail --------------------------------------------------------------------------

def test_news_detail_strips_cells():
    client = _StubClient({"t05st01_detail": _fixture("t05st01_detail.json")})
    link = NewsLink(api_name="t05st01_detail",
                    parameters={"companyId": "2330", "marketKind": "sii",
                                "enterDate": "1151015", "serialNumber": "1"})
    detail = news_detail(client, link)
    assert detail.date == "115/10/15"
    assert detail.time == "15:21:38"
    assert detail.spokesperson == "黃仁昭"  # the raw cell is right-padded with spaces
    assert detail.spokesperson_title == "資深副總經理暨財務長"
    assert detail.subject == "台積公司2026年第三季每股盈餘新台幣29.43元"
    assert detail.clause == "第51款"
    assert detail.fact_date == "115/10/15"
    assert detail.text == "1.事實發生日:115/10/15\n2.公司名稱:國家發展委員會作業及分工簡報"
    assert client.json_calls[0]["url"] == "https://mops.twse.com.tw/mops/api/t05st01_detail"
    assert client.json_calls[0]["json_body"] == link.parameters


# --- edge cases -----------------------------------------------------------------------------

def test_no_matching_data():
    no_data = {"code": 406, "message": "查無相符資料", "result": None}
    assert company_news(_StubClient({"t05st01": no_data}), "9999", 115) is None
    assert market_news(_StubClient({"t05st02": no_data}), "20261025") == []


def test_empty_data_returns_empty_list():
    empty = {"code": 200, "message": "查詢成功", "result": {"titles": [{"main": "公司代號"}], "data": []}}
    assert market_news(_StubClient({"t05st02": empty}), "20261021") == []
