---
id: bawan.platform.scheduler.noop-task
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Provide a no-op whitelist task
sources:
  - path: bawan-mcp/bawan/platform/scheduler.py
    startLine: 45
    endLine: 47
    digest: sha256:ae548bfb52799d927d0ece9067db983c67ccb4ca277b778b84a8159373449689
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

Returns the marker string 'noop'; a built-in whitelist task for probing and examples.