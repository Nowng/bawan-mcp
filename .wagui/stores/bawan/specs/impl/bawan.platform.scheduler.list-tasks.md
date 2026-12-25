---
id: bawan.platform.scheduler.list-tasks
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: List whitelist task names
sources:
  - path: bawan-mcp/bawan/platform/scheduler.py
    startLine: 90
    endLine: 92
    digest: sha256:8424881477ccb3ba98c7a7f3eab5a859868292afbe4b4d6cd2f392e3accc2838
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

Returns the sorted names of the tasks currently on the whitelist.