---
id: bawan.macro.normalize.clean-dim
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Normalize dimension labels
sources:
  - path: bawan-mcp/bawan/macro/normalize.py
    startLine: 110
    endLine: 114
    digest: sha256:b01cfe3c13794ff92579877755212632332af6b654c58ab49fdf8b769cc5f3c1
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

Returns the stripped dimension label, or None when the input is a missing marker (stored downstream as empty string).