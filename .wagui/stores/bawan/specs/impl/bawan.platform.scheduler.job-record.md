---
id: bawan.platform.scheduler.job-record
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Record full state of one scheduled job
sources:
  - path: bawan-mcp/bawan/platform/scheduler.py
    startLine: 51
    endLine: 62
    digest: sha256:907e8576a83156ece511b3d8b7c72ddb41a038a9c22e840220fc4f795fa01773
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

Holds the complete in-memory state of one scheduled job: name, task, cron, args, function, status, last run, last error, and run count.