"""MIS ETF daily-NAV / units-outstanding source client (bawan/sources/mis/etf_nav.py).

Faithful port of the ``parse_all_etf`` layer of ``TWSEMCPServer/tools/etf/daily_nav.py``.
Ranking, sorting, and formatting belong to the tool layer.

Spec: bawan.marketdata.etf-daily-nav.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from ...platform.parse import float_or_none

MIS_ALL_ETF_URL = "https://mis.twse.com.tw/stock/data/all_etf.txt"
# Issuers refresh the estimated NAV every ~15 s during trading hours.
CACHE_TTL = 30
SOURCE = "MIS ETF 淨值揭露"


@dataclass(frozen=True)
class EtfNav:
    """One ETF's daily units/NAV row, parsed from the ``all_etf.txt`` a1 feed.

    ``nav`` used for ``scale`` is ``prior_nav`` when published, else ``est_nav``
    (prior_nav is ``"未結出"`` before the exchange strikes it).
    """

    code: str
    name: str
    units: Optional[float]  # c 已發行受益權單位數
    change: Optional[float]  # d 與前日單位數差異
    price: Optional[float]  # e 成交價
    est_nav: Optional[float]  # f 預估淨值
    premium: Optional[float]  # g 預估折溢價(%)
    prior_nav: Optional[float]  # h 前一營業日淨值 (None when 未結出)
    prior_nav_text: str  # h raw (e.g. 未結出)
    date: str  # i 資料日期
    time: str  # j 資料時間
    scale: Optional[float]  # units * nav


def parse_all_etf(payload: Dict[str, Any]) -> List[EtfNav]:
    """Flatten the per-issuer ``a1`` groups into one row per ETF (faithful port).

    Items with an empty ``a`` (code) — MIS placeholder objects — are skipped.
    """
    rows: List[EtfNav] = []
    for group in payload.get("a1") or []:
        for item in group.get("msgArray") or []:
            code = str(item.get("a", "")).strip()
            if not code:
                continue
            units = float_or_none(item.get("c"))
            prior_nav = float_or_none(item.get("h"))
            est_nav = float_or_none(item.get("f"))
            nav = prior_nav if prior_nav is not None else est_nav
            rows.append(
                EtfNav(
                    code=code,
                    name=str(item.get("b", "")).strip(),
                    units=units,
                    change=float_or_none(item.get("d")),
                    price=float_or_none(item.get("e")),
                    est_nav=est_nav,
                    premium=float_or_none(item.get("g")),
                    prior_nav=prior_nav,
                    prior_nav_text=str(item.get("h", "")).strip(),
                    date=str(item.get("i", "")).strip(),
                    time=str(item.get("j", "")).strip(),
                    scale=units * nav if units is not None and nav is not None else None,
                )
            )
    return rows


def fetch_etf_nav(client: Any) -> List[EtfNav]:
    """Fetch and parse the all-ETF NAV feed (30 s cache, matching the reference)."""
    return parse_all_etf(client.fetch_json(MIS_ALL_ETF_URL, cache_ttl=CACHE_TTL))