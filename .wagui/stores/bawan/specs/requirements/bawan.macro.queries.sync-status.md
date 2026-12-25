---
id: bawan.macro.queries.sync-status
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Report sync status and store counts
sources:
  - path: bawan-mcp/bawan/macro/queries.py
    startLine: 115
    endLine: 137
    digest: sha256:a01d6360b22b225c9475624d4144e0d35ecff1dfa0c689539ca52384e37f1ac5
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

WHEN sync status is requested, THE MACRO QUERY LAYER SHALL return the latest sync_log entry per source, the sync.last_ok bookkeeping values from the meta table, and row counts for the indicator, obs, and raw_store tables.