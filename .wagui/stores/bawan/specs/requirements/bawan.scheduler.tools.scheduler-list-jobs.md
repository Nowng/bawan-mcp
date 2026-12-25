---
id: bawan.scheduler.tools.scheduler-list-jobs
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: List all scheduled jobs
sources:
  - path: bawan-mcp/bawan/scheduler/tools.py
    startLine: 77
    endLine: 88
    digest: sha256:4602d37a62925cc9539cc4b937efedd8324ac242f82abeb7bb9de4683b90d390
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

WHEN a caller lists scheduled jobs, THE SCHEDULER MCP TOOLS SHALL return every job with its status, last-run, and last-error fields plus a count, converting any failure into an error-status dict.