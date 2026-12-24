"""MCP tool registrations for backtesting. Top layer: imports service and below.

**The phase's availability contract.** `service.py` (transitively, via `engine`/`analysis`/
`strategies.signals`/`strategies.ml.*`) imports `vectorbt`/`sklearn` at module top level. This
module -- and `tools_support.py`/`tools_ml.py`, which it composes -- must import cleanly on a
base install with zero backtesting extras, so none of the three ever imports
`maverick.backtesting.service` (or anything that imports it) at module level; `BacktestingService`
is referenced only under `TYPE_CHECKING` (`from __future__ import annotations` keeps the
`configure(service: BacktestingService)` hint a lazy string). `register()` probes for the extra
via `tools_support.backtesting_extra_available()` (re-exported here as `_backtesting_extra_available`
so tests can `monkeypatch.setattr(tools, "_backtesting_extra_available", ...)` to simulate the
extra's absence without needing to actually uninstall vectorbt) and registers zero tools with one
clear warning log if it's missing -- the base install must boot with no traceback.

**readOnlyHint.** All 13 tools are marked `readOnlyHint=True`: grepping the legacy
`maverick_mcp/api/routers/backtesting.py` for every surviving tool finds zero persistence call
sites (see `service.py`'s module docstring), so none of these tools mutate server-side state --
they only fetch market data and compute. `backtesting_generate_report` (the A4 port) additionally
writes one caller-requested HTML report file under `out_dir` -- an artifact the caller asked for,
not server state. `backtesting_export_signals` (the RD-Agent B2 port) computes signal records
only -- no backtest, no artifact.

Tool functions 8-11 (the ML-strategy tools) live in `tools_ml.py`, split out to keep this file
under the repo's 500-line-per-file cap; `_READ_ONLY_TOOLS` below still registers all 15.

**Tool 12, `backtesting_parse_strategy`,** is unlike the other 13: it needs no
`BacktestingService`/`vectorbt` at all (`strategies.parser.StrategyParser` is pure-Python plus,
optionally, `platform.llm`). It still registers only under this same `[backtesting]`-extra guard
(not unconditionally) per the phase 7 decision log, for one registration surface consistent with
the rest of this domain's tools rather than a second bespoke guard for one tool.
"""
# P3a port: verbatim from maverick-mcp/maverick/backtesting/tools.py
# (spec node bawan.p3.backtest-tools).
# Import adaptations per bawan/p3a-porting-contract.md §1; all other lines identical.

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from bawan.backtest.service_screener_bridge import (
    configure_screening,
    require_screening_service,
    run_screener_backtests,
)
from bawan.backtest.strategies.parser import StrategyParser
from bawan.backtest.tools_ml import (
    backtesting_analyze_market_regimes,
    backtesting_create_strategy_ensemble,
    backtesting_run_ml_strategy_backtest,
    backtesting_train_ml_predictor,
)
from bawan.backtest.tools_support import (
    READ_ONLY_ANNOTATIONS,
    configure,
    success_payload,
)
from bawan.backtest.tools_support import (
    backtesting_extra_available as _backtesting_extra_available,
)
from bawan.backtest.tools_support import (
    require_service as _require_service,
)

if TYPE_CHECKING:
    from bawan.backtest.service import BacktestingService  # noqa: F401
    from bawan.platform.registry import ToolRegistrar

__all__ = ["configure", "configure_screening", "register"]

logger = logging.getLogger(__name__)


async def backtesting_run_backtest(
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
) -> dict[str, Any]:
    """Run a single-strategy backtest and return metrics, trades, and analysis."""
    try:
        service = _require_service()
        result = await service.run_backtest(
            symbol,
            strategy=strategy,
            start_date=start_date,
            end_date=end_date,
            initial_capital=initial_capital,
            fast_period=fast_period,
            slow_period=slow_period,
            period=period,
            oversold=oversold,
            overbought=overbought,
            signal_period=signal_period,
            std_dev=std_dev,
            lookback=lookback,
            threshold=threshold,
            z_score_threshold=z_score_threshold,
            breakout_factor=breakout_factor,
        )
        return success_payload(result)
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


async def backtesting_generate_report(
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
    out_dir: str = "reports",
) -> dict[str, Any]:
    """Run the backtest, write a self-contained HTML report, and return concise stats + path."""
    try:
        service = _require_service()
        result = await service.run_backtest(
            symbol,
            strategy=strategy,
            start_date=start_date,
            end_date=end_date,
            initial_capital=initial_capital,
            fast_period=fast_period,
            slow_period=slow_period,
            period=period,
            oversold=oversold,
            overbought=overbought,
            signal_period=signal_period,
            std_dev=std_dev,
            lookback=lookback,
            threshold=threshold,
            z_score_threshold=z_score_threshold,
            breakout_factor=breakout_factor,
        )
        # Lazy import: plotly/jinja2 only resolve behind the [backtesting] extra gate,
        # keeping this module's import graph vectorbt-free (design §A4).
        from bawan.backtest import reporting

        payload = reporting.generate_report(
            result, strategy=strategy, symbol=symbol, out_dir=out_dir,
        )
        return {"status": "success", **payload}
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


async def backtesting_export_signals(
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
) -> dict[str, Any]:
    """Export the strategy's signal as flat factor records (RD-Agent B2 port): one
    `{"ticker", "date", "value": 1.0|0.0}` record per bar, shaped for the factor
    domain's IC/quantile/turnover tools. Runs no backtest and persists nothing."""
    try:
        service = _require_service()
        records = await service.export_signals(
            symbol,
            strategy=strategy,
            start_date=start_date,
            end_date=end_date,
            fast_period=fast_period,
            slow_period=slow_period,
            period=period,
            oversold=oversold,
            overbought=overbought,
            signal_period=signal_period,
            std_dev=std_dev,
            lookback=lookback,
            threshold=threshold,
            z_score_threshold=z_score_threshold,
            breakout_factor=breakout_factor,
        )
        return {"status": "success", "records": records, "record_count": len(records)}
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


async def backtesting_optimize_strategy(
    symbol: str,
    strategy: str = "sma_cross",
    start_date: str | None = None,
    end_date: str | None = None,
    optimization_metric: str = "sharpe_ratio",
    optimization_level: str = "medium",
    top_n: int = 10,
) -> dict[str, Any]:
    """Grid-search a strategy's parameters (sma_cross, rsi, macd, bollinger, or momentum only)."""
    try:
        service = _require_service()
        result = await service.optimize_strategy(
            symbol,
            strategy=strategy,
            start_date=start_date,
            end_date=end_date,
            optimization_metric=optimization_metric,
            optimization_level=optimization_level,
            top_n=top_n,
        )
        return success_payload(result)
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


async def backtesting_walk_forward_analysis(
    symbol: str,
    strategy: str = "sma_cross",
    start_date: str | None = None,
    end_date: str | None = None,
    window_size: int = 252,
    step_size: int = 63,
) -> dict[str, Any]:
    """Roll a strategy forward through repeated optimize/test windows to gauge robustness."""
    try:
        service = _require_service()
        result = await service.walk_forward_analysis(
            symbol,
            strategy=strategy,
            start_date=start_date,
            end_date=end_date,
            window_size=window_size,
            step_size=step_size,
        )
        return success_payload(result)
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


async def backtesting_monte_carlo_simulation(
    symbol: str,
    strategy: str = "sma_cross",
    start_date: str | None = None,
    end_date: str | None = None,
    num_simulations: int = 1000,
    fast_period: int | None = None,
    slow_period: int | None = None,
    period: int | None = None,
) -> dict[str, Any]:
    """Bootstrap-resample a backtest's trades to estimate a return/drawdown distribution."""
    try:
        service = _require_service()
        result = await service.monte_carlo_simulation(
            symbol,
            strategy=strategy,
            start_date=start_date,
            end_date=end_date,
            num_simulations=num_simulations,
            fast_period=fast_period,
            slow_period=slow_period,
            period=period,
        )
        return success_payload(result)
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


async def backtesting_compare_strategies(
    symbol: str,
    strategies: list[str] | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> dict[str, Any]:
    """Backtest multiple strategies on the same symbol and rank them."""
    try:
        service = _require_service()
        result = await service.compare_strategies(
            symbol, strategies=strategies, start_date=start_date, end_date=end_date
        )
        return success_payload(result)
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


async def backtesting_list_strategies(
    strategy_name: str | None = None,
) -> dict[str, Any]:
    """List available rule-based strategy templates with their default parameters.

    Pass `strategy_name` to filter the catalog down to a single strategy.
    """
    try:
        service = _require_service()
        result = await service.list_strategies(strategy_name=strategy_name)
        return success_payload(result)
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


async def backtesting_backtest_portfolio(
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
) -> dict[str, Any]:
    """Backtest one strategy across multiple symbols and aggregate portfolio-level
    metrics.

    `mode="combined"` (default) runs ONE joint vectorbt simulation: all symbols share a
    single cash pool and every entry deploys `position_size` of the current total equity
    (`cash_sharing=True`, `size_type="percent"`). `total_return`/`sharpe`/`max_drawdown`
    come from the combined equity curve; `per_symbol_trades` counts trades per symbol.

    `mode="independent"` preserves the legacy behavior: each symbol is backtested on its
    own capital slice (`initial_capital * position_size`) and `total_return`/
    `average_sharpe` are per-symbol averages; `max_drawdown` is the worst (most negative)
    constituent drawdown, not a joint-portfolio calculation. Any other `mode` value is
    rejected with an error payload."""
    try:
        service = _require_service()
        result = await service.backtest_portfolio(
            symbols,
            strategy=strategy,
            start_date=start_date,
            end_date=end_date,
            initial_capital=initial_capital,
            position_size=position_size,
            fast_period=fast_period,
            slow_period=slow_period,
            period=period,
            mode=mode,
        )
        return success_payload(result)
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


async def backtesting_parse_strategy(description: str) -> dict[str, Any]:
    """Parse a natural-language strategy description into a strategy type and parameters,
    using the configured BYOK LLM when available and degrading to zero-dependency keyword
    parsing otherwise (see `strategies.parser.StrategyParser.parse_with_llm`)."""
    try:
        parser = StrategyParser()
        config = await parser.parse_with_llm(description)
        method = config.pop("method", "simple_degraded")
        if parser.validate_strategy(config):
            return {
                "success": True,
                "strategy": config,
                "method": method,
                "message": f"Successfully parsed as {config['strategy_type']} strategy",
            }
        return {
            "success": False,
            "strategy": config,
            "method": method,
            "message": "Could not fully parse strategy, using defaults",
        }
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


async def backtesting_from_screener(
    screen: str = "bullish",
    filters: dict[str, Any] | None = None,
    strategy: str = "sma_cross",
    strategy_params: dict[str, Any] | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    max_symbols: int = 20,
) -> dict[str, Any]:
    """Run a strategy's backtest over a screening universe (P1 roadmap Task 4).

    `screen` selects the universe: "bullish" / "bearish" read the latest
    persisted screening snapshot; "custom" applies `filters` as
    ScreeningCriteria against that same latest snapshot -- it does **not**
    re-run criteria against live market data. Per-symbol backtest failures are
    isolated: the batch continues and the failing entry carries its error.
    """
    try:
        screening_service = require_screening_service()
        service = _require_service()
        return await run_screener_backtests(
            screening_service,
            service,
            screen=screen,
            strategy=strategy,
            strategy_params=strategy_params,
            filters=filters,
            start_date=start_date,
            end_date=end_date,
            max_symbols=max_symbols,
        )
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


_READ_ONLY_TOOLS = (
    backtesting_run_backtest,
    backtesting_generate_report,
    backtesting_export_signals,
    backtesting_optimize_strategy,
    backtesting_walk_forward_analysis,
    backtesting_monte_carlo_simulation,
    backtesting_compare_strategies,
    backtesting_list_strategies,
    backtesting_backtest_portfolio,
    backtesting_run_ml_strategy_backtest,
    backtesting_train_ml_predictor,
    backtesting_analyze_market_regimes,
    backtesting_create_strategy_ensemble,
    backtesting_parse_strategy,
    backtesting_from_screener,
)  # all 15: nothing persists server-side (see module docstring), so nothing is non-read-only.


def register(mcp: ToolRegistrar) -> None:
    """Register all 15 `backtesting_*` tools, or zero of them with one clear warning log if the
    `[backtesting]` extra isn't installed -- the phase's availability contract. Never raises
    either way."""
    if not _backtesting_extra_available():
        logger.warning(
            "backtesting.tools: the '[backtesting]' extra is not installed (vectorbt missing); "
            "registering zero backtesting tools. Install with `uv sync --extra backtesting` to "
            "enable them."
        )
        return
    for fn in _READ_ONLY_TOOLS:
        mcp.tool(name=fn.__name__, annotations=READ_ONLY_ANNOTATIONS)(fn)
