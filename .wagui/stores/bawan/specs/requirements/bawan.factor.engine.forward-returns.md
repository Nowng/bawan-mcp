---
id: bawan.factor.engine.forward-returns
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compute forward returns over a horizon
sources:
  - path: bawan-mcp/bawan/factor/engine.py
    startLine: 50
    endLine: 53
    digest: sha256:6e669a4f75489e64aefb513e82516ce71a7c09d1a0222d3693485dd505b91666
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

WHEN forward returns are requested for a horizon, THE FACTOR ENGINE SHALL compute close.shift(-horizon) / close - 1 over the close panel, leaving the final horizon days as NaN, after validating the horizon is a positive integer.