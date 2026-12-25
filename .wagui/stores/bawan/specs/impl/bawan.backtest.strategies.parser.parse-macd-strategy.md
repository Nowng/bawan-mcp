---
id: bawan.backtest.strategies.parser.parse-macd-strategy
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.8
title: Parse MACD parameters from description
sources:
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 131
    endLine: 144
    digest: sha256:6bb1fd51e685302de24eab9a0dd2cb9125ab4d87c070a235d753244ecff4f667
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

When the description contains at least three integers, overrides the macd template parameters with fast_period, slow_period, and signal_period in that order; otherwise the template defaults are returned as the macd strategy configuration.