---
id: bawan.macro.db.set-meta
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Store a metadata key-value pair
sources:
  - path: bawan-mcp/bawan/macro/db.py
    startLine: 182
    endLine: 187
    digest: sha256:8631156bf4894b14e35fe37690d64be5e98810d9a8a1ddf38511acac8452811d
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

Inserts the given key into the meta table, or replaces the existing row's value on conflict.