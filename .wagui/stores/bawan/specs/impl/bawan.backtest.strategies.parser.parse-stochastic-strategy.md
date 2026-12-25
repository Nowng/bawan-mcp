---
id: bawan.backtest.strategies.parser.parse-stochastic-strategy
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.8
title: Parse stochastic cross parameters from description
sources:
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 165
    endLine: 179
    digest: sha256:c5e5e011bea4c5900603869202927a6cbd66cc3eb94674404fef354849772be9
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

Extracts integers from the description: with two or more the first becomes k_window and the second d_window; with exactly one number only k_window is overridden; otherwise the stochastic_cross template defaults apply.