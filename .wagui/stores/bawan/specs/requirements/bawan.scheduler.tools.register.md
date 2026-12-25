---
id: bawan.scheduler.tools.register
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register scheduler tools with availability contract
sources:
  - path: bawan-mcp/bawan/scheduler/tools.py
    startLine: 127
    endLine: 150
    digest: sha256:a1404edcd09e693b1e17e16d8ff413d3464fddb7be0e5d7dc583fb045f7ddc0c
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

WHEN the scheduler tools are registered, THE SCHEDULER MCP TOOLS SHALL register all four tools with honest read-only/destructive annotations if APScheduler is available; otherwise they SHALL register zero tools and log a single warning rather than raise.