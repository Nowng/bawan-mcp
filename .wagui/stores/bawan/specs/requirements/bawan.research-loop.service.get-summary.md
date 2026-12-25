---
id: bawan.research-loop.service.get-summary
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Summarize ledger totals for the playbook
sources:
  - path: bawan-mcp/bawan/research_loop/service.py
    startLine: 174
    endLine: 201
    digest: sha256:a3ad9148f690b15df53c6415a3c87c598219ddd9249d7d198e0cf4959ecf07bc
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

WHEN a caller requests a summary, THE LEDGER SERVICE SHALL return the total experiment count, a per-status breakdown containing only statuses that have rows, and the total finding count.