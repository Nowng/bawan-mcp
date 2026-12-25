---
id: bawan.portfolio.optimizer.renormalize
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Renormalize weights to sum to one
sources:
  - path: bawan-mcp/bawan/portfolio/optimizer.py
    startLine: 64
    endLine: 69
    digest: sha256:35b8c3cf90ef6fc4dcc6a159779d7f93f9fc5a3a90527591978002d1bf7a34fc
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

Divides every weight by the total so the weights sum to 1 after rounding, raising ValueError when the total weight is non-positive.