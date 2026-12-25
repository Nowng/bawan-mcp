---
id: bawan.backtest.engine.recovery-factor
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Compute recovery factor
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 165
    endLine: 184
    digest: sha256:a2a945fc568c7d04887acb266e9506c0abac2153b84ae7cbcbdc5898a0d5fbbb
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

WHEN extracting metrics, THE BACKTEST ENGINE SHALL compute the recovery factor as total return divided by the absolute maximum drawdown, returning 0.0 when either input is missing, zero, or non-finite.