---
id: bawan.scheduler.tools.scheduler-add-job
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Add a cron job through the scheduler
sources:
  - path: bawan-mcp/bawan/scheduler/tools.py
    startLine: 54
    endLine: 74
    digest: sha256:7b8bfbaa625dca209a2962a9c0f8231646a1f22fd55c9b33cbcf849b31633512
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

WHEN a caller requests adding a cron job, THE SCHEDULER MCP TOOLS SHALL add the job through the scheduler service and return the job descriptor, converting any failure into an error-status dict per the tool contract.