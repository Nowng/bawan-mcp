---
id: bawan.platform.scheduler.is-available
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Probe APScheduler availability
sources:
  - path: bawan-mcp/bawan/platform/scheduler.py
    startLine: 37
    endLine: 42
    digest: sha256:0549218b1913c5339dd3de4d784d2118d78dfc1ee103e4dce0813e16d073d6ce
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

Returns whether the APScheduler package can be imported, probed with find_spec without actually importing it.