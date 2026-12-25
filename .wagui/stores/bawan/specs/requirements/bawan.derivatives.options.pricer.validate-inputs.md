---
id: bawan.derivatives.options.pricer.validate-inputs
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Validate option pricing inputs
sources:
  - path: bawan-mcp/bawan/derivatives/options/pricer.py
    startLine: 65
    endLine: 77
    digest: sha256:b62974cdce26c292b32ee3aea1c9c252f426ee0bc1bf336986ea877d6df913ab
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

WHEN pricing inputs are validated, THE OPTIONS PRICER SHALL raise ValueError unless the futures price, strike, time-to-expiry, and volatility are strictly positive and the rate is finite.