---
id: bawan.macro.analytics.asof
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Derive the as-of date from legs
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 118
    endLine: 120
    digest: sha256:8dc7638b223a62467ec15d24a3d906a00ea5097504c704060b567c889a78daa1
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

Returns the maximum observation date across all given legs, or None when no leg carries a date; feeds the result envelope's as_of field.