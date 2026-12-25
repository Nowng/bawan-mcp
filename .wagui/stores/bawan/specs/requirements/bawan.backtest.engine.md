---
id: bawan.backtest.engine
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Backtest Engine
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 233
    endLine: 272
    digest: sha256:02a0eaa305e3eab8eda31c5bc0324eb0ea187870b0a1e04f2f50a3a7cfe186e6
    certainty: static
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 275
    endLine: 300
    digest: sha256:369ac34c6886a305424ba40eeea3a5db16c6841deefc1957c897badd19bf9741
    certainty: static
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 137
    endLine: 161
    digest: sha256:d108006b3ec98666cfdc8a68d1f593a3b2927101ee0049a5e932da51985baaef
    certainty: static
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 371
    endLine: 487
    digest: sha256:e947fdfb8c68956690e07f8dc5e9a82e9fd207387d866e928bf019d9dd87901b
    certainty: static
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 213
    endLine: 222
    digest: sha256:db16ffaeb53d520206a0f752c808e316b0c87d154f7e8b080fee27886b2511c4
    certainty: static
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 164
    endLine: 183
    digest: sha256:8a896100ba43e878c3b25ac533be892a5f0b20a0b102e6bd639fd879b9a66bab
    certainty: static
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 186
    endLine: 210
    digest: sha256:e15d7761c30f302f178497cd53c49d7799fc99d4731576b0f38f41a7391b0bdb
    certainty: static
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 303
    endLine: 359
    digest: sha256:3c7dcbf8d112b6192c11ffd204aba2aaea63a378a5d21192906d727434acaee8
    certainty: static
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 97
    endLine: 114
    digest: sha256:ace66252a8a6e10572070ed35a0195cef9ab3c241b4f652de546afe611816254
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

WHEN a portfolio's metrics are extracted, THE ENGINE SHALL build a BacktestMetrics with total and annualized return, Sharpe, Sortino, and Calmar ratios, maximum drawdown, win rate, Decimal profit factor with status, expectancy, trade counts, average win and loss, best and worst trade, average duration in days, Kelly criterion, recovery factor, and risk-reward ratio, collapsing every scalar through the safe-float default; WHEN trades are extracted, THE ENGINE SHALL return an empty list for a portfolio with no trades, and otherwise build one TradeRecord per readable trade row via model_validate with entry and exit dates and prices, size, P&L, return, and duration, supplying return as a dict key because the field's alias is the reserved word 'return'; WHEN the Kelly criterion is computed, THE ENGINE SHALL return 0.0 when the portfolio has no trades, no valid win rate, or degenerate or non-finite win and loss averages, and otherwise RETURN win rate times average win minus one minus win rate times average loss, over average win, clamped to the -100% to 25% range; WHEN the parameter grid is optimized, THE ENGINE SHALL validate the frame and optimization metric, raise ValueError when the grid produces no combinations, evaluate signal_fn at every combination in chunks sized by the settings when the combination count exceeds the chunk threshold, skip combinations whose simulation raises, and RETURN the top-N rows ranked best-first with best parameters and metric value, combinations tested and valid counts, ranking profit-factor results so no-losses status outranks finite, which outranks other statuses; WHEN the profit factor is computed, THE ENGINE SHALL return (None, 'no_trades') with no trades, (None, 'no_losses') when only profits exist, (None, 'no_realized_pnl') when there is neither profit nor loss, and otherwise the sum of positive trade P&L over the negated sum of negative P&L with status 'finite', using Decimal arithmetic over vectorbt's trade set including open marked-to-market P&L; WHEN the recovery factor is computed, THE ENGINE SHALL return total return divided by the absolute maximum drawdown, or 0.0 when either value is missing, zero, or NaN, or when the result is not finite; WHEN the risk-reward ratio is computed, THE ENGINE SHALL return 0.0 when there are no trades or degenerate or non-finite win and loss averages, and otherwise RETURN the absolute average winning P&L divided by the absolute average losing P&L; WHEN a backtest is run over a frame with entry and exit signals, THE ENGINE SHALL validate the frame and require the signals to match the frame length, simulate a daily vectorbt portfolio using the settings' initial capital, fees, and slippage, and RETURN a full-fidelity BacktestResult with extracted metrics and trades, equity curve and drawdown series, dates taken from the frame index, and the symbol, strategy, and parameters metadata; WHEN a frame is validated for backtesting or optimization, THE ENGINE SHALL reject None or empty frames, frames with fewer than the minimum row count, and frames lacking a close or Close column, and RETURN the close price Series once the frame passes.

Derives from maverick.backtesting.engine.extract-metrics, maverick.backtesting.engine.extract-trades, maverick.backtesting.engine.kelly-criterion, maverick.backtesting.engine.optimize-parameters, maverick.backtesting.engine.profit-factor, maverick.backtesting.engine.recovery-factor, maverick.backtesting.engine.risk-reward-ratio, maverick.backtesting.engine.run-backtest, maverick.backtesting.engine.validate-frame