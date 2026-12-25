---
id: bawan.scheduler.tools.scheduler-run-now
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Run a scheduled job's task immediately
sources:
  - path: bawan-mcp/bawan/scheduler/tools.py
    startLine: 108
    endLine: 124
    digest: sha256:3af19e68f6ec15fc570dfe24b32c0d2bc930300f66dd7ab60757896c7e4afb31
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

WHEN a caller runs a job immediately, THE SCHEDULER MCP TOOLS SHALL execute the job's task synchronously outside the schedule and map the outcome to a success payload carrying the task result, or an error-status dict when the task fails or the job is missing.