---
id: bawan.platform.scheduler.run-now
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Run a job's task immediately
sources:
  - path: bawan-mcp/bawan/platform/scheduler.py
    startLine: 148
    endLine: 157
    digest: sha256:e80c3cd4517fa62304e7b69be9907c483a1336c20b55d28aaf7ab833e863f1a9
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

WHEN a caller runs a job immediately, THE SCHEDULER SERVICE SHALL execute its task synchronously outside the schedule and update the job's status, last run, last error, and run count whether it succeeds or fails. IF the job does not exist, THEN it raises ValueError.