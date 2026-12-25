---
id: bawan.backtest.tools
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Backtest Tools
sources:
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 214
    endLine: 237
    digest: sha256:ef18c67575ac50c1827241de712f4d6a81c1a733c2c2482bcb8a6990fc95be29
    certainty: static
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 170
    endLine: 211
    digest: sha256:d3c9f99b4975a8bcf302dde6055d4911631976463f4700818beca1d5631b2d94
    certainty: static
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 170
    endLine: 211
    digest: sha256:d3c9f99b4975a8bcf302dde6055d4911631976463f4700818beca1d5631b2d94
    certainty: static
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 118
    endLine: 167
    digest: sha256:faa919ff28d78044630e6f75947d1972b0a41d68873401c164d544325594f00e
    certainty: static
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 74
    endLine: 115
    digest: sha256:3141155f9292bd1e490d7b42aeda46b4e1c2c213e53f361b0df1057ba9fc9de0
    certainty: static
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 240
    endLine: 261
    digest: sha256:161c408bb8d3b929ae9b34b11345855f3484302fa552d1836ad13078a537d220
    certainty: static
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 74
    endLine: 115
    digest: sha256:3141155f9292bd1e490d7b42aeda46b4e1c2c213e53f361b0df1057ba9fc9de0
    certainty: static
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 118
    endLine: 167
    digest: sha256:faa919ff28d78044630e6f75947d1972b0a41d68873401c164d544325594f00e
    certainty: static
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 292
    endLine: 306
    digest: sha256:58c74f30f64dc8bbeda75e451838f30c2f41f27f2df52ac2cf5f9659b02a5c59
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
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller backtests a portfolio, THE BACKTESTING MCP SERVER SHALL backtest one strategy independently across each requested symbol and RETURN aggregated portfolio-level metrics, where total_return and average_sharpe are per-symbol averages and max_drawdown is the worst constituent drawdown rather than a joint-portfolio calculation; WHEN a caller requests a strategy comparison for a symbol, THE BACKTESTING MCP SERVER SHALL backtest the given (or default) set of strategies over the same history through the service and RETURN their ranking or an error status; WHEN a caller lists available strategies, THE BACKTESTING MCP SERVER SHALL RETURN every available rule-based strategy template with its default parameters, or an error status; WHEN a caller requests a Monte Carlo simulation for a symbol and strategy, THE BACKTESTING MCP SERVER SHALL bootstrap-resample the backtest's trades (default 1000 simulations) through the service and RETURN the estimated return/drawdown distribution or an error status; WHEN a caller requests parameter optimization for a supported strategy (sma_cross, rsi, macd, bollinger, or momentum), THE BACKTESTING MCP SERVER SHALL grid-search the strategy's parameters through the service at the chosen optimization metric and level, ranked down to the top N, and RETURN the result or an error status; WHEN a caller submits a natural-language strategy description, THE BACKTESTING MCP SERVER SHALL parse it into a strategy type and parameters using the configured BYOK LLM when available and degrading to zero-dependency keyword parsing otherwise, then RETURN the validated strategy config with the parsing method, or a defaults message when parsing is incomplete; WHEN a caller requests a single-strategy backtest for a symbol with date range, initial capital, and strategy parameters, THE BACKTESTING MCP SERVER SHALL run the backtest through the backtesting service and RETURN the metrics, trades, and analysis as a success payload, or an error status carrying the exception message when the run fails; WHEN a caller requests walk-forward analysis for a symbol and strategy, THE BACKTESTING MCP SERVER SHALL roll the strategy forward through repeated optimize/test windows (default 252-bar window, 63-bar step) via the service and RETURN the robustness results or an error status; WHEN the backtesting domain registers against an MCP server, THE BACKTESTING MODULE SHALL register all 12 backtesting tools with read-only annotations when the [backtesting] extra (vectorbt) is installed, or register zero tools with a single warning log when it is missing, and never raise either way.

Derives from maverick.backtesting.tools.backtesting-backtest-portfolio, maverick.backtesting.tools.backtesting-compare-strategies, maverick.backtesting.tools.backtesting-list-strategies, maverick.backtesting.tools.backtesting-monte-carlo-simulation, maverick.backtesting.tools.backtesting-optimize-strategy, maverick.backtesting.tools.backtesting-parse-strategy, maverick.backtesting.tools.backtesting-run-backtest, maverick.backtesting.tools.backtesting-walk-forward-analysis, maverick.backtesting.tools.register