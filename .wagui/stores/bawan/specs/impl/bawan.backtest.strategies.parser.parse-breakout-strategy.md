---
id: bawan.backtest.strategies.parser.parse-breakout-strategy
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.8
title: Parse breakout parameters from description
sources:
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 238
    endLine: 252
    digest: sha256:8f443c2ae302fcf85a05ec398bf4268c1043adc8d24345b5cdddab0d5d16fdbd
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

Extracts integers from the description: with two or more the first becomes lookback and the second exit_lookback; with exactly one number only lookback is overridden; otherwise the breakout template defaults apply.