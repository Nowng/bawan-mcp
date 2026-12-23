"""Backtesting business logic. Fourth layer: imports engine, optimization, analysis,
strategies, config, and types.

`BacktestingService(market_data, settings=None)` backs all 11 `backtesting_*` MCP tools with
async methods. It owns price-history fetch via the injected `MarketDataService`; everything below
`service`/`tools` in the layer contract (`engine`, `analysis`, `optimization`,
`strategies.signals`/`strategies.templates`/`strategies.ml.*`) is pure compute, never fetching.
Methods 8-11 (the ML-strategy tools) live on `_ExtendedBacktestingMixin` in `service_ml.py`,
method 3 (`walk_forward_analysis`) on its `_WalkForwardMixin` base in `service_walk_forward.py`,
and shared pure helpers live in `service_support.py` -- all split out to keep every file under
the repo's 500-line-per-file cap while `BacktestingService` (this class) remains the one place
all 11 methods are callable from.

Design notes (see the exec plan / task report for full rationale):

- **No persistence.** `maverick.backtesting.store` is not imported here: grepping the legacy
  `maverick_mcp/api/routers/backtesting.py` for all 11 surviving tools finds zero call sites into
  `BacktestPersistenceManager`/`save_*`. Corroborated by this task's frozen constructor signature
  `BacktestingService(market_data, settings=None)` -- no `engine`/session-factory parameter,
  unlike the persisting `PortfolioService`/`ScreeningService`, which both take an `Engine`.
- **Column casing.** `MarketDataService.get_price_history` returns yfinance-cased columns
  (`Open`/`High`/`Low`/`Close`/`Volume`), but `strategies.signals.generate_signals` requires
  lowercase `"close"`/`"volume"` with no fallback. `_fetch_frame` lowercases on fetch, mirroring
  legacy `VectorBTEngine.get_historical_data`'s own `data.columns = [c.lower() for c in ...]`.
  It also raises a clear `ValueError` for an empty fetch before any engine/strategy call.
- **Date-range semantics.** Each method preserves its own legacy tool's exact default-lookback
  (365/730/1095 days) and fetches exactly `[start, end]`, no warmup padding -- legacy never
  padded either.
- **Concurrency.** `compare_strategies`/`backtest_portfolio` bound their per-item backtests with
  `service_support.gather_bounded` (a semaphore of 6, matching legacy `strategy_executor.py`'s
  `max_concurrent_strategies: int = 6` / `batch_processing.py`'s `max_workers: int = 6` -- the
  discoverable "legacy effective parallelism"), merging the legacy `strategy_executor.py`/
  `batch_processing.py` duplication. `create_strategy_ensemble` stays sequential on purpose: it
  shares one mutable `StrategyEnsemble` instance across symbols (weights mutate per call), so
  concurrency there would make results order-dependent -- a correctness hazard, not style.
- **Parameter-override simplification (disclosed).** Legacy accepts override params
  (`fast_period` etc.) as `str | int | None` with a hand-rolled string-coercion helper --
  MCP-client-compat cruft no other ported domain uses. This port uses plain `int | None`/
  `float | None`. Same for `compare_strategies`'s `strategies`: plain `list[str] | None`, not
  legacy's JSON-string fallback.
- **readOnlyHint.** Because nothing persists, `tools.py` marks all 11 tools `readOnlyHint=True`.
"""
# P3a port: verbatim from maverick-mcp/maverick/backtesting/service.py
# (spec node bawan.p3.backtest-service).
# Import adaptations per bawan/p3a-porting-contract.md §1; all other lines identical.

import asyncio
from datetime import date
from typing import TYPE_CHECKING, Any

import pandas as pd

from bawan.backtest import analysis, engine, optimization
from bawan.backtest.config import BacktestingSettings, get_backtesting_settings
from bawan.backtest.service_ml import _ExtendedBacktestingMixin
from bawan.backtest.service_support import (
    BATCH_CONCURRENCY,
    failure_reasons,
    gather_bounded,
    merge_parameters,
    resolve_dates,
    signal_fn_for,
)
from bawan.backtest.strategies import signals as signal_dispatch
from bawan.backtest.strategies import templates
from bawan.backtest.types import (
    BacktestResult,
    CombinedPortfolioBacktestMetrics,
    CombinedPortfolioBacktestResult,
    MonteCarloResult,
    OptimizationResult,
    PortfolioBacktestFailure,
    PortfolioBacktestMetrics,
    PortfolioBacktestResult,
    RunBacktestResult,
    StrategyCatalog,
    StrategyComparisonFailure,
    StrategyComparisonResult,
)

if TYPE_CHECKING:
    from bawan.technical.price_adapter import PriceHistorySource


class BacktestingService(_ExtendedBacktestingMixin):
    """Domain service: fetches price history via the injected `MarketDataService`, generates
    signals via `strategies.signals`, and runs the pure `engine`/`analysis`/`optimization`
    functions. See module docstring for the `service_ml.py`/`service_support.py` split.
    """

    def __init__(
        self,
        market_data: "PriceHistorySource",
        settings: BacktestingSettings | None = None,
    ) -> None:
        self._market_data = market_data
        self._settings = settings or get_backtesting_settings()

    @property
    def settings(self) -> BacktestingSettings:
        return self._settings

    async def _run(self, coro: Any) -> Any:
        """Apply `settings.analysis_timeout_seconds` to `coro`, translating a timeout into the
        same clear `ValueError` shape every other service failure uses. Mirrors
        `TechnicalService._run` exactly."""
        try:
            return await asyncio.wait_for(
                coro, timeout=self._settings.analysis_timeout_seconds
            )
        except TimeoutError as exc:
            raise ValueError(
                "Backtesting analysis timed out after "
                f"{self._settings.analysis_timeout_seconds}s"
            ) from exc

    async def _fetch_frame(self, symbol: str, start: date, end: date) -> pd.DataFrame:
        """Fetch and lowercase-normalize a symbol's OHLCV frame (see module docstring's "Column
        casing" note). Raises a clear `ValueError` for an empty fetch before any engine/strategy
        call ever sees the frame."""
        frame = await self._market_data.get_price_history(symbol, start, end)
        if frame is None or frame.empty:
            raise ValueError(
                f"No price history available for {symbol!r} between {start} and {end}"
            )
        return frame.rename(columns=str.lower)

    async def _run_single_backtest(
        self,
        symbol: str,
        strategy: str,
        start: date,
        end: date,
        *,
        initial_capital: float,
        parameters: dict[str, Any] | None = None,
    ) -> BacktestResult:
        """Shared single-symbol/single-strategy fetch -> signal -> backtest path used by
        `run_backtest`, `monte_carlo_simulation`, `compare_strategies`, and `backtest_portfolio`."""
        frame = await self._fetch_frame(symbol, start, end)
        params = (
            parameters if parameters is not None else merge_parameters(strategy, {})
        )
        entries, exits = signal_dispatch.generate_signals(frame, strategy, params)
        settings = (
            self._settings
            if initial_capital == self._settings.initial_capital
            else self._settings.model_copy(update={"initial_capital": initial_capital})
        )
        return engine.run_backtest(
            frame,
            entries,
            exits,
            symbol=symbol,
            strategy=strategy,
            parameters=params,
            settings=settings,
        )

    # -- 1. run_backtest ----------------------------------------------------

    async def run_backtest(
        self,
        symbol: str,
        strategy: str = "sma_cross",
        start_date: str | None = None,
        end_date: str | None = None,
        initial_capital: float = 10000.0,
        fast_period: int | None = None,
        slow_period: int | None = None,
        period: int | None = None,
        oversold: float | None = None,
        overbought: float | None = None,
        signal_period: int | None = None,
        std_dev: float | None = None,
        lookback: int | None = None,
        threshold: float | None = None,
        z_score_threshold: float | None = None,
        breakout_factor: float | None = None,
    ) -> RunBacktestResult:
        async def _impl() -> RunBacktestResult:
            start, end = resolve_dates(start_date, end_date, default_days=365)
            overrides = {
                "fast_period": fast_period,
                "slow_period": slow_period,
                "period": period,
                "oversold": oversold,
                "overbought": overbought,
                "signal_period": signal_period,
                "std_dev": std_dev,
                "lookback": lookback,
                "threshold": threshold,
                "z_score_threshold": z_score_threshold,
                "breakout_factor": breakout_factor,
            }
            parameters = merge_parameters(strategy, overrides)
            result = await self._run_single_backtest(
                symbol,
                strategy,
                start,
                end,
                initial_capital=initial_capital,
                parameters=parameters,
            )
            return RunBacktestResult(
                **result.model_dump(), analysis=analysis.analyze(result)
            )

        return await self._run(_impl())

    # -- 2. optimize_strategy ------------------------------------------------

    async def optimize_strategy(
        self,
        symbol: str,
        strategy: str = "sma_cross",
        start_date: str | None = None,
        end_date: str | None = None,
        optimization_metric: str = "sharpe_ratio",
        optimization_level: str = "medium",
        top_n: int = 10,
    ) -> OptimizationResult:
        async def _impl() -> OptimizationResult:
            start, end = resolve_dates(start_date, end_date, default_days=730)
            frame = await self._fetch_frame(symbol, start, end)
            grid = optimization.generate_param_grid(strategy, optimization_level)
            return engine.optimize_parameters(
                frame,
                signal_fn_for(strategy),
                grid,
                symbol=symbol,
                strategy=strategy,
                optimization_metric=optimization_metric,
                top_n=top_n,
                settings=self._settings,
            )

        return await self._run(_impl())

    # -- 4. monte_carlo_simulation --------------------------------------------

    async def monte_carlo_simulation(
        self,
        symbol: str,
        strategy: str = "sma_cross",
        start_date: str | None = None,
        end_date: str | None = None,
        num_simulations: int = 1000,
        fast_period: int | None = None,
        slow_period: int | None = None,
        period: int | None = None,
    ) -> MonteCarloResult:
        async def _impl() -> MonteCarloResult:
            start, end = resolve_dates(start_date, end_date, default_days=365)
            overrides = {
                "fast_period": fast_period,
                "slow_period": slow_period,
                "period": period,
            }
            parameters = merge_parameters(strategy, overrides)
            result = await self._run_single_backtest(
                symbol,
                strategy,
                start,
                end,
                initial_capital=self._settings.initial_capital,
                parameters=parameters,
            )
            return analysis.monte_carlo_simulation(
                result.trades, num_simulations=num_simulations
            )

        return await self._run(_impl())

    # -- 5. compare_strategies -------------------------------------------------

    async def compare_strategies(
        self,
        symbol: str,
        strategies: list[str] | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> StrategyComparisonResult:
        async def _impl() -> StrategyComparisonResult:
            strategy_list = strategies or [
                "sma_cross",
                "rsi",
                "macd",
                "bollinger",
                "momentum",
            ]
            start, end = resolve_dates(start_date, end_date, default_days=365)

            async def _one(strategy_name: str) -> BacktestResult:
                parameters = merge_parameters(strategy_name, {})
                return await self._run_single_backtest(
                    symbol,
                    strategy_name,
                    start,
                    end,
                    initial_capital=self._settings.initial_capital,
                    parameters=parameters,
                )

            results, failures = await gather_bounded(strategy_list, _one)
            if not results:
                raise ValueError(
                    f"No strategies could be backtested: {failure_reasons(failures)}"
                )
            comparison = analysis.compare_strategies(results)
            comparison.failed = [
                StrategyComparisonFailure(strategy=name, error=error)
                for name, error in failures
            ]
            if failures:
                comparison.summary = (
                    f"{comparison.summary.rstrip()} {len(failures)} of "
                    f"{len(strategy_list)} strategies failed (see failed)."
                )
            return comparison

        return await self._run(_impl())

    # -- 6. list_strategies ------------------------------------------------

    async def list_strategies(
        self, strategy_name: str | None = None
    ) -> StrategyCatalog:
        """List the strategy catalog, optionally filtered to one strategy.

        Args:
            strategy_name: Exact strategy type to filter by; `None` returns
                the full catalog. Raises `ValueError` for unknown names.
        """
        async def _impl() -> StrategyCatalog:
            available_types = templates.list_available_strategies()
            if strategy_name is not None:
                if strategy_name not in available_types:
                    raise ValueError(f"Unknown strategy: {strategy_name}")
                available_types = [strategy_name]
            strategy_infos = {
                t: templates.get_strategy_info(t)
                for t in available_types
            }
            return StrategyCatalog(
                available_strategies=strategy_infos,
                total_count=len(strategy_infos),
                categories={
                    "trend_following": [
                        "sma_cross",
                        "ema_cross",
                        "macd",
                        "breakout",
                        "bbands_breakout",
                    ],
                    "mean_reversion": [
                        "rsi",
                        "bollinger",
                        "mean_reversion",
                        "stochastic_cross",
                    ],
                    "momentum": ["momentum", "volume_momentum"],
                },
            )

        return await self._run(_impl())

    # -- 7. backtest_portfolio -------------------------------------------------

    async def backtest_portfolio(
        self,
        symbols: list[str],
        strategy: str = "sma_cross",
        start_date: str | None = None,
        end_date: str | None = None,
        initial_capital: float = 10000.0,
        position_size: float = 0.1,
        fast_period: int | None = None,
        slow_period: int | None = None,
        period: int | None = None,
        mode: str = "combined",
    ) -> PortfolioBacktestResult | CombinedPortfolioBacktestResult:
        """Backtest one strategy across several symbols.

        `mode="combined"` (§2A default -- a deliberate behavior change over the legacy
        per-symbol-average aggregation) runs ONE joint vectorbt simulation: all symbols
        share a single cash pool and every entry deploys `position_size` of the current
        total equity (`size_type="percent"`); metrics come from the combined equity
        curve. `mode="independent"` preserves the legacy path verbatim: each symbol is
        backtested on its own `initial_capital * position_size` slice and aggregated by
        averaging. Symbols whose fetch/signal-generation raises land in `failed` and
        never break the rest of the run.
        """
        if mode not in ("combined", "independent"):
            raise ValueError(f"mode must be 'combined' or 'independent', got {mode!r}")

        async def _impl_combined() -> CombinedPortfolioBacktestResult:
            start, end = resolve_dates(start_date, end_date, default_days=365)
            overrides = {
                "fast_period": fast_period,
                "slow_period": slow_period,
                "period": period,
            }
            parameters = merge_parameters(strategy, overrides)

            # `gather_bounded` filters on `isinstance(r, BacktestResult)`, so the combined
            # path cannot reuse it -- this mirrors its semantics (bounded semaphore, input
            # order kept, failures as `(symbol, error)`) but carries (close, entries, exits)
            # per symbol instead.
            sem = asyncio.Semaphore(BATCH_CONCURRENCY)

            async def _one(
                sym: str,
            ) -> tuple[str, pd.Series, pd.Series, pd.Series] | str:
                try:
                    async with sem:
                        frame = await self._fetch_frame(sym, start, end)
                        entries, exits = signal_dispatch.generate_signals(
                            frame, strategy, parameters
                        )
                    return sym, frame["close"], entries, exits
                except Exception as exc:  # noqa: BLE001 - per-symbol isolation, mirrors gather_bounded
                    return str(exc) or type(exc).__name__

            raw = await asyncio.gather(*(_one(sym) for sym in symbols))
            fetched = [r for r in raw if not isinstance(r, str)]
            failures = [
                (sym, r)
                for sym, r in zip(symbols, raw, strict=True)
                if isinstance(r, str)
            ]
            if not fetched:
                raise ValueError(
                    f"No symbols could be backtested: {failure_reasons(failures)}"
                )

            # Union-aligned 2D frames: missing days stay NaN in `close` and False in
            # the signal frames (vectorbt handles the gaps internally).
            closes = pd.DataFrame({sym: close for sym, close, _, _ in fetched})
            entries_df = pd.DataFrame({sym: entries for sym, _, entries, _ in fetched})
            exits_df = pd.DataFrame({sym: exits for sym, _, _, exits in fetched})
            entries_df = entries_df.fillna(False).astype(bool)
            exits_df = exits_df.fillna(False).astype(bool)

            settings = (
                self._settings
                if initial_capital == self._settings.initial_capital
                else self._settings.model_copy(update={"initial_capital": initial_capital})
            )
            result = engine.run_combined_backtest(
                closes, entries_df, exits_df, size=position_size, settings=settings
            )

            summary = (
                f"Combined portfolio backtest of {len(fetched)} symbols "
                f"with {strategy} strategy"
            )
            if failures:
                summary += (
                    f"; {len(failures)} of {len(symbols)} symbols failed (see failed)"
                )

            return CombinedPortfolioBacktestResult(
                portfolio_metrics=CombinedPortfolioBacktestMetrics(
                    symbols_tested=len(fetched),
                    total_return=result.total_return,
                    sharpe=result.sharpe_ratio,
                    max_drawdown=result.max_drawdown,
                    total_trades=result.total_trades,
                    per_symbol_trades=result.per_symbol_trades,
                ),
                equity_curve=result.equity_curve,
                summary=summary,
                failed=[
                    PortfolioBacktestFailure(symbol=sym, error=error)
                    for sym, error in failures
                ],
            )

        async def _impl() -> PortfolioBacktestResult | CombinedPortfolioBacktestResult:
            if mode == "combined":
                return await _impl_combined()
            start, end = resolve_dates(start_date, end_date, default_days=365)
            overrides = {
                "fast_period": fast_period,
                "slow_period": slow_period,
                "period": period,
            }
            parameters = merge_parameters(strategy, overrides)
            capital_per_symbol = initial_capital * position_size

            async def _one(sym: str) -> BacktestResult:
                return await self._run_single_backtest(
                    sym,
                    strategy,
                    start,
                    end,
                    initial_capital=capital_per_symbol,
                    parameters=parameters,
                )

            results, failures = await gather_bounded(symbols, _one)
            if not results:
                raise ValueError(
                    f"No symbols could be backtested: {failure_reasons(failures)}"
                )

            total_return = sum(r.metrics.total_return for r in results) / len(results)
            average_sharpe = sum(r.metrics.sharpe_ratio for r in results) / len(results)
            # `BacktestMetrics.max_drawdown` is signed (0 or negative); the worst
            # constituent drawdown is the most negative value, i.e. `min()`, not
            # `max()`. `max()` selected the mildest constituent instead of the
            # worst, understating portfolio-level risk.
            max_drawdown = min(r.metrics.max_drawdown for r in results)
            total_trades = sum(r.metrics.total_trades for r in results)
            summary = (
                f"Portfolio backtest of {len(results)} symbols with {strategy} strategy"
            )
            if failures:
                summary += (
                    f"; {len(failures)} of {len(symbols)} symbols failed (see failed)"
                )

            return PortfolioBacktestResult(
                portfolio_metrics=PortfolioBacktestMetrics(
                    symbols_tested=len(results),
                    total_return=total_return,
                    average_sharpe=average_sharpe,
                    max_drawdown=max_drawdown,
                    total_trades=total_trades,
                ),
                individual_results=results,
                summary=summary,
                failed=[
                    PortfolioBacktestFailure(symbol=sym, error=error)
                    for sym, error in failures
                ],
            )

        return await self._run(_impl())

    # -- 8. export_signals (RD-Agent B2 port) --------------------------------

    async def export_signals(
        self,
        symbol: str,
        strategy: str = "sma_cross",
        start_date: str | None = None,
        end_date: str | None = None,
        fast_period: int | None = None,
        slow_period: int | None = None,
        period: int | None = None,
        oversold: float | None = None,
        overbought: float | None = None,
        signal_period: int | None = None,
        std_dev: float | None = None,
        lookback: int | None = None,
        threshold: float | None = None,
        z_score_threshold: float | None = None,
        breakout_factor: float | None = None,
    ) -> list[dict[str, Any]]:
        """Stateless signal->factor bridge (RD-Agent B2 port): run the strategy's entries
        signal over the symbol's frame and emit one record per bar --
        `{"ticker": symbol, "date": "YYYY-MM-DD", "value": 1.0|0.0}` -- shaped for the
        factor domain's consumers (`factor_ic`, `factor_quantile_returns`,
        `factor_turnover`). `value` comes from the entries signal as-is (1.0 on entry
        bars, 0.0 otherwise); warmup NaN coerces to 0.0 so downstream consumers never
        see NaN. Runs no backtest and persists nothing."""

        async def _impl() -> list[dict[str, Any]]:
            start, end = resolve_dates(start_date, end_date, default_days=365)
            overrides = {
                "fast_period": fast_period,
                "slow_period": slow_period,
                "period": period,
                "oversold": oversold,
                "overbought": overbought,
                "signal_period": signal_period,
                "std_dev": std_dev,
                "lookback": lookback,
                "threshold": threshold,
                "z_score_threshold": z_score_threshold,
                "breakout_factor": breakout_factor,
            }
            parameters = merge_parameters(strategy, overrides)
            frame = await self._fetch_frame(symbol, start, end)
            entries, _exits = signal_dispatch.generate_signals(frame, strategy, parameters)
            values = pd.to_numeric(entries, errors="coerce").fillna(0.0).astype(float)
            return [
                {"ticker": symbol, "date": idx.strftime("%Y-%m-%d"), "value": float(v)}
                for idx, v in zip(frame.index, values, strict=True)
            ]

        return await self._run(_impl())
