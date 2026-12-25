---
id: bawan.research-loop.tools.require-ledger-service
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Require a configured ledger service
sources:
  - path: bawan-mcp/bawan/research_loop/tools.py
    startLine: 39
    endLine: 45
    digest: sha256:6f213944a75e1041c0b4b334965f58ebc2b7575f6a60b338d6e2d21143df61fe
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

Returns the configured LedgerService, raising RuntimeError("research_loop.tools: configure(service) was not called with a LedgerService") when none was configured.