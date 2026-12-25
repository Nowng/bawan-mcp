---
id: bawan.backtest.strategies.parser.parse-sma-strategy
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.8
title: Parse SMA crossover parameters from description
sources:
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 90
    endLine: 105
    digest: sha256:3c0def13eae7b98ab09f92406143e6b97d7c08ad5eaaaae877181bad0aa44178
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

Extracts all integers from the description and overrides the sma_cross template parameters: with two or more numbers the first becomes fast_period and the second slow_period; with exactly one number only fast_period is overridden; otherwise the template defaults are returned as the sma_cross strategy configuration.