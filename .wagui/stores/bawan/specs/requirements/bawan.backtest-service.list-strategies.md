---
id: bawan.backtest-service.list-strategies
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: List the strategy catalog with categories
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 326
    endLine: 366
    digest: sha256:643bed8fc68f8c3cd5bab9a2dd7c4461a827ae0f901cd39c254e14f2a44b00a6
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

WHEN list_strategies is called, THE BACKTESTING SERVICE SHALL return the strategy catalog with per-strategy info and trend-following/mean-reversion/momentum category groupings, filtering to the named strategy when given and raising ValueError for unknown names.