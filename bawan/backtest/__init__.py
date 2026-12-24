"""Public API of the backtesting domain, gated behind the optional
`[backtesting]` extra (vectorbt and scikit-learn, which bring in numba and
scipy).

**The base-install contract.** `import maverick.backtesting` must always
succeed, with no extra installed, and never print a traceback -- mirroring
`tools.py`'s own availability guard (`tools_support.backtesting_extra_available`,
re-exported here as `backtesting_extra_available`). Two tiers of names live
on this package:

- **Always available** (imported eagerly below): `types.py`'s payload
  models, `config.py`'s settings accessor, `strategies.base.Strategy`, the
  12-entry rule-based `strategies.templates` catalog, the pure
  `analysis.py`/`optimization.py` functions, and `tools.configure`/
  `tools.register` -- none of these modules import vectorbt or scikit-learn,
  directly or transitively.
- **Extra-only** (resolved lazily via module `__getattr__`, PEP 562):
  `BacktestingService`, `engine.run_backtest`/`optimize_parameters`,
  `strategies.signals.generate_signals`, and 5 of the 8 ML strategy classes
  in `strategies.ml` (`AdaptiveStrategy`, `FeatureExtractor`, `MLPredictor`,
  `RegimeAwareStrategy`, `StrategyEnsemble` -- the five `strategies/ml/__init__.py`
  itself re-exports; the remaining three, `HybridAdaptiveStrategy`,
  `MarketRegimeDetector`, `OnlineLearningStrategy`, are reachable only via
  their own submodules). Accessing one of these attributes without the
  extra installed raises a clear `ImportError` naming the extra, rather
  than either succeeding silently or surfacing vectorbt's own confusing
  import trace.

Honest strategy count for docs and callers: 12 rule-based templates
(`STRATEGY_TEMPLATES`) + 8 ML strategy classes -- not "23" or "35+" (see
`docs/api/backtesting.md`).
"""
# P3a port: verbatim from maverick-mcp/maverick/backtesting/__init__.py
# (spec node bawan.p3.backtest-tools).
# Import adaptations per bawan/p3a-porting-contract.md §1; all other lines identical.

from __future__ import annotations

import importlib
from typing import TYPE_CHECKING, Any

from bawan.backtest.analysis import (
    analyze,
    compare_strategies,
    monte_carlo_simulation,
)
from bawan.backtest.config import (
    BacktestingSettings,
    get_backtesting_settings,
    reset_backtesting_settings,
)
from bawan.backtest.optimization import generate_param_grid
from bawan.backtest.strategies.base import Strategy
from bawan.backtest.strategies.templates import (
    STRATEGY_TEMPLATES,
    get_strategy_info,
    get_strategy_template,
    list_available_strategies,
)
from bawan.backtest.tools import configure, register
from bawan.backtest.tools_support import backtesting_extra_available
from bawan.backtest.types import (
    BacktestAnalysis,
    BacktestMetrics,
    BacktestResult,
    EnsembleBacktestResult,
    EnsembleIndividualResult,
    EnsembleMemberResult,
    EnsembleSummary,
    MarketRegimeAnalysis,
    MLBacktestResult,
    MLTrainingResult,
    MonteCarloResult,
    OptimizationResult,
    OptimizationResultRow,
    PortfolioBacktestFailure,
    PortfolioBacktestMetrics,
    PortfolioBacktestResult,
    RegimeHistoryEntry,
    RiskAssessment,
    RunBacktestResult,
    SimpleBacktestMetrics,
    StrategyCatalog,
    StrategyCatalogEntry,
    StrategyComparisonFailure,
    StrategyComparisonResult,
    StrategyComparisonRow,
    TradeQuality,
    TradeRecord,
    WalkForwardPeriodResult,
    WalkForwardResult,
)

if TYPE_CHECKING:
    # Extra-only members -- resolved lazily by __getattr__ below at runtime so
    # importing this package never touches vectorbt/scikit-learn.
    from bawan.backtest.engine import optimize_parameters, run_backtest
    from bawan.backtest.service import BacktestingService
    from bawan.backtest.strategies.ml import (
        AdaptiveStrategy,
        FeatureExtractor,
        MLPredictor,
        RegimeAwareStrategy,
        StrategyEnsemble,
    )
    from bawan.backtest.strategies.signals import generate_signals
    from bawan.platform.api_client import TWSEAPIClient
    from bawan.platform.registry import ToolRegistrar

_LAZY_EXPORTS: dict[str, tuple[str, str]] = {
    "BacktestingService": ("bawan.backtest.service", "BacktestingService"),
    "run_backtest": ("bawan.backtest.engine", "run_backtest"),
    "optimize_parameters": ("bawan.backtest.engine", "optimize_parameters"),
    "generate_signals": (
        "bawan.backtest.strategies.signals",
        "generate_signals",
    ),
    "AdaptiveStrategy": ("bawan.backtest.strategies.ml", "AdaptiveStrategy"),
    "FeatureExtractor": ("bawan.backtest.strategies.ml", "FeatureExtractor"),
    "MLPredictor": ("bawan.backtest.strategies.ml", "MLPredictor"),
    "RegimeAwareStrategy": (
        "bawan.backtest.strategies.ml",
        "RegimeAwareStrategy",
    ),
    "StrategyEnsemble": ("bawan.backtest.strategies.ml", "StrategyEnsemble"),
}


def __getattr__(name: str) -> Any:
    """PEP 562 lazy resolution for the extra-only names in `_LAZY_EXPORTS`.

    Checks the same availability guard `tools.register` uses before ever
    importing vectorbt/scikit-learn, so a missing extra raises one clear
    `ImportError` here instead of either an opaque upstream import trace or
    (worse) a bare `AttributeError` that looks like a typo.
    """
    target = _LAZY_EXPORTS.get(name)
    if target is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    if not backtesting_extra_available():
        raise ImportError(
            f"maverick.backtesting.{name} requires the '[backtesting]' extra "
            "(vectorbt, scikit-learn, ...). Install with "
            "`uv sync --extra backtesting`."
        )
    module_name, attr_name = target
    module = importlib.import_module(module_name)
    return getattr(module, attr_name)


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(_LAZY_EXPORTS))


__all__ = [
    # types
    "BacktestAnalysis",
    "BacktestMetrics",
    "BacktestResult",
    "EnsembleBacktestResult",
    "EnsembleIndividualResult",
    "EnsembleMemberResult",
    "EnsembleSummary",
    "MarketRegimeAnalysis",
    "MLBacktestResult",
    "MLTrainingResult",
    "MonteCarloResult",
    "OptimizationResult",
    "OptimizationResultRow",
    "PortfolioBacktestFailure",
    "PortfolioBacktestMetrics",
    "PortfolioBacktestResult",
    "RegimeHistoryEntry",
    "RiskAssessment",
    "RunBacktestResult",
    "SimpleBacktestMetrics",
    "StrategyCatalog",
    "StrategyCatalogEntry",
    "StrategyComparisonFailure",
    "StrategyComparisonResult",
    "StrategyComparisonRow",
    "TradeQuality",
    "TradeRecord",
    "WalkForwardPeriodResult",
    "WalkForwardResult",
    # config
    "BacktestingSettings",
    "get_backtesting_settings",
    "reset_backtesting_settings",
    # strategies (base + rule-based templates: always importable)
    "Strategy",
    "STRATEGY_TEMPLATES",
    "get_strategy_info",
    "get_strategy_template",
    "list_available_strategies",
    # pure analysis/optimization functions
    "analyze",
    "compare_strategies",
    "generate_param_grid",
    "monte_carlo_simulation",
    # tool wiring
    "backtesting_extra_available",
    "configure",
    "register",
    # extra-only (lazy)
    "AdaptiveStrategy",
    "BacktestingService",
    "FeatureExtractor",
    "MLPredictor",
    "RegimeAwareStrategy",
    "StrategyEnsemble",
    "generate_signals",
    "optimize_parameters",
    "run_backtest",
]


def register_tools(registrar: ToolRegistrar, client: TWSEAPIClient | None = None) -> None:
    """Registry discovery entry point (bawan convention; maverick wires this in
    server/assembly.py:82-86 — guard, configure, register)."""
    from bawan.backtest import tools
    from bawan.backtest.tools_support import backtesting_extra_available

    if backtesting_extra_available():
        from bawan.backtest import tools as _tools_mod  # noqa: F401  (ensure bridge import side)
        from bawan.backtest.service import BacktestingService
        from bawan.backtest.tools import configure_screening
        from bawan.platform.api_client import TWSEAPIClient
        from bawan.technical.price_adapter import PriceHistoryAdapter

        market_adapter = PriceHistoryAdapter(client or TWSEAPIClient.get_instance())
        tools.configure(
            BacktestingService(
                market_data=market_adapter,
            )
        )
        # P1 roadmap Task 4: the screener bridge tool needs a ScreeningService
        # seam too (mirrors bawan/screening/__init__.py wiring: engine from
        # platform settings, same market-data seam as P3a/P3b).
        from bawan.platform.config import get_platform_settings
        from bawan.platform.db import create_engine_from_settings
        from bawan.screening.service import ScreeningService

        configure_screening(
            ScreeningService(
                create_engine_from_settings(get_platform_settings().database),
                market_data=market_adapter,
            )
        )
    tools.register(registrar)  # never raises: warns + registers zero tools when extra missing
