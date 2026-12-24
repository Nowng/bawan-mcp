"""Screener→backtest bridge: run strategies over a screening snapshot's universe.

Pure orchestration (P1 roadmap Task 4, design ruling 4/8): both services are
dependency-injected, so this module never constructs a `ScreeningService` or
touches the database itself — the registry wiring in `bawan/backtest/__init__.py`
configures the screening seam once at startup. Only `bawan.screening.types`
(pure pydantic) is imported from the screening domain.

`screen` selects the universe:

- ``"bullish"`` → ``ScreeningService.get_bullish(limit=max_symbols)``
- ``"bearish"`` → ``ScreeningService.get_bearish(limit=max_symbols)``
- ``"custom"``  → ``ScreeningCriteria(**filters)`` +
  ``ScreeningService.get_by_criteria(criteria, limit=max_symbols)``

Note (ruling 4): "custom" screens read the *latest persisted screening
snapshot* via ``get_by_criteria``; they do not re-run criteria against live
market data.

Per-symbol backtests are failure-isolated: one symbol raising does not abort
the batch — its entry carries ``{"status": "error", "error": ...}`` while the
rest continue. Aggregate statistics are hand-computed (plain Python, no
numpy): count, mean/median total return, win rate (share of positive
returns), mean Sharpe.

Ruling 8: unknown keys in ``strategy_params`` are rejected up front with an
error naming them. Allowed keys are the named overrides of
``BacktestingService.run_backtest`` plus the active strategy's template
parameters.
"""

from __future__ import annotations

import statistics
from typing import Any

from bawan.backtest.strategies.templates import STRATEGY_TEMPLATES
from bawan.screening.types import ScreeningCriteria

# Named overrides accepted by BacktestingService.run_backtest (beyond symbol /
# strategy / start_date / end_date / initial_capital).
_RUN_BACKTEST_OVERRIDE_KEYS = frozenset(
    {
        "fast_period",
        "slow_period",
        "period",
        "oversold",
        "overbought",
        "signal_period",
        "std_dev",
        "lookback",
        "threshold",
        "z_score_threshold",
        "breakout_factor",
    }
)

_METRIC_KEYS = (
    "total_return",
    "sharpe_ratio",
    "max_drawdown",
    "win_rate",
    "total_trades",
)

_screening_service: Any = None


def configure_screening(service: Any) -> None:
    """Inject the ScreeningService used by the tool shell (registry wiring)."""
    global _screening_service
    _screening_service = service


def require_screening_service() -> Any:
    if _screening_service is None:
        raise RuntimeError(
            "backtest.service_screener_bridge: configure_screening(service) was not called"
        )
    return _screening_service


def _allowed_param_keys(strategy: str) -> frozenset[str]:
    template = STRATEGY_TEMPLATES.get(strategy) or {}
    return _RUN_BACKTEST_OVERRIDE_KEYS | frozenset((template.get("parameters") or {}).keys())


def _validate_strategy_params(strategy: str, strategy_params: dict[str, Any] | None) -> str | None:
    """Return an error message for unknown keys, or None when valid (ruling 8)."""
    if not strategy_params:
        return None
    allowed = _allowed_param_keys(strategy)
    unknown = sorted(key for key in strategy_params if key not in allowed)
    if unknown:
        return (
            f"unknown strategy_params key(s) for strategy {strategy!r}: "
            f"{', '.join(unknown)}; allowed keys: {', '.join(sorted(allowed))}"
        )
    return None


def _metric(metrics: Any, name: str) -> Any:
    return getattr(metrics, name, None) if metrics is not None else None


def _stale_snapshot_warnings(universe: list[Any], start_date: str | None) -> list[str]:
    if not start_date:
        return []
    stale = sorted(
        {
            date
            for date in (getattr(item, "date_analyzed", None) for item in universe)
            if date and date < start_date
        }
    )
    return [
        f"screening snapshot dated {date} is older than start_date {start_date}"
        for date in stale
    ]


def _aggregate(results: list[dict[str, Any]]) -> dict[str, Any] | None:
    successes = [item for item in results if item["status"] == "success"]
    if not successes:
        return None
    returns = [
        float(item["metrics"]["total_return"])
        for item in successes
        if item["metrics"].get("total_return") is not None
    ]
    sharpes = [
        float(item["metrics"]["sharpe_ratio"])
        for item in successes
        if item["metrics"].get("sharpe_ratio") is not None
    ]
    aggregate: dict[str, Any] = {"count": len(successes)}
    if returns:
        aggregate["avg_total_return"] = statistics.fmean(returns)
        aggregate["median_total_return"] = statistics.median(returns)
        aggregate["win_rate"] = sum(1 for value in returns if value > 0) / len(returns)
    if sharpes:
        aggregate["avg_sharpe_ratio"] = statistics.fmean(sharpes)
    return aggregate


async def run_screener_backtests(
    screening_service: Any,
    backtest_service: Any,
    *,
    screen: str = "bullish",
    strategy: str = "sma_cross",
    strategy_params: dict[str, Any] | None = None,
    filters: dict[str, Any] | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    max_symbols: int = 20,
) -> dict[str, Any]:
    """Backtest `strategy` over the screening universe selected by `screen`.

    Returns ``{"status", "universe", "results", "aggregate", "warnings",
    "truncated"}``. Universe assembly honours `max_symbols` defensively even
    when the screening service ignores `limit`; per-symbol failures are
    isolated into per-entry error dicts.
    """
    if screen == "bullish":
        universe = list(await screening_service.get_bullish(limit=max_symbols))
    elif screen == "bearish":
        universe = list(await screening_service.get_bearish(limit=max_symbols))
    elif screen == "custom":
        criteria = ScreeningCriteria(**(filters or {}))
        universe = list(await screening_service.get_by_criteria(criteria, limit=max_symbols))
    else:
        return {
            "status": "error",
            "error": f"unknown screen {screen!r}; expected one of: bullish, bearish, custom",
        }

    param_error = _validate_strategy_params(strategy, strategy_params)
    if param_error is not None:
        return {"status": "error", "error": param_error}

    truncated = len(universe) > max_symbols
    if truncated:
        universe = universe[:max_symbols]

    warnings = _stale_snapshot_warnings(universe, start_date)
    if not universe:
        warnings.append(
            f"screening returned no results for screen={screen!r}; "
            "try relaxing filters or choosing another screen"
        )
        return {
            "status": "success",
            "universe": [],
            "results": [],
            "aggregate": None,
            "warnings": warnings,
            "truncated": False,
        }

    symbols = [getattr(item, "symbol", None) or str(item) for item in universe]
    results: list[dict[str, Any]] = []
    for symbol in symbols:
        try:
            backtest = await backtest_service.run_backtest(
                symbol,
                strategy=strategy,
                start_date=start_date,
                end_date=end_date,
                **(strategy_params or {}),
            )
        except Exception as exc:  # failure isolation: one symbol must not abort the batch
            results.append({"symbol": symbol, "status": "error", "error": str(exc)})
            continue
        metrics = getattr(backtest, "metrics", None)
        results.append(
            {
                "symbol": symbol,
                "status": "success",
                "metrics": {key: _metric(metrics, key) for key in _METRIC_KEYS},
            }
        )

    return {
        "status": "success",
        "universe": symbols,
        "results": results,
        "aggregate": _aggregate(results),
        "warnings": warnings,
        "truncated": truncated,
    }
