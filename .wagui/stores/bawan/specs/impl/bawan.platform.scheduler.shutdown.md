---
id: bawan.platform.scheduler.shutdown
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Stop the background scheduler
sources:
  - path: bawan-mcp/bawan/platform/scheduler.py
    startLine: 188
    endLine: 193
    digest: sha256:a0af7b5b6d19bf2dfeaf7a42b4e45dc66959bdcaea7a4c893192126cff21bfe7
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

Stops the background scheduler without waiting and clears the handle; safe to call when no scheduler was ever started.