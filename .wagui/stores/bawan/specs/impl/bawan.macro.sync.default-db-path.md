---
id: bawan.macro.sync.default-db-path
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Resolve the macro cache DB location
sources:
  - path: bawan-mcp/bawan/macro/sync.py
    startLine: 41
    endLine: 50
    digest: sha256:f3b1273f86d65d879137590d2ca1fe4a48125ad3d47559b96a6378498e290f15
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

Resolves the macro cache database location: the BAWAN_MACRO_DB environment variable when set, otherwise macro.db under the bawan-mcp root (twei deviation D2 replaces twei's hardcoded repo-root twei.db).