---
id: bawan.platform.scheduler.scheduler-service
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: In-process cron scheduling with task registry
sources:
  - path: bawan-mcp/bawan/platform/scheduler.py
    startLine: 65
    endLine: 206
    digest: sha256:a17c1743cb42ae743235f9e8707f7ea8bee89b0c3c3a2117582a04160c7ee030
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

THE SCHEDULER SERVICE SHALL provide in-process cron scheduling — add, remove, list, and run-now jobs against a whitelist of synchronous tasks — with an in-memory job registry and a BackgroundScheduler that starts lazily on first use. Duplicate job names, unknown tasks, and invalid cron expressions are rejected with ValueError.