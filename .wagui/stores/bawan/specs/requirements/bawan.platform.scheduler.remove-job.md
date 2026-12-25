---
id: bawan.platform.scheduler.remove-job
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Remove a scheduled job
sources:
  - path: bawan-mcp/bawan/platform/scheduler.py
    startLine: 131
    endLine: 142
    digest: sha256:9c626849458ec75a6662eba25b35f61d932f8d30e02f294f9de326dbdd622c91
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

WHEN a caller removes a job, THE SCHEDULER SERVICE SHALL drop it from the registry and remove it from the backend scheduler — logging but not blocking on backend errors — and return the removed name and task. IF no such job exists, THEN it raises ValueError.