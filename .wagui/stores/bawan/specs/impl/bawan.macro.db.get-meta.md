---
id: bawan.macro.db.get-meta
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Read a metadata value
sources:
  - path: bawan-mcp/bawan/macro/db.py
    startLine: 190
    endLine: 192
    digest: sha256:799e8cc9e7e434b50d14065d8fd4cb9fb5b1d1f5fec18687fe13093322b07b13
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

Returns the stored value for the given meta key, or None when the key is absent.