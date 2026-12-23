"""§2B portfolio_optimize — service 層 Mixin（backtest BacktestEngineMixin 先例）。

`PortfolioService` 以多重繼承混入（service.py 頂部 import）；本模組不 import
pypfopt——優化計算全部委派 `optimizer.py`（該模組延遲 import、extra 缺席時
import graph 不觸）。
"""

from __future__ import annotations

from datetime import date
from typing import Any

import pandas as pd

from . import optimizer

_OBJECTIVES = frozenset({"max_sharpe", "min_volatility", "efficient_risk", "hrp"})


class PortfolioOptimizeMixin:
    """`optimize_portfolio`：標的解析 → 價格史合并 → 優化 → payload。"""

    async def optimize_portfolio(
        self,
        *,
        user_id: str = "default",
        portfolio_name: str = "My Portfolio",
        tickers: list[str] | None = None,
        objective: str = "max_sharpe",
        start_date: str | None = None,
        end_date: str | None = None,
        risk_free_rate: float = 0.0,
        target_volatility: float | None = None,
    ) -> dict[str, Any]:
        if objective not in _OBJECTIVES:
            raise ValueError(f"unknown objective: {objective!r}")
        if objective == "efficient_risk" and target_volatility is None:
            raise ValueError("objective=efficient_risk requires target_volatility")

        await self._ensure_schema()
        symbols, _portfolio_context = await self._resolve_tickers(
            user_id, portfolio_name, tickers, "portfolio optimization"
        )

        start = date.fromisoformat(start_date) if start_date else None
        end = date.fromisoformat(end_date) if end_date else None

        frames = []
        for sym in symbols:
            frame = await self._market_data.get_price_history(sym, start=start, end=end)
            if frame.empty:
                raise ValueError(f"no price history for {sym}")
            frames.append(frame)

        prices = pd.concat(
            [f["Close"].rename(sym) for sym, f in zip(symbols, frames, strict=True)], axis=1
        )
        prices = prices.dropna()
        if len(prices) < optimizer.MIN_PRICES_ROWS:
            raise ValueError(
                f"only {len(prices)} rows after merge, need at least {optimizer.MIN_PRICES_ROWS}"
            )

        if objective == "max_sharpe":
            weights, diagnostics = optimizer.optimize_max_sharpe(prices, risk_free_rate)
        elif objective == "min_volatility":
            weights, diagnostics = optimizer.optimize_min_volatility(prices)
        elif objective == "efficient_risk":
            weights, diagnostics = optimizer.optimize_efficient_risk(
                prices, target_volatility, risk_free_rate
            )
        else:
            weights, diagnostics = optimizer.optimize_hrp(prices)

        return {
            "objective": objective,
            "weights": weights,
            "diagnostics": diagnostics,
            "resolved_tickers": symbols,
            "window": {"start": start_date, "end": end_date},
        }
