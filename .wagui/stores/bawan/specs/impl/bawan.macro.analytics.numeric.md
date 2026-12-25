---
id: bawan.macro.analytics.numeric
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Extract numeric (date, value) pairs
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 38
    endLine: 40
    digest: sha256:9fab2c10de42296e6111d2ca0938943d0009feec2d104858b6ab631c4511ab6e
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

Returns the (date, value) pairs of an observation list with non-null values cast to float, in date-ascending order.