---
id: bawan.research-loop.service.list
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: List experiments with filters and limit
sources:
  - path: bawan-mcp/bawan/research_loop/service.py
    startLine: 104
    endLine: 116
    digest: sha256:61d61ec48dd8c116e4cd86c88e6b085fb35fdb3820cbabb31f961a2b2b906324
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

WHEN a caller lists experiments, THE LEDGER SERVICE SHALL return them ordered by id, optionally filtered by status and symbol, capped at the given limit (default 20).