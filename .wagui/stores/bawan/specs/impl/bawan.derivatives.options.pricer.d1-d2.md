---
id: bawan.derivatives.options.pricer.d1-d2
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Compute the Black-76 d1 and d2 terms
sources:
  - path: bawan-mcp/bawan/derivatives/options/pricer.py
    startLine: 89
    endLine: 93
    digest: sha256:ca3994e0fdd8722bdf01354651afdff8ee0c121f37c891f37d6d7b4e9d6c238c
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

Returns the Black-76 d1 and d2 terms computed from the futures price, strike, time-to-expiry, and volatility.