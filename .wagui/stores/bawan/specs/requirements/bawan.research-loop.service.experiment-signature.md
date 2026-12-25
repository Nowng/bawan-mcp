---
id: bawan.research-loop.service.experiment-signature
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Compute deterministic experiment dedup signature
sources:
  - path: bawan-mcp/bawan/research_loop/service.py
    startLine: 37
    endLine: 43
    digest: sha256:54c723b8d30ddffd71c3f2135ca3fbf5d0bd846838a2d2a12f29af2d2a65f96e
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

WHEN an experiment registration is created, THE LEDGER SERVICE SHALL derive a deterministic SHA-256 signature from hypothesis, strategy, symbol, start/end dates, and a sort-keys JSON dump of the parameters, making the signature insensitive to parameter key order.