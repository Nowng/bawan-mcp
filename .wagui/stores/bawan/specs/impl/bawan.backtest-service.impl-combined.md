---
id: bawan.backtest-service.impl-combined
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Implement the combined portfolio mode
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 397
    endLine: 478
    digest: sha256:bd5dcedc436d3b21177e90432f5395bfde1f06fe2226e7d2043c85ba13613dcf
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

Implements the combined mode: fetches and generates signals per symbol under a bounded semaphore, aligns closes, entries, and exits into union-indexed 2D frames with NaN/False gaps, and runs engine.run_combined_backtest deploying position_size of current equity per entry.