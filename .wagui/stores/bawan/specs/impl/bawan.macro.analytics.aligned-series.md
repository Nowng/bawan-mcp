---
id: bawan.macro.analytics.aligned-series
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Align two series on common dates
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 778
    endLine: 781
    digest: sha256:cc83a83cf05392fdec13fd6c7062df70b69ec6270eb365a5698a592e615ff210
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

Aligns two (date, value) series on their common dates, applying the supplied combine function to each pair.