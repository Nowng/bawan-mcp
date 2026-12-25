---
id: bawan.research-loop.service.record-finding
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Attach a finding to an experiment
sources:
  - path: bawan-mcp/bawan/research_loop/service.py
    startLine: 143
    endLine: 172
    digest: sha256:f318287a6dd1549115b69b2d16aa039696b9e1599256648a471d6494700241ef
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

WHEN a caller records a finding (kind, content, optional metrics) against an experiment, THE LEDGER SERVICE SHALL insert and return the finding row, or return None when the referenced experiment is gone (the link is application-level with no foreign key).