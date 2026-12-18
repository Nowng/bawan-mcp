"""Price-history MCP tools (Phase 1b) — cached, trading-day-aware OHLCV.

Ports the price-history half of `maverick-mcp/maverick/market_data/tools.py`
(`configure` / `_require_service` / `_parse_date` / `_price_history_payload` /
`get_price_history` / `get_price_history_batch` / registration semantics),
adapted to bawan conventions:

* Tools register through the domain `ToolRegistrar` with explicit names
  (``market_data_get_price_history`` / ``market_data_get_price_history_batch``)
  and the server-wide ``READ_ONLY`` annotation default, matching the
  screening/portfolio registrar pattern instead of maverick's direct
  ``FastMCP.tool`` registration.
* Errors come back as ``{"status": "error", "error": ...}`` dicts (the
  maverick tool contract), not raised.
* The batch limit is the module constant ``_HISTORY_BATCH_MAX`` (maverick reads
  ``settings.history_batch_max``; bawan's platform settings have no market-data
  history section — deviation recorded in the Phase 1b report).
"""

import json
from datetime import date
from typing import Any

import pandas as pd

from bawan.market_data.services.price_history import PriceHistoryService
from bawan.platform.registry import ToolRegistrar

_READ_ONLY_ANNOTATIONS = {"read_only_hint": True}
_HISTORY_BATCH_MAX = 50

_service: PriceHistoryService | None = None


def configure(service: PriceHistoryService) -> None:
    """Wire the module-level service instance every tool function calls through.

    Same globals-based seam maverick uses: the server assembly (or tests)
    constructs the service and injects it here; the tool functions themselves
    stay free of any service-construction concerns.
    """
    global _service
    _service = service


def _require_service() -> PriceHistoryService:
    if _service is None:
        raise RuntimeError(
            "bawan.market_data.history.price_history: configure(service) was not called"
        )
    return _service


def _parse_date(value: str | None) -> date | None:
    return date.fromisoformat(value) if value is not None else None


def _price_history_payload(ticker: str, frame: pd.DataFrame) -> dict[str, Any]:
    raw_json = frame.to_json(orient="split", date_format="iso")
    payload: dict[str, Any] = json.loads(raw_json) if raw_json else {}
    payload["ticker"] = ticker
    payload["status"] = "success"
    payload["record_count"] = len(frame)
    return payload


async def get_price_history(
    ticker: str, start_date: str | None = None, end_date: str | None = None
) -> dict[str, Any]:
    """Fetch OHLCV price history for `ticker`, smart-cached via the service."""
    try:
        service = _require_service()
        start = _parse_date(start_date)
        end = _parse_date(end_date)
        frame = await service.get_price_history(ticker, start, end)
        return _price_history_payload(ticker, frame)
    except Exception as exc:  # noqa: BLE001 — any failure becomes {"status":"error"}
        return {"status": "error", "error": str(exc)}


async def get_price_history_batch(
    tickers: list[str],
    start_date: str | None = None,
    end_date: str | None = None,
) -> dict[str, Any]:
    """Fetch OHLCV price history for multiple tickers.

    A single bad ticker's failure is captured per-ticker in `results` rather
    than aborting the whole batch; a shared bad `start_date`/`end_date`
    (parsed once up front), or a `tickers` list exceeding
    ``_HISTORY_BATCH_MAX``, fails the whole call instead, since neither can be
    attributed to any one ticker. The happy path (including one with
    per-ticker failures) always carries a top-level ``"status": "success"`` so
    callers can branch on it uniformly before looking at `results`.
    """
    try:
        service = _require_service()
        start = _parse_date(start_date)
        end = _parse_date(end_date)
    except Exception as exc:  # noqa: BLE001 — any failure becomes {"status":"error"}
        return {"status": "error", "error": str(exc)}

    max_tickers = _HISTORY_BATCH_MAX
    if len(tickers) > max_tickers:
        return {
            "status": "error",
            "error": (f"Too many tickers: {len(tickers)} exceeds the batch limit of {max_tickers}"),
        }

    results: dict[str, Any] = {}
    for ticker in tickers:
        try:
            frame = await service.get_price_history(ticker, start, end)
            results[ticker] = _price_history_payload(ticker, frame)
        except Exception as exc:  # noqa: BLE001 — per-ticker isolation
            results[ticker] = {"status": "error", "error": str(exc)}

    success_count = sum(1 for r in results.values() if r["status"] == "success")
    return {
        "status": "success",
        "results": results,
        "success_count": success_count,
        "error_count": len(results) - success_count,
        "tickers": tickers,
    }


def register_tools(registrar: ToolRegistrar) -> None:
    """Register the two price-history tools with explicit names + read-only hints."""
    for fn in (get_price_history, get_price_history_batch):
        registrar.tool(name=f"market_data_{fn.__name__}", annotations=_READ_ONLY_ANNOTATIONS)(fn)
