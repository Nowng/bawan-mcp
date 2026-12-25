---
id: bawan.macro.parsers.securities.medians-of
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.8
title: Compute per-column medians of parsed rows
sources:
  - path: bawan-mcp/bawan/macro/parsers/securities.py
    startLine: 125
    endLine: 136
    digest: sha256:645ad8c9c04f49596d222ca009966affcd86f20a9d88a702a8b7acef2c14f4ae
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

Computes the median of the parsed float values per data column (the upper-middle element of the sorted values), returning None for columns with no numeric values.