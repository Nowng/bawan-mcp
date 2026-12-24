"""本益比河流圖工具（P2 Task 1，節點 ``bawan.market_data.river-chart-tool``）。

``get_pe_river_chart``：以近 N 年（預設 3 年）日行情抽樣（每 5 個交易日取 1 點），
逐日向 ``/exchangeReport/BWIBBU_d`` 取該檔的歷史本益比，計算 5/25/50/75/95
百分位帶（河流圖），並把當前本益比定位到帶上、給出偏低/合理/偏高判定。

純計算在 ``bawan/market_data/services/valuation_history.py``（無 I/O、可單測）；
本模組只做编排：adapter 抓價格、``valuation_ratios`` 抓估值、錯誤一律轉回
P1 慣例的 ``{"status": "error", "error": ...}`` dict。
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from datetime import date, timedelta
from typing import Any

from ...platform.api_client import TWSEAPIClient
from ...platform.registry import ToolRegistrar
from ...sources.twse.bwibbu_d import valuation_ratios
from ...technical.price_adapter import PriceHistoryAdapter
from ..services.valuation_history import compute_river_bands, position_of, sample_every_n

_client: TWSEAPIClient | None = None

_SAMPLE_EVERY = 5
_MIN_YEARS = 1
_MAX_YEARS = 10


def register_tools(registrar: ToolRegistrar, client: TWSEAPIClient | None = None) -> None:
    """Register the river-chart tool (dict contract, P1 慣例)."""
    global _client
    _client = client or TWSEAPIClient.get_instance()

    @registrar.tool
    async def get_pe_river_chart(symbol: str, years: int = 3) -> dict[str, Any]:
        """查詢個股本益比河流圖：近 N 年歷史 PER 的百分位帶與當前估值定位。

        以每 5 個交易日抽樣 1 點，逐日比對 BWIBBU_d 估值資料計算 5/25/50/75/95
        百分位帶；當前本益比落帶位置與判定（偏低/合理/偏高）一併回傳。

        Args:
            symbol: 四位數字股票代號（例：2330）。
            years: 回溯年數（1–10，預設 3）。
        """
        try:
            return await _build_river_chart(symbol, years, _client)
        except Exception as exc:  # noqa: BLE001 - P1 dict contract: 例外轉 error dict
            return {"status": "error", "error": str(exc)}


async def _build_river_chart(symbol: str, years: int, client: Any) -> dict[str, Any]:
    if not (isinstance(symbol, str) and symbol.isdigit() and len(symbol) == 4):
        raise ValueError("symbol 必須為四位數字股票代號（例：2330）")
    if not isinstance(years, int) or years < _MIN_YEARS or years > _MAX_YEARS:
        raise ValueError(f"years 必須為 {_MIN_YEARS}–{_MAX_YEARS} 的整數")

    end = date.today()
    start = end - timedelta(days=365 * years)
    adapter = PriceHistoryAdapter(client)
    frame = await adapter.get_price_history(symbol, start, end)
    if frame is None or frame.empty:
        raise ValueError(f"{symbol} 查無價格歷史（{start.isoformat()} ~ {end.isoformat()}）")

    trading_dates = [ts.date() for ts in frame.index]
    sampled = sample_every_n(trading_dates, _SAMPLE_EVERY)

    per_points: list[tuple[str, float | None]] = []
    history: list[dict[str, Any]] = []
    close_by_day = {ts.date(): float(val) for ts, val in zip(frame.index, frame["Close"], strict=True)}
    for day in sampled:
        report = await asyncio.to_thread(valuation_ratios, client, day.strftime("%Y%m%d"))
        row = next((v for v in report.valuations if v.code == symbol), None)
        per = float(row.pe) if row is not None and row.pe is not None else None
        day_str = day.strftime("%Y%m%d")
        per_points.append((day_str, per))
        history.append(
            {
                "date": day_str,
                "per": round(per, 2) if per is not None else None,
                "close": round(close_by_day.get(day, 0.0), 2),
            }
        )

    bands_result = compute_river_bands(per_points)
    latest = next((p for p in reversed(history) if p["per"] is not None), None)
    current_per = latest["per"] if latest else None
    position, verdict = position_of(current_per, bands_result)

    data_notes = [f"每 {_SAMPLE_EVERY} 個交易日抽樣 1 點，共 {bands_result['sample_count']} 點有效 PER"]
    missing = sum(1 for p in per_points if p[1] is None)
    if missing:
        data_notes.append(f"{missing} 個抽樣日無有效本益比（可能未涵蓋於估值資料，上櫃个股常見）")

    return {
        "status": "success",
        "symbol": symbol,
        "years": years,
        "sample_count": bands_result["sample_count"],
        "bands": bands_result["bands"],
        "current": {
            "date": latest["date"] if latest else None,
            "per": current_per,
            "position": position,
            "verdict": verdict,
        },
        "history": history,
        "data_notes": data_notes,
    }


__all__ = ["register_tools"]

# Keep ruff happy about the unused-import guard for optional typing usage.
_ = Callable
