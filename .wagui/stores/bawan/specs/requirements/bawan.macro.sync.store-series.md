---
id: bawan.macro.sync.store-series
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Store parsed series as indicator and observation rows
sources:
  - path: bawan-mcp/bawan/macro/sync.py
    startLine: 110
    endLine: 130
    digest: sha256:8abf1820c39f268abf1bf2dab5cbfefb1e8d39e783805eacc51aae304f479ea4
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

WHEN parsed series are persisted, THE MACRO SYNC SHALL upsert each indicator with its observation date range, insert every observation with raw and parsed value, and RETURN the observation row count; an unparseable value raises ParseError unless lenient mode is enabled, in which case it is stored as null.