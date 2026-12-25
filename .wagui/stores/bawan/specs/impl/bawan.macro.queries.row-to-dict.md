---
id: bawan.macro.queries.row-to-dict
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Convert indicator row to dictionary
sources:
  - path: bawan-mcp/bawan/macro/queries.py
    startLine: 16
    endLine: 20
    digest: sha256:e195ac543e7362c0917f631172e155411f2730a93b7d672ffb35dd7d82b63a88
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

Returns a sqlite3 indicator row as a dictionary, parsing the dims_json column into a dims key when with_dims is set.