# P2d port: verbatim from maverick-mcp/maverick/technical/tools.py (spec node bawan.technical.tool-surface; renamed to ta_tools per R2).
# Import adaptations per bawan/p2d-porting-contract.md §1; all other lines identical.
"""MCP tool registrations for technical. Top layer: imports service and below."""

from datetime import date, timedelta
from typing import TYPE_CHECKING, Any

from .patterns import detect as detect_patterns
from .service import TechnicalService

if TYPE_CHECKING:
    from ..platform.registry import ToolRegistrar

_READ_ONLY_ANNOTATIONS = {"read_only_hint": True}

_service: TechnicalService | None = None


def configure(service: TechnicalService) -> None:
    """Wire the module-level service instance every tool function calls through.

    The server assembly phase will replace this globals-based wiring with
    proper dependency injection; this module-level seam keeps the tool
    functions themselves free of any service-construction concerns.
    """
    global _service
    _service = service


def _require_service() -> TechnicalService:
    if _service is None:
        raise RuntimeError("technical.tools: configure(service) was not called")
    return _service


async def technical_get_rsi_analysis(
    ticker: str, period: int | None = None, days: int | None = None
) -> dict[str, Any]:
    """RSI reading and signal label for `ticker`.

    `period`/`days` left `None` fall back to `TechnicalSettings` defaults.
    """
    try:
        service = _require_service()
        result = await service.get_rsi(ticker, days=days, period=period)
        payload = result.model_dump()
        payload["ticker"] = ticker.upper()
        payload["status"] = "success"
        return payload
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


async def technical_get_macd_analysis(
    ticker: str,
    fast_period: int | None = None,
    slow_period: int | None = None,
    signal_period: int | None = None,
    days: int | None = None,
) -> dict[str, Any]:
    """MACD reading, signal label, and crossover state for `ticker`.

    Any period left `None` falls back to its `TechnicalSettings` default.
    """
    try:
        service = _require_service()
        result = await service.get_macd(
            ticker,
            days=days,
            fast_period=fast_period,
            slow_period=slow_period,
            signal_period=signal_period,
        )
        payload = result.model_dump()
        payload["ticker"] = ticker.upper()
        payload["status"] = "success"
        return payload
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


async def technical_get_support_resistance(
    ticker: str, days: int | None = None
) -> dict[str, Any]:
    """Observed low/high range for `ticker`, a support/resistance heuristic.

    `days` selects calendar history; `None` uses `sr_lookback` bars (default 30).
    Returns the method and number of bars used, without synthetic price levels.
    """
    try:
        service = _require_service()
        result = await service.get_support_resistance(ticker, days=days)
        payload = result.model_dump()
        payload["ticker"] = ticker.upper()
        payload["status"] = "success"
        return payload
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


async def technical_get_full_technical_analysis(
    ticker: str, days: int | None = None
) -> dict[str, Any]:
    """Full technical analysis for `ticker`: trend, outlook, and every indicator.

    Levels use the requested calendar `days`, or 30 trailing bars by default.
    Indicators fetch additional history for warm-up.
    """
    try:
        service = _require_service()
        result = await service.get_full_analysis(ticker, days=days)
        payload = result.model_dump()
        payload["status"] = "success"
        return payload
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


_PATTERN_WINDOW_DAYS = 90


async def technical_detect_patterns(
    ticker: str,
    start_date: str | None = None,
    end_date: str | None = None,
    patterns: list[str] | None = None,
) -> dict[str, Any]:
    """K 线型態侦测 for `ticker` over [start_date, end_date].

    Prices are TWSE/TPEx backward-adjusted（還原權息）bars via the technical
    PriceHistoryAdapter seam, so pattern geometry is computed on adjusted
    prices and ex-dividend gaps never create false signals.

    `start_date`/`end_date` are ISO dates; `end_date` defaults to today and
    `start_date` defaults to a 90-day window ending at `end_date`.
    `patterns` optionally restricts detection to a subset of the v1 set
    (doji, hammer, hanging_man, shooting_star, marubozu, bullish/bearish
    engulfing and harami, morning/evening star, three white soldiers/black
    crows, gap). Returns `{"status": "success", "ticker", "candles_scanned",
    "detections": [{"date", "pattern", "direction", "note"}, ...]}` sorted by
    date; errors come back as `{"status": "error", "error": ...}`.
    """
    try:
        service = _require_service()
        end = date.fromisoformat(end_date) if end_date else date.today()
        start = (
            date.fromisoformat(start_date)
            if start_date
            else end - timedelta(days=_PATTERN_WINDOW_DAYS)
        )
        if start > end:
            raise ValueError(f"start_date {start} must not be after end_date {end}")
        # 价格 seam（裁示 3）：TechnicalService 既有的 PriceHistoryAdapter；
        # 工具壳与 service 同 package，直接走 _market_data seam。
        market_data = getattr(service, "_market_data", None)
        if market_data is None:
            raise RuntimeError("technical service has no market_data price-history seam")
        raw = await market_data.get_price_history(ticker, start, end)
        if raw.empty:
            detections: list[dict] = []
        else:
            detections = detect_patterns(raw.rename(columns=str.lower), patterns)
        return {
            "status": "success",
            "ticker": ticker.upper(),
            "candles_scanned": int(len(raw)),
            "detections": detections,
        }
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


_TOOLS = (
    technical_get_rsi_analysis,
    technical_get_macd_analysis,
    technical_get_support_resistance,
    technical_get_full_technical_analysis,
    technical_detect_patterns,
)


def register(mcp: "ToolRegistrar") -> None:
    """Register all five technical tools on `mcp`, all honestly read-only."""
    for fn in _TOOLS:
        mcp.tool(name=fn.__name__, annotations=_READ_ONLY_ANNOTATIONS)(fn)
