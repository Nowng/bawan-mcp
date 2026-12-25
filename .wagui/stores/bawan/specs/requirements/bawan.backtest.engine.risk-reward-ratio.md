---
id: bawan.backtest.engine.risk-reward-ratio
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Compute risk-reward ratio
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 187
    endLine: 211
    digest: sha256:c200800e313bf69d284a12977b15ee50ebfae9a1db877377dc39310afd567247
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

WHEN extracting metrics, THE BACKTEST ENGINE SHALL compute the risk-reward ratio as average winning PnL divided by average losing PnL, returning 0.0 when there are no trades or either average is zero or non-finite.