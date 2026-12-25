---
id: bawan.derivatives.options.pricer.price-at
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Evaluate the option price at a volatility
sources:
  - path: bawan-mcp/bawan/derivatives/options/pricer.py
    startLine: 172
    endLine: 173
    digest: sha256:06ccd1955f8f30296b0e3d3301ad6d7a744b83eb663c3b2de4d786f4dacd6d3f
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

Returns the Black-76 price at a candidate volatility for the fixed market inputs captured by the enclosing solver.