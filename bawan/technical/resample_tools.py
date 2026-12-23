"""MCP tool for §2C OHLCV resampling. Top layer: imports service and below.

Same wiring pattern as ``ta_tools``: a module-level service seam configured
by the server assembly phase, tool functions free of service-construction
concerns, honest read-only annotations.
"""

from datetime import date
from typing import TYPE_CHECKING, Any

from .service import TechnicalService

if TYPE_CHECKING:
    from ..platform.registry import ToolRegistrar

_READ_ONLY_ANNOTATIONS = {"read_only_hint": True}

_service: TechnicalService | None = None


def configure(service: TechnicalService) -> None:
    """Wire the module-level service instance every tool function calls through."""
    global _service
    _service = service


def _require_service() -> TechnicalService:
    if _service is None:
        raise RuntimeError("technical.resample_tools: configure(service) was not called")
    return _service


async def technical_resample(
    symbol: str,
    freq: str = "W",
    start_date: str | None = None,
    end_date: str | None = None,
) -> dict[str, Any]:
    """Resample daily OHLCV price history to weekly or month-end bars.

    Aggregation per bar: Open=first, High=max, Low=min, Close=last,
    Volume=sum; periods with no trading days are dropped.

    Args:
        symbol: Ticker symbol (e.g. "2330", "AAPL").
        freq: Calendar frequency — "W" (weekly) or "ME" (month-end).
        start_date: Inclusive start date as "YYYY-MM-DD". Defaults to
            ``settings.default_days`` calendar days before ``end_date``.
        end_date: Inclusive end date as "YYYY-MM-DD". Defaults to today.

    Returns:
        On success: ``status``, ``symbol`` (upper-cased), ``freq``,
        ``count``, and a ``bars`` list of
        ``{date, open, high, low, close, volume}`` records.
        On failure: ``{"status": "error", "error": "..."}``.
    """
    try:
        service = _require_service()
        df = await service.get_resample(
            symbol,
            freq,
            start_date=date.fromisoformat(start_date) if start_date else None,
            end_date=date.fromisoformat(end_date) if end_date else None,
        )
        bars = [
            {
                "date": ts.strftime("%Y-%m-%d"),
                "open": float(o),
                "high": float(h),
                "low": float(lo),
                "close": float(c),
                "volume": int(v),
            }
            for ts, o, h, lo, c, v in zip(
                df.index, df["Open"], df["High"], df["Low"], df["Close"], df["Volume"],
                strict=True,
            )
        ]
        return {
            "status": "success",
            "symbol": symbol.upper(),
            "freq": freq,
            "count": len(bars),
            "bars": bars,
        }
    except Exception as exc:  # noqa: BLE001 - tool boundary: errors become payloads
        return {"status": "error", "error": str(exc)}


def register(mcp: "ToolRegistrar") -> None:
    """Register the resample tool on `mcp`, honestly read-only."""
    mcp.tool(name=technical_resample.__name__, annotations=_READ_ONLY_ANNOTATIONS)(
        technical_resample
    )
