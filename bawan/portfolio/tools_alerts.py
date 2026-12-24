"""Price-alert rule management MCP tools (P2 roadmap Task 3).

Own `_engine` seam with `configure`/`reset` so the three rule-management
tools register without touching `tools.py`'s wiring, mirroring the
`tools_risk.py` pattern. Honesty boundary: these rules are pull-based —
there is no proactive push; evaluating them requires `price_alert_check`
(one-shot) or a scheduled scan job (Task 4: `alerts.price_alert_scan_sync`).
"""

from collections.abc import Awaitable, Callable
from typing import TYPE_CHECKING, Any

from sqlalchemy import Engine
from sqlalchemy.orm import sessionmaker

from bawan.platform.db import ensure_schema, session_scope
from bawan.portfolio import alerts
from bawan.portfolio.data import (
    METADATA,
    add_price_alert_rule,
    list_price_alert_rules,
    remove_price_alert_rule,
)

if TYPE_CHECKING:
    from bawan.platform.registry import ToolRegistrar

_engine: Engine | None = None
_session_factory: Any = None
_schema_ready = False

_READ_ANNOTATIONS = {"read_only_hint": True}
_WRITE_ANNOTATIONS = {
    "read_only_hint": False,
    "destructive_hint": False,
    "idempotent_hint": False,
}


def configure(
    engine: Engine,
    *,
    quote_fetcher: Callable[[str], Awaitable[dict | None]] | None = None,
    price_adapter: Any = None,
) -> None:
    """Configure the rule-tool seam and forward the scan seams to `alerts`."""
    global _engine, _session_factory
    _engine = engine
    _session_factory = sessionmaker(bind=engine)
    alerts.configure(engine, quote_fetcher=quote_fetcher, price_adapter=price_adapter)


def reset() -> None:
    """Drop the configured seam (test support)."""
    global _engine, _session_factory, _schema_ready
    _engine = None
    _session_factory = None
    _schema_ready = False
    alerts.reset()


def _require_session_factory():
    if _session_factory is None:
        raise RuntimeError("portfolio.tools_alerts: configure(engine) was not called")
    return _session_factory


def _ensure_schema_once() -> None:
    global _schema_ready
    if not _schema_ready:
        ensure_schema(_require_engine(), METADATA)
        _schema_ready = True


def _require_engine() -> Engine:
    if _engine is None:
        raise RuntimeError("portfolio.tools_alerts: configure(engine) was not called")
    return _engine


def portfolio_price_alert_add(
    symbol: str,
    condition_type: str,
    threshold: float,
    note: str | None = None,
) -> dict[str, Any]:
    """新增價格警示規則（被動規則，無主動推播——需搭配 price_alert_check 或排程掃描）。

    Args:
        symbol: 4 位數字股票代號，例如 "2330"。
        condition_type: 封閉列舉之一：price_above、price_below、
            change_pct_above、change_pct_below、volume_spike。
        threshold: 門檻值。price_above/price_below 需正數；
            change_pct_* 允許負數（百分比）；volume_spike 需 >= 1（倍數）。
        note: 備註（可選，最长 200 字）。

    Returns:
        成功：{"status": "success", "rule": {...}}；失敗：{"status": "error", "error": "..."}。

    Example:
        portfolio_price_alert_add("2330", "price_above", 900.5, note="突破前高")
    """
    _ensure_schema_once()  # seam check raises before the error-dict wrapper
    try:
        with session_scope(_require_session_factory(), sqlite_immediate=True) as session:
            rule = add_price_alert_rule(session, symbol, condition_type, threshold, note=note)
        return {"status": "success", "rule": rule}
    except Exception as exc:  # noqa: BLE001 — any failure becomes {"status":"error"}
        return {"status": "error", "error": str(exc)}


def portfolio_price_alert_remove(rule_id: str) -> dict[str, Any]:
    """删除一條價格警示規則。

    Args:
        rule_id: 規則 id（portfolio_price_alert_add 回傳的 rule.id）。

    Returns:
        成功：{"status": "success", "removed": true}；找不到或失败：
        {"status": "error", "error": "..."}。
    """
    _ensure_schema_once()  # seam check raises before the error-dict wrapper
    try:
        with session_scope(_require_session_factory(), sqlite_immediate=True) as session:
            removed = remove_price_alert_rule(session, rule_id)
        if not removed:
            return {"status": "error", "error": f"rule not found: {rule_id}"}
        return {"status": "success", "removed": True}
    except Exception as exc:  # noqa: BLE001 — any failure becomes {"status":"error"}
        return {"status": "error", "error": str(exc)}


def portfolio_price_alert_list(enabled_only: bool = False) -> dict[str, Any]:
    """列出价格警示規則。

    Args:
        enabled_only: true 只列 enabled 的規則；false（默认）列全部。

    Returns:
        {"status": "success", "rules": [{"id", "symbol", "condition_type",
        "threshold", "enabled", "note", "created_at", "updated_at"}, ...]}；
        失败：{"status": "error", "error": "..."}。
    """
    _ensure_schema_once()  # seam check raises before the error-dict wrapper
    try:
        with session_scope(_require_session_factory()) as session:
            rules = list_price_alert_rules(session, enabled_only=enabled_only)
        return {"status": "success", "rules": rules}
    except Exception as exc:  # noqa: BLE001 — any failure becomes {"status":"error"}
        return {"status": "error", "error": str(exc)}


async def price_alert_check() -> dict[str, Any]:
    """價格警示 one-shot 掃描（pull-based：呼叫時才評估，無主動推播）。

    評估所有 enabled 規則（五類 condition_type），命中寫入 pf_risk_alerts
    （alert_type="price_alert"，同日重掃 dedup）。停牌／無報價的規則記進
    skipped 不計為命中。

    Returns:
        {"status": "success", "rules_checked": int, "triggers": [...],
        "skipped": [...], "evaluated_at": ISO, "notes": [...]};
        失败：{"status": "error", "error": "..."}。

    Example:
        price_alert_check()  # 回傳本次掃描摘要與命中清單
    """
    _ensure_schema_once()  # seam check raises before the error-dict wrapper
    try:
        result = await alerts.scan_all()
        return {
            "status": "success",
            "rules_checked": result["rules_checked"],
            "triggers": result["triggers"],
            "skipped": result["skipped"],
            "evaluated_at": result["evaluated_at"],
            "notes": ["pull-based：僅在呼叫時評估，無主動推播"],
        }
    except Exception as exc:  # noqa: BLE001 — any failure becomes {"status":"error"}
        return {"status": "error", "error": str(exc)}


def register(registrar: "ToolRegistrar") -> None:
    """Register the price-alert rule tools + one-shot check on `registrar`."""
    registrar.tool(name=portfolio_price_alert_add.__name__, annotations=_WRITE_ANNOTATIONS)(
        portfolio_price_alert_add
    )
    registrar.tool(name=portfolio_price_alert_remove.__name__, annotations=_WRITE_ANNOTATIONS)(
        portfolio_price_alert_remove
    )
    registrar.tool(name=portfolio_price_alert_list.__name__, annotations=_READ_ANNOTATIONS)(
        portfolio_price_alert_list
    )
    registrar.tool(name=price_alert_check.__name__, annotations=_READ_ANNOTATIONS)(
        price_alert_check
    )
