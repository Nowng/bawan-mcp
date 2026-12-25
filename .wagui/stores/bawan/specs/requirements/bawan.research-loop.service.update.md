---
id: bawan.research-loop.service.update
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Update experiment status and notes
sources:
  - path: bawan-mcp/bawan/research_loop/service.py
    startLine: 118
    endLine: 141
    digest: sha256:9e15c42594f53a4d74c0bb9386685c670363e4f6674171c507048ef4bea10547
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

WHEN a caller updates an experiment's status (and optional notes), THE LEDGER SERVICE SHALL persist the change and return the refreshed experiment row, or return None when the experiment id does not exist.