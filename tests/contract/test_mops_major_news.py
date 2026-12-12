"""Contract tests for the MOPS major-news tool (D6, node ``bawan.marketdata.mops-major-news``).

Offline: no MCP server process, no live API. Registration is inspected through a real
``ToolRegistrar`` over ``FastMCP``; the render path runs the registered tool function against
canned ``CompanyNews`` / ``Announcement`` rows with the B6 gateways (``company_news``,
``market_news``, ``news_detail``) and ``taipei_today`` patched at the tool module's boundary —
the same seams the ported tool calls them through. Verifies the faithful port of
``TWSEMCPServer/tools/mops/major_news.py``.
"""

import asyncio
from datetime import datetime

import pytest
from fastmcp import FastMCP

from bawan.market_data.mops import major_news
from bawan.platform.registry import RegisteredTools, ToolRegistrar
from bawan.sources.mops.major_news import (
    Announcement,
    AnnouncementDetail,
    CompanyNews,
    NewsLink,
)


TOOL_NAMES = {"get_company_major_news"}


class _StubClient:
    pass


def _register():
    mcp = FastMCP("t")
    registered = RegisteredTools()
    registrar = ToolRegistrar(mcp, tags=frozenset({"mops"}), registered=registered)
    major_news.register_tools(registrar, client=_StubClient())
    return mcp, registered


def _fn(mcp, name):
    return asyncio.run(mcp.get_tool(name)).fn


def _link(market="sii"):
    return NewsLink("t05st02_detail", {"companyId": "2330", "marketKind": market})


def _ann(code="2330", name="台積電", date="115/09/10", time="14:16:41", subject="主旨", link=None):
    return Announcement(code=code, name=name, date=date, time=time, subject=subject, link=link)


def _detail(clause="第20款", fact_date="115/09/08", spokesperson="發言人甲",
            spokesperson_title="職稱", text="說明全文"):
    return AnnouncementDetail(date="115/09/10", time="14:16:41", spokesperson=spokesperson,
                              spokesperson_title=spokesperson_title, subject="主旨",
                              clause=clause, fact_date=fact_date, text=text)


def _patch(monkeypatch, news=None, market_rows=None, detail=None,
           company_calls=None, market_calls=None, detail_calls=None, today=None):
    def fake_company_news(client, code, roc_year):
        if company_calls is not None:
            company_calls.append((code, roc_year))
        return news

    def fake_market_news(client, date):
        if market_calls is not None:
            market_calls.append(date)
        if callable(market_rows):
            return market_rows(date)
        return market_rows if market_rows is not None else []

    def fake_news_detail(client, link):
        if detail_calls is not None:
            detail_calls.append(link)
        return detail

    monkeypatch.setattr(major_news, "company_news", fake_company_news)
    monkeypatch.setattr(major_news, "market_news", fake_market_news)
    monkeypatch.setattr(major_news, "news_detail", fake_news_detail)
    if today is not None:
        monkeypatch.setattr(major_news, "taipei_today", lambda: today)


# --- registration ---


def test_registers_exactly_one_tool():
    _, registered = _register()
    assert set(registered.tags) == TOOL_NAMES
    assert all(tags == frozenset({"mops"}) for tags in registered.tags.values())
    assert registered.structured == set()


# --- company mode ---


def test_company_mode_default_year_and_full_text(monkeypatch):
    mcp, _ = _register()
    company_calls, detail_calls = [], []
    news = CompanyNews(name="台積電", announcements=[
        _ann(date="115/09/10", time="14:16:41", subject="主旨第一則", link=_link()),
        _ann(date="115/09/09", time="10:00:00", subject="主旨第二則", link=None),
    ])
    _patch(monkeypatch, news=news, detail=_detail(),
           company_calls=company_calls, detail_calls=detail_calls)
    out = _fn(mcp, "get_company_major_news")(code="2330", year="2026")
    assert company_calls == [("2330", 115)]
    assert len(detail_calls) == 1
    assert out == (
        "【台積電(2330) 重大訊息 民國115年】（共 2 則，由新到舊，每頁最多 10 則含全文）\n\n"
        "115/09/10 14:16:41 | 主旨第一則\n"
        "  符合條款:第20款 | 事實發生日:115/09/08 | 發言人:發言人甲（職稱）\n"
        "  說明:說明全文\n"
        "115/09/09 10:00:00 | 主旨第二則"
    )


def test_company_mode_sorted_newest_first_regardless_of_source_order(monkeypatch):
    mcp, _ = _register()
    news = CompanyNews(name="台積電", announcements=[
        _ann(date="115/09/09", time="10:00:00", subject="舊"),
        _ann(date="115/09/10", time="09:00:00", subject="新"),
    ])
    _patch(monkeypatch, news=news)
    out = _fn(mcp, "get_company_major_news")(code="2330", year="2026")
    assert out.index("新") < out.index("舊")


def test_company_mode_name_falls_back_to_row_name(monkeypatch):
    mcp, _ = _register()
    news = CompanyNews(name="", announcements=[_ann(name="台積電")])
    _patch(monkeypatch, news=news)
    out = _fn(mcp, "get_company_major_news")(code="2330", year="2026")
    assert out.startswith("【台積電(2330) 重大訊息 民國115年】")


def test_company_mode_date_filter_and_header(monkeypatch):
    mcp, _ = _register()
    company_calls = []
    news = CompanyNews(name="台積電", announcements=[
        _ann(date="115/09/10", time="14:16:41", link=_link()),
        _ann(date="115/09/09", time="10:00:00", link=None),
    ])
    _patch(monkeypatch, news=news, company_calls=company_calls, detail=_detail())
    out = _fn(mcp, "get_company_major_news")(code="2330", date="20260910")
    assert company_calls == [("2330", 115)]
    assert out == (
        "【台積電(2330) 重大訊息 民國115年（115/09/10）】（共 1 則，由新到舊，每頁最多 10 則含全文）\n\n"
        "115/09/10 14:16:41 | 主旨\n"
        "  符合條款:第20款 | 事實發生日:115/09/08 | 發言人:發言人甲（職稱）\n"
        "  說明:說明全文"
    )


def test_company_mode_default_year_from_taipei_today(monkeypatch):
    mcp, _ = _register()
    company_calls = []
    _patch(monkeypatch, news=None, company_calls=company_calls, today=datetime(2026, 3, 1))
    out = _fn(mcp, "get_company_major_news")(code="2330")
    assert company_calls == [("2330", 115)]
    assert out == "查無 2330 在 民國115年 的重大訊息"


def test_company_mode_year_taken_from_date_when_year_empty(monkeypatch):
    mcp, _ = _register()
    company_calls = []
    _patch(monkeypatch, news=None, company_calls=company_calls)
    _fn(mcp, "get_company_major_news")(code="2330", date="20250210")
    assert company_calls == [("2330", 114)]


def test_company_mode_no_data_without_date(monkeypatch):
    mcp, _ = _register()
    _patch(monkeypatch, news=None)
    out = _fn(mcp, "get_company_major_news")(code="2330", year="2026")
    assert out == "查無 2330 在 民國115年 的重大訊息"


def test_company_mode_no_data_with_date_uses_roc_day_scope(monkeypatch):
    mcp, _ = _register()
    _patch(monkeypatch, news=CompanyNews(name="台積電", announcements=[]))
    out = _fn(mcp, "get_company_major_news")(code="2330", date="20260910")
    assert out == "查無 2330 在 115/09/10 的重大訊息"


def test_company_mode_multiline_subject_collapsed_to_one_line(monkeypatch):
    mcp, _ = _register()
    news = CompanyNews(name="台積電", announcements=[_ann(subject="主旨\n\t第二 行")])
    _patch(monkeypatch, news=news)
    out = _fn(mcp, "get_company_major_news")(code="2330", year="2026")
    assert "115/09/10 14:16:41 | 主旨 第二 行" in out


def test_company_mode_page_capped_at_max_detailed(monkeypatch):
    mcp, _ = _register()
    detail_calls = []
    announcements = [
        _ann(date="115/09/10", time=f"{i:02d}:00:00", subject=f"主旨{i}", link=_link())
        for i in range(1, 13)
    ]
    _patch(monkeypatch, news=CompanyNews(name="台積電", announcements=announcements),
           detail=None, detail_calls=detail_calls)
    out = _fn(mcp, "get_company_major_news")(code="2330", year="2026", limit=50, offset=0)
    assert len(detail_calls) == 10  # at most MAX_DETAILED full texts per page
    assert out.startswith(
        "【台積電(2330) 重大訊息 民國115年】（共 12 則，由新到舊，顯示第 1–10 則，每頁最多 10 則含全文）\n"
    )
    assert "115/09/10 12:00:00 | 主旨12" in out
    assert "115/09/10 03:00:00 | 主旨3" in out
    assert "115/09/10 02:00:00 | 主旨2" not in out
    assert out.endswith("\n... 還有 2 則，使用 offset=10 查看更多")


def test_company_mode_out_of_range_offset(monkeypatch):
    mcp, _ = _register()
    news = CompanyNews(name="台積電", announcements=[_ann(), _ann(time="10:00:00")])
    _patch(monkeypatch, news=news)
    out = _fn(mcp, "get_company_major_news")(code="2330", year="2026", limit=30, offset=2)
    assert out == "offset=2 已超出範圍，2330 的重大訊息共 2 筆。"


# --- market mode ---


def test_market_mode_explicit_date(monkeypatch):
    mcp, _ = _register()
    market_calls = []
    rows = [_ann(date="115/09/29", time="10:00:00", subject="主旨", link=_link("sii"))]
    _patch(monkeypatch, market_rows=rows, market_calls=market_calls)
    out = _fn(mcp, "get_company_major_news")(date="20260929")
    assert market_calls == ["20260929"]
    assert out == (
        "【查詢日 20260929 全市場重大訊息】（共 1 則；指定 code 可看各則全文）\n\n"
        "115/09/29 10:00:00 | 上市 2330 台積電 | 主旨"
    )


def test_market_mode_filters_by_market_and_labels(monkeypatch):
    mcp, _ = _register()
    rows = [
        _ann(date="115/09/29", time="10:00:00", link=_link("sii")),
        _ann(code="2317", name="鴻海", date="115/09/29", time="11:00:00", link=_link("otc")),
    ]
    _patch(monkeypatch, market_rows=rows)
    out = _fn(mcp, "get_company_major_news")(date="20260929", market="otc")
    assert out == (
        "【查詢日 20260929 全市場重大訊息】（共 1 則；指定 code 可看各則全文）\n\n"
        "115/09/29 11:00:00 | 上櫃 2317 鴻海 | 主旨"
    )


def test_market_mode_unknown_market_label_falls_back_to_raw(monkeypatch):
    mcp, _ = _register()
    rows = [_ann(date="115/09/29", time="10:00:00", link=_link("xyz"))]
    _patch(monkeypatch, market_rows=rows)
    out = _fn(mcp, "get_company_major_news")(date="20260929")
    assert "115/09/29 10:00:00 | xyz 2330 台積電 | 主旨" in out


def test_market_mode_explicit_date_no_rows(monkeypatch):
    mcp, _ = _register()
    market_calls = []
    _patch(monkeypatch, market_rows=[], market_calls=market_calls)
    out = _fn(mcp, "get_company_major_news")(date="20260929")
    assert market_calls == ["20260929"]
    assert out == "查無 20260929 的重大訊息"


def test_market_mode_out_of_range_offset(monkeypatch):
    mcp, _ = _register()
    rows = [_ann(date="115/09/29", time="10:00:00"), _ann(date="115/09/29", time="11:00:00")]
    _patch(monkeypatch, market_rows=rows)
    out = _fn(mcp, "get_company_major_news")(date="20260929", limit=30, offset=5)
    assert out == "offset=5 已超出範圍，20260929 的重大訊息共 2 筆。"


def test_market_mode_lookback_walks_ten_days_then_gives_up(monkeypatch):
    mcp, _ = _register()
    market_calls = []
    _patch(monkeypatch, market_rows=[], market_calls=market_calls, today=datetime(2026, 3, 1))
    out = _fn(mcp, "get_company_major_news")()
    assert market_calls == [f"2026{m:02d}{d:02d}" for m, d in
                            [(3, 1), (2, 28), (2, 27), (2, 26), (2, 25),
                             (2, 24), (2, 23), (2, 22), (2, 21), (2, 20)]]
    assert out == "查無 最近 的重大訊息"


def test_market_mode_lookback_stops_at_first_day_with_rows(monkeypatch):
    mcp, _ = _register()
    market_calls = []
    rows = [_ann(date="115/03/01", time="10:00:00", link=_link("sii"))]
    _patch(monkeypatch, market_rows=lambda day: rows if day == "20260301" else [],
           market_calls=market_calls, today=datetime(2026, 3, 1))
    out = _fn(mcp, "get_company_major_news")()
    assert market_calls == ["20260301"]
    assert out.startswith("【查詢日 20260301 全市場重大訊息】（共 1 則；指定 code 可看各則全文）\n")
