---
id: bawan.macro.analytics.yoy
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Compute the latest year-over-year change
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 83
    endLine: 87
    digest: sha256:be28d569d9e4974f0a372e0d0011918f524106a7969ab94fbfb523caf60f6cda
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

Computes the latest value's percentage change against the same month one year earlier, returning None when the series has fewer than two points.