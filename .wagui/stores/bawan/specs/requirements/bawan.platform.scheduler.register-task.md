---
id: bawan.platform.scheduler.register-task
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register a schedulable synchronous task
sources:
  - path: bawan-mcp/bawan/platform/scheduler.py
    startLine: 75
    endLine: 88
    digest: sha256:5979068a724a2c3bec4495af89ee0596c3b150964698a604d054d161ca026545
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

WHEN a caller registers a task name, THE SCHEDULER SERVICE SHALL add the synchronous callable to the whitelist. IF the name is already registered or the callable is async, THEN it raises ValueError; IF the value is not callable, THEN it raises TypeError.