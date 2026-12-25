---
id: bawan.backtest.types.combined-portfolio-backtest-metrics
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Define combined portfolio metrics payload
sources:
  - path: bawan-mcp/bawan/backtest/types.py
    startLine: 373
    endLine: 384
    digest: sha256:47e115c9db01065fb31f383655488a05f7ca5f0220854ca0617d51b96744ff4d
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

Pydantic payload for backtest_portfolio(mode="combined") aggregates; unlike the independent mode's per-symbol averages, every value derives from the single combined equity curve produced by engine.run_combined_backtest.