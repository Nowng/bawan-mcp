---
id: bawan.scheduler.tools.scheduler-remove-job
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Remove a scheduled job by name
sources:
  - path: bawan-mcp/bawan/scheduler/tools.py
    startLine: 91
    endLine: 105
    digest: sha256:3bb2a98f839d3dbeaf46bde55c7caf32bbd122f4644580ec40d8bdda25d1ea57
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

WHEN a caller removes a scheduled job by name, THE SCHEDULER MCP TOOLS SHALL delete it through the scheduler service and return the removal result, or an error-status dict when the job does not exist or removal fails.