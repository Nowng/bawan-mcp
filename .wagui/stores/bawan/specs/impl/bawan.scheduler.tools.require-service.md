---
id: bawan.scheduler.tools.require-service
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Require a configured scheduler service
sources:
  - path: bawan-mcp/bawan/scheduler/tools.py
    startLine: 48
    endLine: 51
    digest: sha256:5bc44b6bdd145bd83e63e8a1e08ed8c882cedc162360c4b60ebf9c61cf26e9f2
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

Returns the configured SchedulerService, raising RuntimeError when the service has not been wired.