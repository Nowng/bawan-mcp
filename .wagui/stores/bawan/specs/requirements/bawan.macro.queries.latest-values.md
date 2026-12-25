---
id: bawan.macro.queries.latest-values
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Fetch latest observation per indicator
sources:
  - path: bawan-mcp/bawan/macro/queries.py
    startLine: 83
    endLine: 112
    digest: sha256:1755fe6fd5693319ee934a8a17bb858fcd54bd20571f8768be4e3b8671efe60b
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

WHEN latest values are requested, THE MACRO QUERY LAYER SHALL return each indicator's most recent observation joined with indicator metadata, optionally restricted to a single source, ordered by source and code up to the row limit (default 50).