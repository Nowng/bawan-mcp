---
id: bawan.research-loop.db.now
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Return current UTC datetime
sources:
  - path: bawan-mcp/bawan/research_loop/db.py
    startLine: 34
    endLine: 35
    digest: sha256:b890bf6aab237d6080e841815b30593f62dd58b640b04d1fcf96ed990cf6e85d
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

Returns the current UTC datetime, used as the Python-side default (and onupdate) for the created_at/updated_at columns of the research-experiment ledger tables.