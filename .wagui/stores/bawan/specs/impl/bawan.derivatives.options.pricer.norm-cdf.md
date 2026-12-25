---
id: bawan.derivatives.options.pricer.norm-cdf
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Compute the standard normal CDF
sources:
  - path: bawan-mcp/bawan/derivatives/options/pricer.py
    startLine: 40
    endLine: 42
    digest: sha256:45c8bff518da04e61664724d11620f50422ae71621a0fd56e8a59b7135861c22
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

Returns the standard normal cumulative distribution function N(x), computed exactly via math.erf without scipy.