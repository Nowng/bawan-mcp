---
id: bawan.backtest.strategies.parser.parse-bollinger-strategy
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.8
title: Parse Bollinger Bands parameters from description
sources:
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 181
    endLine: 198
    digest: sha256:6f10336d33ec7e131ab4012b09a75960dad8dbb2978652b9cfc20188fb527d62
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

Scans the numeric values in the description: integer values in 5-50 override the bollinger period parameter and values in 1.0-4.0 override std_dev; unmatched values are ignored and template defaults otherwise apply.