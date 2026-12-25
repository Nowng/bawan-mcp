---
id: bawan.macro.analytics.block
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Wrap a valuation series in a block
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 516
    endLine: 520
    digest: sha256:0caac3b4b6d9d0259ddd409c3f02cd4452dcc07006a4134c2945789b2d3cf750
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

Wraps a valuation series in a {label, date, value} block carrying any extra keyword fields, returning None when the series is empty.