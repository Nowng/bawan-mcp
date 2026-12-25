---
id: bawan.research-loop.service.create
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Register experiment with signature dedup
sources:
  - path: bawan-mcp/bawan/research_loop/service.py
    startLine: 68
    endLine: 102
    digest: sha256:bfbd24a3107e412699df1d5b3195d4dd7b6edf0e9c4ae0151c535e164927e74e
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

WHEN a caller registers an experiment, THE LEDGER SERVICE SHALL compute its dedup signature and insert the row, but if the signature already exists it SHALL insert nothing and return {"duplicate": True, "existing_id": ...} instead.