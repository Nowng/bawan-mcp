---
id: bawan.backtest.types.combined-backtest-result
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Define combined backtest result payload
sources:
  - path: bawan-mcp/bawan/backtest/types.py
    startLine: 351
    endLine: 370
    digest: sha256:e619e4589c70ef13188e3e5c5de6df69ff0257d82c5a2d4b051c92798423536b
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

Pydantic payload for engine.run_combined_backtest: every statistic (total_return, sharpe_ratio, max_drawdown, equity and drawdown curves) derives from the joint combined equity curve rather than per-symbol averages, with per_symbol_trades counting trades per vectorbt Column (symbol).