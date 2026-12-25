---
id: bawan.platform.scheduler.ensure-scheduler
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Start BackgroundScheduler on first need
sources:
  - path: bawan-mcp/bawan/platform/scheduler.py
    startLine: 179
    endLine: 186
    digest: sha256:31b6714382ed4ffce2b17b00361cef98d0b1ed01bb0f4addf26468d967127c69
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

Creates and starts the BackgroundScheduler only when first needed, so processes that never schedule keep zero background threads.