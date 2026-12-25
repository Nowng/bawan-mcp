---
id: bawan.macro.db.upsert-indicator
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Upsert an indicator catalogue row
sources:
  - path: bawan-mcp/bawan/macro/db.py
    startLine: 101
    endLine: 142
    digest: sha256:6d64595a8f87b5a4bc2e3d3b3faa0717bf28fdecc6f517c5cc2f8b1a671debf3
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

WHEN a caller registers an indicator for a source and code, THE MACRO DATABASE SHALL insert it or update the existing row's name, unit, frequency, dimensions, and date range, and return the indicator's id.