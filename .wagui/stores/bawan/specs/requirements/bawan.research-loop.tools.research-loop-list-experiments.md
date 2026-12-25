---
id: bawan.research-loop.tools.research-loop-list-experiments
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: List ledger experiments
sources:
  - path: bawan-mcp/bawan/research_loop/tools.py
    startLine: 77
    endLine: 95
    digest: sha256:5eaa342bba4bbc22c4204b240c54833e978488eade6d10555add85d7617601cd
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

WHEN a caller lists experiments, THE LIST-EXPERIMENTS TOOL SHALL return ledger experiments newest first (limit 20 by default), optionally filtered by status (proposed, running, completed, or abandoned) and symbol, with the result count; failures surface as error payloads.