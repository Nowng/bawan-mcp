---
id: bawan.backtest.strategies.parser.parse-mean-reversion-strategy
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.8
title: Parse mean reversion parameters from description
sources:
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 254
    endLine: 272
    digest: sha256:92c8bebe45ae10adf321fd99596f5680c67850a523f804543e9aa4f4b436c1ab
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

Scans the numeric values in the description: integer values in 5-100 override ma_period, and values in 0.001-0.2 become entry_threshold or exit_threshold depending on whether the description mentions entry or exit; template defaults otherwise apply.