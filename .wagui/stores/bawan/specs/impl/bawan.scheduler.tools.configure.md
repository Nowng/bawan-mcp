---
id: bawan.scheduler.tools.configure
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Wire the module-level scheduler service
sources:
  - path: bawan-mcp/bawan/scheduler/tools.py
    startLine: 42
    endLine: 45
    digest: sha256:738735aed8c20800a80436009ad5030f52f34bf4bf627c96036cd46b4f3da242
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

Stores the given SchedulerService instance in the module-level seam that every scheduler tool function calls through.