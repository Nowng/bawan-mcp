---
id: bawan.backtest.strategies.parser.parse-bbands-strategy
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.8
title: Parse Bollinger breakout parameters from description
sources:
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 146
    endLine: 163
    digest: sha256:4a9b998e9ed31a8c1e38504497a273dc23de6bf024c292c69ab42d6580730390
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

Scans the numeric values in the description: integer values in 5-50 override the bbands_breakout window parameter and values in 0.5-4.0 override alpha; unmatched values are ignored and template defaults otherwise apply.