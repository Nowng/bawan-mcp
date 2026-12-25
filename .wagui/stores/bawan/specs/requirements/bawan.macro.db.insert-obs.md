---
id: bawan.macro.db.insert-obs
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Upsert one macro observation
sources:
  - path: bawan-mcp/bawan/macro/db.py
    startLine: 145
    endLine: 164
    digest: sha256:b60bd26ab041b58aa426b27c12f36152f9d2de4d1f74df64e524d8bb8e64dea3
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

WHEN a caller stores an observation for an indicator, date, and dimension tuple, THE MACRO DATABASE SHALL insert it or replace the existing value and raw payload, storing NULL dimensions as empty strings so the uniqueness key works.