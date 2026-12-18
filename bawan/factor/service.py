"""§3A FactorService：因子記錄 → 面板 → 接市場價格 seam → engine 統計。

records 契約：`[{"ticker": "2330", "date": "2024-01-02", "value": 1.5}, ...]`
- 重複 (ticker, date) 保留最後一筆。
- 無價格歷史的 ticker 跳過並記於 `skipped_tickers`；全部無價格 → ValueError。
- 单元格上限 MAX_FACTOR_CELLS（DoS 防護，比對 backtest service 前例）。
- analyze_turnover 為純因子統計，不取價格。
"""

from __future__ import annotations

import logging
import math
from typing import Any

import pandas as pd

from bawan.factor.engine import (
    forward_returns,
    information_coefficient,
    quantile_returns,
    rank_autocorrelation,
)

logger = logging.getLogger(__name__)

MAX_FACTOR_CELLS = 50_000

__all__ = ["MAX_FACTOR_CELLS", "FactorService"]


class FactorService:
    """因子分析服務：IC、分數量化報酬、rank 自相關（turnover）。"""

    def __init__(self, market_data: Any) -> None:
        self._market_data = market_data

    # --- 面板建構 ------------------------------------------------------------

    def _build_panel(self, records: list[dict]) -> pd.DataFrame:
        """records → 日期×ticker 因子面板；驗證失敗一律 ValueError。"""
        if not isinstance(records, list) or not records:
            raise ValueError("records must be a non-empty list")
        cells: dict[tuple[str, pd.Timestamp], float] = {}
        for i, rec in enumerate(records):
            if not isinstance(rec, dict):
                raise ValueError(f"record {i}: must be an object")  # noqa: TRY004 — 服务契约：所有验证失败一律 ValueError
            ticker = rec.get("ticker")
            date = rec.get("date")
            value = rec.get("value")
            if not isinstance(ticker, str) or not ticker.strip():
                raise ValueError(f"record {i}: ticker must be a non-empty string")
            if not isinstance(date, str) or not date.strip():
                raise ValueError(f"record {i}: date must be an ISO date string")
            try:
                ts = pd.Timestamp(date).normalize()
            except (ValueError, OverflowError) as exc:
                raise ValueError(f"record {i}: invalid date {date!r}") from exc
            if pd.isna(ts):
                raise ValueError(f"record {i}: invalid date {date!r}")
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"record {i}: value must be numeric, got {type(value).__name__}")  # noqa: TRY004 — 服务契约：所有验证失败一律 ValueError
            if not math.isfinite(value):
                raise ValueError(f"record {i}: value must be finite")
            cells[(ticker.strip(), ts)] = float(value)
        if len(cells) > MAX_FACTOR_CELLS:
            raise ValueError(f"factor panel too large: {len(cells)} cells (max {MAX_FACTOR_CELLS})")
        tickers = sorted({t for t, _ in cells})
        dates = sorted({d for _, d in cells})
        panel = pd.DataFrame(
            index=pd.DatetimeIndex(dates, name="date"), columns=tickers, dtype=float
        )
        for (ticker, ts), value in cells.items():
            panel.at[ts, ticker] = value
        return panel

    async def _fetch_close(self, panel: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
        """逐 ticker 取 Close；無價格歷史者跳過。全部缺席 → ValueError。"""
        start = panel.index.min().date()
        end = panel.index.max().date()
        frames: dict[str, pd.Series] = {}
        skipped: list[str] = []
        for ticker in panel.columns:
            frame = await self._market_data.get_price_history(ticker, start, end)
            if frame is None or frame.empty or "Close" not in getattr(frame, "columns", []):
                skipped.append(ticker)
                continue
            series = frame["Close"].copy()
            series.index = pd.to_datetime(series.index)
            frames[ticker] = series
        if not frames:
            raise ValueError("no price history for any factor ticker")
        return pd.DataFrame(frames), skipped

    def _window(self, panel: pd.DataFrame) -> dict[str, str]:
        return {
            "start": panel.index.min().strftime("%Y-%m-%d"),
            "end": panel.index.max().strftime("%Y-%m-%d"),
        }

    # --- 公開 API ---------------------------------------------------------------

    async def analyze_ic(self, records: list[dict], horizon: int = 5) -> dict[str, Any]:
        panel = self._build_panel(records)
        close, skipped = await self._fetch_close(panel)
        factor = panel[[c for c in panel.columns if c in close.columns]]
        fwd = forward_returns(close, horizon).reindex(factor.index)
        ic = information_coefficient(factor, fwd)
        return {
            "status": "success",
            **ic,
            "horizon": horizon,
            "window": self._window(factor),
            "tickers": list(factor.columns),
            "skipped_tickers": skipped,
        }

    async def analyze_quantile_returns(
        self, records: list[dict], horizon: int = 5, n_quantiles: int = 5
    ) -> dict[str, Any]:
        panel = self._build_panel(records)
        close, skipped = await self._fetch_close(panel)
        factor = panel[[c for c in panel.columns if c in close.columns]]
        fwd = forward_returns(close, horizon).reindex(factor.index)
        result = quantile_returns(factor, fwd, n_quantiles=n_quantiles)
        return {
            "status": "success",
            **result,
            "horizon": horizon,
            "n_quantiles": n_quantiles,
            "window": self._window(factor),
            "tickers": list(factor.columns),
            "skipped_tickers": skipped,
        }

    async def analyze_turnover(self, records: list[dict], periods: int = 1) -> dict[str, Any]:
        panel = self._build_panel(records)
        autocorr = rank_autocorrelation(panel, periods)
        return {
            "status": "success",
            "rank_autocorrelation": autocorr,
            "turnover": (1.0 - autocorr) if autocorr is not None else None,
            "periods": periods,
            "window": self._window(panel),
            "tickers": list(panel.columns),
        }
