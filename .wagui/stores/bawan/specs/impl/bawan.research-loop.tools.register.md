---
id: bawan.research-loop.tools.register
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register the research-loop ledger tools
sources:
  - path: bawan-mcp/bawan/research_loop/tools.py
    startLine: 142
    endLine: 150
    digest: sha256:40309f602ea86990a241b634300ae14dd13285589d59fbc9f16c0b985a519923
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

Attaches the four research_loop_* tools to the registrar with write annotations (not read-only, not destructive, not idempotent); unlike the backtesting tools there is no extra gate — the domain is pure SQLAlchemy plus stdlib, so they always register.