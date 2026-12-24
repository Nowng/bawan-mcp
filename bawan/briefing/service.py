"""§3d post_market_briefing 盤後日報编排 service。

裁示實作紀要（docs/design/2026-12-24-p1-roadmap-design.md）：
- 裁示 2：编排層直接呼叫 bawan/sources/*（不包現有同步 text 工具），輕量彙總在本模块新寫。
- 裁示 5：每節独立抓取＋独立超時上限（``asyncio.to_thread``＋``asyncio.wait_for``）；
  同步 requests 无法被取消→超時即放弃等待（best-effort，线程跑完），单节 error/逾時
  不拖垮整体；顶层契约恒 ``{"status": "success", "date": ..., "sections": {...}}``。
- 裁示 7：未发布（source 回 None/空）→``note: "not_yet_published"`` 不算 error；
  默认日＝最近交易日、只查一次不回退；显式日期（可帶連字號）正規化為 YYYYMMDD 直接传給 sources。
- 前三強聚合（institutional top3）在 briefing 内新寫（純函式、可測）。
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import asdict
from datetime import timedelta
from typing import Any

from bawan.market_data.trading_calendar import TWSETradingCalendar, _trading_days
from bawan.platform.date_helper import taipei_today
from bawan.sources.mops.major_news import market_news
from bawan.sources.twse.bfiauu import block_trades
from bawan.sources.twse.mi_margn import margin_balances
from bawan.sources.twse.t86 import t86_flows
from bawan.sources.twse.twt93u import short_sale_lending_balances
from bawan.sources.twse.twtasu import short_lending_sales

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT = 20.0
"""每節抓取超時上限（秒）。超時放弃等待、該節記 error，其余節照常（裁示 5）。"""

_DATE_WINDOW_DAYS = 21
"""默认日解析回看窗口：最近交易日必然落在近三週內（含連假）。"""


# --- 聚合純函式（裁示 2：輕量彙總在 briefing 内新寫；無 I/O、可測） -------------


def summarize_institutional(day: Any) -> dict[str, Any]:
    """三大法人買賣超→全市場加總＋個股前三強（按 total_net 降冪）。

    day: ``sources.twse.t86.t86_flows`` 回的 ``FlowDay``。回傳
    ``{"totals": {foreign, trust, dealer, total}, "top3": [{code, name, total_net}...]}``；
    flows 空→totals 全 0、top3 空列表。
    """
    flows = list(day.flows or [])
    totals = {
        "foreign": sum(f.net("foreign") for f in flows),
        "trust": sum(f.net("trust") for f in flows),
        "dealer": sum(f.net("dealer") for f in flows),
        "total": sum(f.total_net for f in flows),
    }
    ranked = sorted(flows, key=lambda f: f.total_net, reverse=True)[:3]
    top3 = [{"code": f.code, "name": f.name, "total_net": f.total_net} for f in ranked]
    return {"totals": totals, "top3": top3}


def summarize_credit(
    margin: Any, short_sale_lending: Any, short_lending_sales_day: Any
) -> dict[str, Any] | None:
    """券資轉三源→輕量加總。三源全 None→None（呼叫端記 not_yet_published）。

    回傳 ``{"margin_totals": [CreditTotal asdict...], "short_sale_lending":
    {short_today, lending_today}, "short_lending_sales": {short_volume, short_value,
    lending_volume, lending_value}}``；个别源 None 時該鍵省略。
    """
    if margin is None and short_sale_lending is None and short_lending_sales_day is None:
        return None
    summary: dict[str, Any] = {}
    if margin is not None:
        summary["margin_totals"] = [asdict(t) for t in (margin.totals or [])]
    if short_sale_lending is not None:
        rows = list(short_sale_lending.rows or [])
        summary["short_sale_lending"] = {
            "short_today": sum(r.short.today or 0 for r in rows),
            "lending_today": sum(r.lending.today or 0 for r in rows),
        }
    if short_lending_sales_day is not None:
        sales = list(short_lending_sales_day.sales or [])
        summary["short_lending_sales"] = {
            "short_volume": sum(s.short_volume or 0 for s in sales),
            "short_value": sum(s.short_value or 0 for s in sales),
            "lending_volume": sum(s.lending_volume or 0 for s in sales),
            "lending_value": sum(s.lending_value or 0 for s in sales),
        }
    return summary


# --- 各節同步抓取函式（module-level 命名→测试可 monkeypatch；回 None＝未发布） ---


def _section_market_overview(client: Any, date: str) -> dict[str, Any] | None:
    """指數快照（FRMSA 最近一筆）；無資料→None。"""
    rows = client.fetch_latest_market_data("/indicesReport/FRMSA", count=2)
    if not rows:
        return None
    return {"indices": list(rows)}


def _section_institutional(client: Any, date: str) -> dict[str, Any] | None:
    """三大法人買賣超＋前三強；source 回 None（未发布/非交易日）→None。"""
    day = t86_flows(client, "ALLBUT0999", date)
    if day is None:
        return None
    return {"date": day.date, "title": day.title, **summarize_institutional(day)}


def _section_credit(client: Any, date: str) -> dict[str, Any] | None:
    """券資轉（資貸＋券资轉＋借券賣出）；三源全無→None。"""
    margin = margin_balances(client, date=date)
    ssl = short_sale_lending_balances(client, date)
    sls = short_lending_sales(client, date)
    summary = summarize_credit(margin, ssl, sls)
    if summary is None:
        return None
    return {"date": date, **summary}


def _section_block_trades(client: Any, date: str) -> dict[str, Any] | None:
    """大宗交易；無資料→None。"""
    day = block_trades(client, date)
    if day is None or not day.trades:
        return None
    return {
        "date": day.date,
        "title": day.title,
        "count": len(day.trades),
        "trades": [asdict(t) for t in day.trades],
    }


def _section_news(client: Any, date: str) -> dict[str, Any] | None:
    """MOPS 重大讯息头条；無公告→None。"""
    announcements = market_news(client, date)
    if not announcements:
        return None
    return {
        "count": len(announcements),
        "items": [
            {
                "code": a.code,
                "name": a.name,
                "date": a.date,
                "time": a.time,
                "subject": a.subject,
            }
            for a in announcements
        ],
    }


def _section_movers(client: Any, date: str) -> dict[str, Any] | None:
    """注意股／处置股要点（raw fetch，滤空 Code 列）；兩邊皆空→None。"""
    attention = [
        r for r in (client.fetch_data("/announcement/notetrans") or [])
        if r.get("Code", "") != ""
    ]
    notice = [
        r for r in (client.fetch_data("/announcement/notice") or [])
        if r.get("Code", "") != ""
    ]
    if not attention and not notice:
        return None
    return {"attention": attention, "notice": notice}


SECTIONS: dict[str, Any] = {
    "market_overview": _section_market_overview,
    "institutional": _section_institutional,
    "credit": _section_credit,
    "block_trades": _section_block_trades,
    "news": _section_news,
    "movers": _section_movers,
}


class BriefingService:
    """盤後日報编排：六節平行抓取、单節失败／逾時隔離、未发布不算 error。

    client: ``TWSEAPIClient``（经构造函数注入，不取 module-level singleton）。
    calendar: 交易日 seam——物件有 ``schedule(start_date, end_date)`` 或 plain
    callable ``(start, end) -> iterable[date]``（対齊 trading_calendar._trading_days
    慣例）；省略時用 ``TWSETradingCalendar(client)``。
    timeout: 每節抓取超時上限（秒，預設 20）。
    """

    def __init__(
        self,
        client: Any,
        calendar: Any = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self._client = client
        self._calendar = calendar
        self._timeout = timeout

    # -- date resolution -----------------------------------------------------

    def _resolve_date(self, date: str | None) -> str:
        """显式日期→正規化 YYYYMMDD；省略→最近交易日（只查一次、不回退，裁示 7）。"""
        if date:
            digits = "".join(ch for ch in str(date) if ch.isdigit())
            if len(digits) != 8:
                raise ValueError(f"invalid date: {date!r}（期望 YYYYMMDD 或 YYYY-MM-DD）")
            return digits
        today = taipei_today().date()
        start = today - timedelta(days=_DATE_WINDOW_DAYS)
        calendar = self._calendar if self._calendar is not None else TWSETradingCalendar(self._client)
        days = _trading_days(start, today, calendar)
        if not days:
            raise ValueError(f"无法解析最近交易日（{start}～{today} 窗口内无交易日）")
        return max(days).strftime("%Y%m%d")

    def _resolve_focus(self, focus: list[str] | None) -> list[str]:
        if focus is None:
            return list(SECTIONS)
        unknown = [name for name in focus if name not in SECTIONS]
        if unknown:
            raise ValueError(f"unknown section(s): {unknown}（可选：{list(SECTIONS)}）")
        return list(focus)

    # -- section execution ----------------------------------------------------

    async def _run_section(self, name: str, date: str) -> dict[str, Any]:
        """单節执行：to_thread＋wait_for；error/逾時/未发布各自隔離（裁示 5/7）。"""
        fn = SECTIONS[name]
        try:
            data = await asyncio.wait_for(
                asyncio.to_thread(fn, self._client, date), self._timeout
            )
        except TimeoutError:
            return {
                "status": "error",
                "error": f"section {name!r} 逾時（{self._timeout}s，已放弃等待）",
            }
        except Exception as exc:  # noqa: BLE001 — 单節失败隔離：任何例外不拖垮整体
            logger.warning("briefing section %s failed: %s", name, exc)
            return {"status": "error", "error": str(exc)}
        if data is None:
            return {"status": "success", "data": None, "note": "not_yet_published"}
        return {"status": "success", "data": data, "note": None}

    # -- public API ------------------------------------------------------------

    async def build_briefing(
        self, date: str | None = None, focus: list[str] | None = None
    ) -> dict[str, Any]:
        """組裝盤後日報。顶层恒 ``{"status": "success", "date": YYYYMMDD, "sections": {...}}``。

        date: YYYYMMDD 或 YYYY-MM-DD；省略→最近交易日（不回退）。focus: 只跑选中節；
        未知節名→ValueError。每節結果：success（data＋note）／error（单節失敗或逾時）；
        未发布→``{"status": "success", "data": None, "note": "not_yet_published"}``。
        """
        resolved = self._resolve_date(date)
        names = self._resolve_focus(focus)
        results = await asyncio.gather(*(self._run_section(name, resolved) for name in names))
        return {"status": "success", "date": resolved, "sections": dict(zip(names, results, strict=True))}
