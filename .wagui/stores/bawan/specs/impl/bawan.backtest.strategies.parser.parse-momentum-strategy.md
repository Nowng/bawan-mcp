---
id: bawan.backtest.strategies.parser.parse-momentum-strategy
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.8
title: Parse momentum parameters from description
sources:
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 200
    endLine: 220
    digest: sha256:bb8588b01dcc445d644481c5a831686463767f3eff0d16de34e7b2ee34b528f4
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

Scans the numeric values in the description: integer values in 5-100 override the momentum lookback, values in 0.001-0.5 override threshold, and a value immediately followed by '%' is treated as a percentage and divided by 100 into threshold; template defaults otherwise apply.