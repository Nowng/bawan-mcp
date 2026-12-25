---
id: bawan.backtest.reporting.as-series
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Coerce dict curves to float Series
sources:
  - path: bawan-mcp/bawan/backtest/reporting.py
    startLine: 97
    endLine: 101
    digest: sha256:275baedf16d0b6ec6d2a1c916badb64b2c407388624ccc382df81e2ec36287d6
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

Converts a dict curve into a float Series; a Series passes through cast to float.