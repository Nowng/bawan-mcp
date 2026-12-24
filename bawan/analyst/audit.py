"""bawan.analyst.audit — watchlist 法人預估共識覆蓋盤點腳本。

用法：
    python -m bawan.analyst.audit 2330 3529 00713B        # 直接盤點指定代號
    python -m bawan.analyst.audit --watchlist 核心持股     # 讀本地 watchlist 表的代號

資料來源：Yahoo Finance quoteSummary（第三方彙總，非官方交換資料）。
hit＝覆蓋達標（預設 ≥3 位分析師）；thin＝有資料但覆蓋過少；miss＝查無或查詢失敗。
"""

from __future__ import annotations

import argparse
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy import Engine, select
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker

# 僅讀表定義（WATCHLISTS/WATCHLIST_ITEMS schema）；import-linter 無契約禁止
# analyst→portfolio 資料層；先例 P3c R6。
from bawan.platform.db import read_only_session_scope
from bawan.portfolio.watchlist import WATCHLIST_ITEMS, WATCHLISTS
from bawan.sources.yahoo_analyst import AnalystConsensus

__all__ = ["AuditRow", "audit_symbols", "collect_watchlist_symbols", "format_audit_report", "main"]


@dataclass(frozen=True)
class AuditRow:
    """一檔代號的盤點結果。"""

    symbol: str  # 輸入代號
    resolved: str | None  # 解析後符號（miss 時 None）
    status: str  # "hit" | "thin" | "miss"
    analyst_count: int | None
    eps_0y: Decimal | None
    eps_plus_1y: Decimal | None
    target_mean: Decimal | None
    recommendation_key: str | None
    note: str  # miss/thin 原因說明


def _eps_for(consensus: AnalystConsensus, period: str) -> Decimal | None:
    for e in consensus.eps_estimates:
        if e.period == period:
            return e.avg
    return None


def audit_symbols(
    symbols: Sequence[str],
    fetcher: Callable[[str], AnalystConsensus | None],
    *,
    thin_threshold: int = 3,
) -> list[AuditRow]:
    """逐代號盤點：fetcher 回 None→miss、抛例外→miss（note 含「查詢失敗」）；
    覆蓋 < thin_threshold→thin；否則 hit。"""
    rows: list[AuditRow] = []
    for symbol in symbols:
        try:
            consensus = fetcher(symbol)
        except Exception as e:
            rows.append(
                AuditRow(
                    symbol=symbol,
                    resolved=None,
                    status="miss",
                    analyst_count=None,
                    eps_0y=None,
                    eps_plus_1y=None,
                    target_mean=None,
                    recommendation_key=None,
                    note=f"查詢失敗：{e}",
                )
            )
            continue
        if consensus is None:
            rows.append(
                AuditRow(
                    symbol=symbol,
                    resolved=None,
                    status="miss",
                    analyst_count=None,
                    eps_0y=None,
                    eps_plus_1y=None,
                    target_mean=None,
                    recommendation_key=None,
                    note="查無此代號的法人預估資料",
                )
            )
            continue
        count = consensus.analyst_count
        if count is None:
            status, note = "thin", "覆蓋人數欄位缺漏，參考價值有限"
        elif count < thin_threshold:
            status, note = "thin", f"覆蓋僅 {count} 位分析師（<{thin_threshold}），參考價值有限"
        else:
            status, note = "hit", ""
        rows.append(
            AuditRow(
                symbol=symbol,
                resolved=consensus.symbol,
                status=status,
                analyst_count=count,
                eps_0y=_eps_for(consensus, "0y"),
                eps_plus_1y=_eps_for(consensus, "+1y"),
                target_mean=consensus.target_mean,
                recommendation_key=consensus.recommendation_key,
                note=note,
            )
        )
    return rows


def collect_watchlist_symbols(engine: Engine, watchlist_name: str) -> list[str]:
    """讀本地 watchlist 的代號（字母序去重）；watchlist 或表不存在→ ValueError（中文）。"""
    factory = sessionmaker(bind=engine)
    try:
        with read_only_session_scope(factory) as session:
            row = session.execute(
                select(WATCHLISTS.c.id).where(WATCHLISTS.c.name == watchlist_name)
            ).first()
            if row is None:
                raise ValueError(f"watchlist「{watchlist_name}」尚未建立")
            rows = session.execute(
                select(WATCHLIST_ITEMS.c.symbol)
                .where(WATCHLIST_ITEMS.c.watchlist_id == row[0])
                .order_by(WATCHLIST_ITEMS.c.id)
            ).all()
    except OperationalError as e:
        raise ValueError(
            f"watchlist「{watchlist_name}」尚未建立（找不到 watchlists 表：{e}）"
        ) from e
    return sorted({r[0] for r in rows})


def _fmt(value: Decimal | int | None) -> str:
    if value is None:
        return "—"
    if isinstance(value, Decimal):
        return f"{value:.2f}"
    return str(value)


def format_audit_report(rows: Sequence[AuditRow]) -> str:
    """表格＋末尾 hit/thin/miss 統計與覆蓋率（有資料家數／總家數）。"""
    lines = [
        "法人預估共識覆蓋盤點（來源：Yahoo Finance 第三方彙總，非官方資料，僅供參考）",
        "=" * 72,
        f"{'代號':<10}{'解析':<12}{'狀態':<6}{'分析師':<8}{'EPS本年':<10}{'EPS下一年':<11}{'目標價均值':<12}{'評等':<12}備註",
        "-" * 72,
    ]
    for r in rows:
        lines.append(
            f"{r.symbol:<10}{(r.resolved or '—'):<12}{r.status:<6}{_fmt(r.analyst_count):<8}"
            f"{_fmt(r.eps_0y):<10}{_fmt(r.eps_plus_1y):<11}{_fmt(r.target_mean):<12}"
            f"{(r.recommendation_key or '—'):<12}{r.note}"
        )
    lines.append("-" * 72)
    total = len(rows)
    hit = sum(1 for r in rows if r.status == "hit")
    thin = sum(1 for r in rows if r.status == "thin")
    miss = sum(1 for r in rows if r.status == "miss")
    coverage = "—" if total == 0 else f"{(hit + thin) / total * 100:.1f}%"
    lines.append(
        f"統計：hit {hit} 家｜thin {thin} 家｜miss {miss} 家｜總計 {total} 家｜覆蓋率 {coverage}"
    )
    lines.append("hint：thin＝有資料但覆蓋分析師過少；miss＝查無或查詢失敗（可重試）")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m bawan.analyst.audit",
        description="watchlist 法人預估共識覆蓋盤點（Yahoo Finance 第三方彙總）",
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("symbols", nargs="*", help="直接盤點的代號（例：2330 3529 00713B）")
    group.add_argument("--watchlist", help="watchlist 名稱（讀本地 bawan.db 的代號）")
    args = parser.parse_args(argv)

    if args.watchlist:
        from bawan.platform.config import get_platform_settings
        from bawan.platform.db import create_engine_from_settings

        settings = get_platform_settings()
        engine = create_engine_from_settings(settings.database)
        symbols = collect_watchlist_symbols(engine, args.watchlist)
        if not symbols:
            print(f"watchlist「{args.watchlist}」目前沒有代號，無可盤點")
            return 0
    else:
        symbols = args.symbols

    from bawan.sources.yahoo_analyst import YahooAnalystClient

    client = YahooAnalystClient()
    rows = audit_symbols(symbols, client.get_consensus)
    print(format_audit_report(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
