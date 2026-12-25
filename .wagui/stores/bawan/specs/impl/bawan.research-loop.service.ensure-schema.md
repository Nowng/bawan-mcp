---
id: bawan.research-loop.service.ensure-schema
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.8
title: Ensure ledger schema off the event loop
sources:
  - path: bawan-mcp/bawan/research_loop/service.py
    startLine: 65
    endLine: 66
    digest: sha256:ba5a5b628c4bb5038156014be9c0f13ca053607dfa92705a9cc0476ea09edd0e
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

Runs the memoized platform ensure_schema for the research-loop metadata off the event loop in a worker thread so the ledger tables exist before use.