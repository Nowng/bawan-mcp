---
id: bawan.research-loop.service.update-research-experiment
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.8
title: Update experiment row by id
sources:
  - path: bawan-mcp/bawan/research_loop/service.py
    startLine: 209
    endLine: 216
    digest: sha256:069ce95e054a85e60cc17db3bd7843884b68994cdd4ef50f7d32d69637fafa07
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

Applies the given column values to the research-experiment row with the given id via a SQLAlchemy update statement.