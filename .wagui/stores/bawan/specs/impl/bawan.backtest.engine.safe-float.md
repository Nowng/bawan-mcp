---
id: bawan.backtest.engine.safe-float
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Collapse failing metric values to default
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 125
    endLine: 135
    digest: sha256:ac2b7d46781781872503d6c0f7aebed9b0b0283b1012f49010b15af4cdbd4936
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

Invokes the metric callable and returns its value as float, collapsing any exception, None, NaN, or infinity to the default instead of propagating it.