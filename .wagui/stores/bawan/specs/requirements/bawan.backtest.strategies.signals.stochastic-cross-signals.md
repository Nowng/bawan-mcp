---
id: bawan.backtest.strategies.signals.stochastic-cross-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Emit stochastic %K/%D cross signals
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 479
    endLine: 515
    digest: sha256:c65f05fe9167ac71b4e79b990fc3dfbb2c135dfbc48fc7aede5e35ebecf7e027
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
---

WHEN the stochastic_cross strategy is dispatched, THE SIGNAL GENERATOR SHALL reject oversold >= overbought or missing high/low columns with ValueError, inline the %K formula (100 times close minus the rolling minimum low over the rolling range of low and high, rolling windows honoring min_periods) with %D as its d_window moving average (defaults 14 and 3), go long when %K crosses above %D while %K is oversold (default 20), go flat when %K crosses below %D while %K is overbought (default 80), and hold in between.