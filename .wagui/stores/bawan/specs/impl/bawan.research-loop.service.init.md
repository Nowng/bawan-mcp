---
id: bawan.research-loop.service.init
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.8
title: Store the SQLAlchemy engine
sources:
  - path: bawan-mcp/bawan/research_loop/service.py
    startLine: 62
    endLine: 63
    digest: sha256:e7eda5f7a1c6db3b047839c92af4115debfb51dc7bcca5ed1d0239428be94022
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

Stores the SQLAlchemy engine used to open sessions for all ledger operations.