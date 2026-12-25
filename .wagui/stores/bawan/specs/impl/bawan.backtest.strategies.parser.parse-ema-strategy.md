---
id: bawan.backtest.strategies.parser.parse-ema-strategy
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.8
title: Parse EMA crossover parameters from description
sources:
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 222
    endLine: 236
    digest: sha256:77723c1c80d8fde3eff94b0787d40fb043810621d3d8ae59b5f1b51c1489d3e2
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

Extracts integers from the description: with two or more the first becomes fast_period and the second slow_period; with exactly one number only fast_period is overridden; otherwise the ema_cross template defaults apply.