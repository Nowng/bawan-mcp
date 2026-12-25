---
id: bawan.macro.analytics.tail
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Format the trailing n points
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 336
    endLine: 337
    digest: sha256:a3e9d70c4c8d44127cadb6a8abcc887bba82967db4a4abe203248a1dfba66a13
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

Returns the last n points of a series (default 24) as {date, value} records with values rounded to 3 decimals.