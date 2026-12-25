---
id: bawan.platform.scheduler.execute
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Execute a task and absorb exceptions
sources:
  - path: bawan-mcp/bawan/platform/scheduler.py
    startLine: 161
    endLine: 177
    digest: sha256:8b4934456f87c1ec81cc5f82954d0b9a0f2b03d39331e7bdf55346635e411ba2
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

WHEN a job's task runs, THE SCHEDULER SERVICE SHALL record success or absorb the exception into the job's last_error so scheduling continues, and return a status dict carrying the result or the error.