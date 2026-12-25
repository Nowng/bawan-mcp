---
id: bawan.macro.queries.get-indicator
type: requirement
ears: event
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Fetch one indicator by source and code
sources:
  - path: bawan-mcp/bawan/macro/queries.py
    startLine: 48
    endLine: 53
    digest: sha256:84e82860567519e99ca93797742c91a9410550e74421256af391c7695aecff7c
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

WHEN an indicator is requested by source and code, THE MACRO QUERY LAYER SHALL return its row as a dictionary with parsed dimensions, or None when no such indicator exists.