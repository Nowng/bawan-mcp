---
id: bawan.backtest-service.run-backtest
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Run a single-symbol strategy backtest
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 162
    endLine: 209
    digest: sha256:47f067806554766fcba11ea75081dfba216d968f68e5345cb6de194603b639bf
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

WHEN run_backtest is called for a symbol and strategy, THE BACKTESTING SERVICE SHALL resolve the date range with a 365-day default lookback, merge the caller's parameter overrides into the strategy defaults, run the backtest, and return the result enriched with analysis.