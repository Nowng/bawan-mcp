---
id: bawan.platform.scheduler.list-jobs
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: List all job dicts
sources:
  - path: bawan-mcp/bawan/platform/scheduler.py
    startLine: 144
    endLine: 146
    digest: sha256:b6748553597e69c7488007f42d3bdb72a5250fb59b842416b60dd0d2a6cd0b7c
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

Returns a dict for every registered job in insertion order.