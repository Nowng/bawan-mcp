---
id: bawan.platform.scheduler.add-job
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Add a cron job
sources:
  - path: bawan-mcp/bawan/platform/scheduler.py
    startLine: 96
    endLine: 129
    digest: sha256:fb26a61f286e77271276e4c5198c125b23a263b06e480807bc4a8f0adde28348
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

WHEN a caller adds a job with a registered task and a valid cron expression, THE SCHEDULER SERVICE SHALL register it with misfire grace time 300 seconds, coalescing, and at most one instance, and return a JSON-safe job dict. IF the job name already exists, the task is unknown, or the cron expression is invalid, THEN it raises ValueError.