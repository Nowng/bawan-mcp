---
id: bawan.backtest.strategies.parser.parse-rsi-strategy
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.8
title: Parse RSI parameters from description
sources:
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 107
    endLine: 129
    digest: sha256:f845da9f0c62e9772f5943af6e83eb5ff460962e891dc8ef07ad72e2501e5b3c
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

Scans the numbers in the description and assigns them to rsi template parameters: the first value in 5-30 sets period (only if not already set), values in 15-35 set oversold, and values in 65-85 set overbought; unmatched numbers are ignored and template defaults otherwise apply.