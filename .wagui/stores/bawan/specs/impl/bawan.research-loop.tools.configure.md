---
id: bawan.research-loop.tools.configure
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Set the module ledger service
sources:
  - path: bawan-mcp/bawan/research_loop/tools.py
    startLine: 34
    endLine: 36
    digest: sha256:2710acf09b0c68927d3b9a946ee6283ef866201f3094f813a022d0e1d880ab26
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

Stores the given LedgerService (or None) in the module-level _ledger_service global that the research-loop tools require before serving.