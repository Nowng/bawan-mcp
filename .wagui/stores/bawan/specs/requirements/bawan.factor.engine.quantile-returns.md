---
id: bawan.factor.engine.quantile-returns
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compute rank-bucketed quantile returns
sources:
  - path: bawan-mcp/bawan/factor/engine.py
    startLine: 121
    endLine: 157
    digest: sha256:443b62dff74a93fb7db17933591e17cabb5c90c9ca73244b86e0e2fcea3d959a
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

WHEN quantile returns are requested, THE FACTOR ENGINE SHALL validate that n_quantiles is an integer of at least 2, bucket each day's pairwise-valid observations by ascending factor rank as floor(pos * n_quantiles / n_valid), skip days with fewer valid observations than quantiles, and return per-quantile mean returns (1 = lowest factor value), the top-minus-bottom spread, and the number of contributing days.