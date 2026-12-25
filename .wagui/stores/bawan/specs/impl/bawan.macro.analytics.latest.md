---
id: bawan.macro.analytics.latest
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Return the latest observation
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 43
    endLine: 47
    digest: sha256:f175416a05a0fc059e9e6f1f7ec99a38720a4b0e2ece51ba06f6db9229731faf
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

Returns the final (date, value) pair of a series as a {date, value} dict, or None when the series is empty.