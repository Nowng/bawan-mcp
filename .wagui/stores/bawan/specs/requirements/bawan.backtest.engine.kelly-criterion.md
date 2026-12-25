---
id: bawan.backtest.engine.kelly-criterion
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Compute clamped Kelly criterion
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 138
    endLine: 162
    digest: sha256:0a4e6c8170414f8606971b93b28766cb7865f80fc0df7d6266f5a26b94450eaf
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

WHEN extracting metrics, THE BACKTEST ENGINE SHALL compute the Kelly criterion from the win rate and average winning/losing returns, clamp it to the range -1.0 to 0.25, and return 0.0 whenever there are no trades or the inputs are missing or degenerate.