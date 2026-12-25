---
id: bawan.factor.engine.daily-ic
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Build daily IC series and coverage
sources:
  - path: bawan-mcp/bawan/factor/engine.py
    startLine: 67
    endLine: 83
    digest: sha256:2e565d11c74b90183fe26dd6776ece74449c32f82a59c06c54aa5ae74a9b6342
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

WHEN daily information coefficients are computed, THE FACTOR ENGINE SHALL pair factor and forward-return observations per date, skip dates with fewer than two pairwise-valid observations or degenerate rank variance, and return the dated IC series together with coverage as the fraction of factor dates that contributed an IC.