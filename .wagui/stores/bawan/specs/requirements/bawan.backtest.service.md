---
id: bawan.backtest.service
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Backtest Service
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 343
    endLine: 413
    digest: sha256:933edf9310d168e650ac25425d6f22a5068d182196f122e2d9808d0b4c74852f
    certainty: static
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 274
    endLine: 319
    digest: sha256:c8b6e61ebde425bd75afdfbf0351265d2bf12d9c7126cc584b34d3b73b08963d
    certainty: static
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 114
    endLine: 123
    digest: sha256:48a81ed711e7189eec3b94e43b615a59a4ea3cb9975eb97493ef42ae6f557db7
    certainty: static
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 323
    endLine: 339
    digest: sha256:47f1147422b64fbc3240f0c418fcf85d1b94f264cbd64b5c4216889eb4583080
    certainty: static
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 239
    endLine: 270
    digest: sha256:db814aaac93a6acd174d83f95c031f6be8251b814cf6199a04a69d3f4514a7e1
    certainty: static
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 210
    endLine: 235
    digest: sha256:98eda5ccae0a90449935563bfe7a9ff04f59792387fd8c90f4e1323e6bc9d931
    certainty: static
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 159
    endLine: 206
    digest: sha256:e3366fc5719c017e8ab9b4a8f4d93f23bd51799eecab81d11ead3848f5171bc3
    certainty: static
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 125
    endLine: 155
    digest: sha256:575c3ca9210d20ca5d2a2916e819d589425e1c99d34e34dc66061615c0a1de40
    certainty: static
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 100
    endLine: 112
    digest: sha256:384f089114221a77e9f13ecdfae65efa7099170e62bbd2504703af88c34dd831
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
---

WHEN a backtest_portfolio request arrives, THE BACKTESTING SERVICE SHALL run the same strategy on each symbol with bounded concurrency using initial capital split by position_size, aggregate average total return, average Sharpe, the worst (most negative) constituent max drawdown, and total trades, and RAISE a ValueError only if no symbol could be backtested; WHEN a compare_strategies request arrives, THE BACKTESTING SERVICE SHALL backtest the requested strategies (defaulting to sma_cross, rsi, macd, bollinger, momentum) over the 365-day default range with bounded concurrency, RETURN the comparison with per-strategy failures recorded, and RAISE a ValueError only when no strategy could be backtested at all; WHEN price history is needed for a symbol and date range, THE BACKTESTING SERVICE SHALL fetch it via the injected MarketDataService and lowercase-normalize the column names before any engine or strategy call; IF the fetch returns nothing or an empty frame, THEN IT SHALL raise a ValueError naming the symbol and range; WHEN a list_strategies request arrives, THE BACKTESTING SERVICE SHALL collect template info for every available strategy and RETURN a StrategyCatalog with the per-strategy infos, total count, and fixed trend_following/mean_reversion/momentum category groupings; WHEN a monte_carlo_simulation request arrives, THE BACKTESTING SERVICE SHALL first run the underlying single-symbol backtest over the resolved date range (365-day default) with the configured settings capital, then RETURN the analysis module's simulation results over the realized trades for the requested number of simulations; WHEN an optimize_strategy request arrives, THE BACKTESTING SERVICE SHALL resolve dates with a 730-day default lookback, fetch the price frame, build the parameter grid for the strategy and optimization level, and RETURN the engine's top-N optimization result for the chosen metric; WHEN a run_backtest request arrives for a symbol and strategy, THE BACKTESTING SERVICE SHALL resolve the date range with a 365-day default lookback, merge the supplied strategy parameter overrides into the strategy defaults, run the single-symbol backtest, and RETURN the result enriched with the analysis block, all under the analysis timeout; WHEN a single-symbol, single-strategy backtest is requested, THE BACKTESTING SERVICE SHALL fetch the normalized price frame, fall back to the strategy's default parameters when none are supplied, generate entry/exit signals, and run the pure engine with settings adjusted for the requested initial capital; WHEN any backtesting coroutine is executed, THE BACKTESTING SERVICE SHALL bound it by settings.analysis_timeout_seconds and, IF the timeout elapses, RAISE a ValueError with a clear timeout message instead of propagating the raw TimeoutError.

Derives from maverick.backtesting.service.backtest-portfolio, maverick.backtesting.service.compare-strategies, maverick.backtesting.service.fetch-frame, maverick.backtesting.service.list-strategies, maverick.backtesting.service.monte-carlo-simulation, maverick.backtesting.service.optimize-strategy, maverick.backtesting.service.run-backtest, maverick.backtesting.service.run-single-backtest, maverick.backtesting.service.run