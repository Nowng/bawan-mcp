---
id: bawan.macro.sync.sync-payloads
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Parse and store fetched payloads per source
sources:
  - path: bawan-mcp/bawan/macro/sync.py
    startLine: 135
    endLine: 176
    digest: sha256:7323be3627809c7e6d87ea282cc0d2288c5bc32337eea20cd8b7cb2dee1ec49e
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

WHEN a batch of fetched payloads is synced, THE MACRO SYNC SHALL decode, parse, and store each payload according to its source while keeping the raw payload for later re-parsing, and isolate CBC datasets so one bad dataset is recorded in the errors list without aborting the others, and RETURN the total row count with collected errors.