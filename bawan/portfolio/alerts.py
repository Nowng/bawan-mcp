"""價格警示掃描引擎（P2 roadmap Task 4）。

Pull-based 評估 ``pf_price_alert_rules`` 中 enabled 的規則：五類封閉
condition_type（price_above／price_below／change_pct_above／
change_pct_below／volume_spike）。命中寫入 ``pf_risk_alerts``
（alert_type="price_alert"），靠 unique (portfolio_id, alert_type,
target_key, alert_date) 約束做同日 dedup。

 honesty 边界：這些規则是 pull-based——沒有主動推播；評估需要
 ``price_alert_check``（one-shot 工具）或排程_scan job
 （``price_alert_scan_sync`` 供 BackgroundScheduler 呼叫）。

網域純度：本模組只依賴 platform.db 與 portfolio.data／types，不 import
其他網域（PriceHistoryAdapter 由 __init__.py wiring 注入，duck-typed）。
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Callable, Sequence
from datetime import UTC, date, datetime, timedelta
from typing import TYPE_CHECKING, Any

from sqlalchemy import Engine, select
from sqlalchemy.orm import sessionmaker

from bawan.platform.db import session_scope
from bawan.portfolio.data import (
    PF_RISK_ALERTS,
    get_or_create_portfolio,
    list_price_alert_rules,
    upsert_risk_alerts,
)
from bawan.portfolio.types import RiskAlert

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

# 警示寫入專用的內部組合（user_id, name）；與使用者自建組合分離。
_ALERT_PORTFOLIO_USER = "default"
_ALERT_PORTFOLIO_NAME = "_price_alerts"

# quote fetch 的平行上限（同一掃描內多規則共用）。
_QUOTE_CONCURRENCY = 4

_engine: Engine | None = None
_session_factory: Any = None
_quote_fetcher: Callable[[str], Awaitable[dict | None]] | None = None
_price_adapter: Any = None


def configure(
    engine: Engine,
    *,
    quote_fetcher: Callable[[str], Awaitable[dict | None]] | None = None,
    price_adapter: Any = None,
) -> None:
    """設定掃描引擎 seam（engine 必填；兩個 fetcher seam 供掃描使用）。"""
    global _engine, _session_factory, _quote_fetcher, _price_adapter
    _engine = engine
    _session_factory = sessionmaker(bind=engine)
    _quote_fetcher = quote_fetcher
    _price_adapter = price_adapter


def reset() -> None:
    """Drop the configured seam (test support)."""
    global _engine, _session_factory, _quote_fetcher, _price_adapter
    _engine = None
    _session_factory = None
    _quote_fetcher = None
    _price_adapter = None


def _get_session_factory() -> Callable[[], Session]:
    """回傳 session factory；未 configure 時 raise（測試可只 monkeypatch _engine）。"""
    global _session_factory
    if _session_factory is None:
        if _engine is None:
            raise RuntimeError("portfolio.alerts: configure(engine, ...) was not called")
        _session_factory = sessionmaker(bind=_engine)
    return _session_factory


def _average_volume(price_adapter: Any, symbol: str) -> Awaitable[float | None]:
    """近 5 根 K 棒 Volume 均量（get_price_history 失敗或無資料→None）。"""

    async def _fetch() -> float | None:
        if price_adapter is None:
            return None
        try:
            end = date.today()
            start = end - timedelta(days=14)
            df = await price_adapter.get_price_history(symbol, start, end)
        except Exception:  # noqa: BLE001 — 量不到均量視為不可得，跳過該規則
            logger.warning("price alert: volume history unavailable for %s", symbol)
            return None
        if df is None or len(df) == 0 or "Volume" not in df:
            return None
        return float(df["Volume"].tail(5).mean())

    return _fetch()


async def scan_price_alerts(
    rules: Sequence[dict],
    quote_fetcher: Callable[[str], Awaitable[dict | None]],
    price_adapter: Any,
    *,
    session_factory: Callable[[], Session] | None = None,
) -> dict[str, Any]:
    """評估一組規則並回傳掃描結果。

    Args:
        rules: ``list_price_alert_rules`` 形态的 dict 列表（id／symbol／
            condition_type／threshold）。
        quote_fetcher: ``async (symbol) -> {"price", "change_percent",
            "volume"} | None``；None（停牌／無報價）→該規則 skip。
        price_adapter: duck-typed ``get_price_history(symbol, start, end)``
            （只有 volume_spike 用到）。
        session_factory: 給定時命中會 upsert 進 pf_risk_alerts 並回傳列 id。

    Returns:
        {"triggers": [...], "rules_checked": int, "skipped": [...],
        "evaluated_at": ISO timestamp}。
    """
    triggers: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []
    today = date.today()
    sem = asyncio.Semaphore(_QUOTE_CONCURRENCY)

    async def _fetch(symbol: str) -> dict | None:
        async with sem:
            try:
                return await quote_fetcher(symbol)
            except Exception:  # noqa: BLE001 — 取價失敗等同停牌，skip 該規則
                logger.warning("price alert: quote fetch failed for %s", symbol)
                return None

    quotes = await asyncio.gather(*(_fetch(rule["symbol"]) for rule in rules)) if rules else []

    for rule, quote in zip(rules, quotes, strict=True):
        rule_id = str(rule["id"])
        symbol = str(rule["symbol"])
        condition_type = str(rule["condition_type"])
        threshold = float(rule["threshold"])

        if quote is None or quote.get("price") is None:
            skipped.append(
                {"rule_id": rule_id, "symbol": symbol, "note": f"{symbol} 停牌或無報價，跳過"}
            )
            continue

        observed: float
        if condition_type in ("price_above", "price_below"):
            observed = float(quote["price"])
            hit = observed > threshold if condition_type == "price_above" else observed < threshold
        elif condition_type in ("change_pct_above", "change_pct_below"):
            change_percent = quote.get("change_percent")
            if change_percent is None:
                skipped.append(
                    {
                        "rule_id": rule_id,
                        "symbol": symbol,
                        "note": f"{symbol} 無前收盤價（change_percent 缺失），跳過",
                    }
                )
                continue
            observed = float(change_percent)
            hit = (
                observed > threshold
                if condition_type == "change_pct_above"
                else observed < threshold
            )
        elif condition_type == "volume_spike":
            avg_volume = await _average_volume(price_adapter, symbol)
            if avg_volume is None or avg_volume <= 0:
                skipped.append(
                    {
                        "rule_id": rule_id,
                        "symbol": symbol,
                        "note": f"{symbol} 近 5 日均量不可得，跳過 volume_spike",
                    }
                )
                continue
            observed = float(quote.get("volume") or 0) / avg_volume
            hit = observed >= threshold
        else:
            skipped.append(
                {"rule_id": rule_id, "symbol": symbol, "note": f"未知 condition_type：{condition_type}"}
            )
            continue

        if not hit:
            continue

        alert = RiskAlert(
            alert_type="price_alert",
            severity="info",
            message=f"{symbol} {condition_type} 觸發：門檻 {threshold:g}，觀測 {observed:.4g}",
            details={
                "ticker": symbol,
                "rule_id": rule_id,
                "condition_type": condition_type,
                "threshold": threshold,
                "observed": observed,
            },
        )
        alert_row_id: str | None = None
        if session_factory is not None:
            alert_row_id = _persist_alert(session_factory, alert, today)
        triggers.append(
            {
                "rule_id": rule_id,
                "symbol": symbol,
                "condition_type": condition_type,
                "threshold": threshold,
                "observed": observed,
                "alert_row_id": alert_row_id,
            }
        )

    return {
        "triggers": triggers,
        "rules_checked": len(rules),
        "skipped": skipped,
        "evaluated_at": datetime.now(UTC).isoformat(),
    }


def _persist_alert(
    session_factory: Callable[[], Session],
    alert: RiskAlert,
    alert_date: date,
) -> str | None:
    """Upsert 命中警示並回傳 pf_risk_alerts 列 id（同日重掃靠 unique 約束 dedup）。"""
    with session_scope(session_factory, sqlite_immediate=True) as session:
        portfolio_id = get_or_create_portfolio(
            session, _ALERT_PORTFOLIO_USER, _ALERT_PORTFOLIO_NAME
        )
        upsert_risk_alerts(session, portfolio_id, [alert], alert_date)
        row_id = session.execute(
            select(PF_RISK_ALERTS.c.id).where(
                PF_RISK_ALERTS.c.portfolio_id == portfolio_id,
                PF_RISK_ALERTS.c.alert_type == alert.alert_type,
                PF_RISK_ALERTS.c.target_key == str(alert.details.get("ticker", "portfolio")),
                PF_RISK_ALERTS.c.alert_date == alert_date,
            )
        ).scalar_one_or_none()
    return str(row_id) if row_id is not None else None


async def scan_all() -> dict[str, Any]:
    """讀取所有 enabled 規則並評估（使用 configure 注入的 seam）。"""
    factory = _get_session_factory()
    with session_scope(factory) as session:
        rules = list_price_alert_rules(session, enabled_only=True)
    if not rules:
        return {
            "triggers": [],
            "rules_checked": 0,
            "skipped": [],
            "evaluated_at": datetime.now(UTC).isoformat(),
        }
    if _quote_fetcher is None:
        raise RuntimeError("portfolio.alerts: configure(...) requires a quote_fetcher")
    return await scan_price_alerts(rules, _quote_fetcher, _price_adapter, session_factory=factory)


def price_alert_scan_sync() -> str:
    """BackgroundScheduler 用的同步 wrapper（排程器只收同步 callable）。"""
    result = asyncio.run(scan_all())
    triggers = result["triggers"]
    return f"price_alert_scan：評估 {result['rules_checked']} 條規則，命中 {len(triggers)} 筆"
