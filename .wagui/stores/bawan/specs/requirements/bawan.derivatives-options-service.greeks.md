---
id: bawan.derivatives-options-service.greeks
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compute Black-76 analytic Greeks
sources:
  - path: bawan-mcp/bawan/derivatives/options/service.py
    startLine: 104
    endLine: 137
    digest: sha256:425e701ac2234105a2c2bde4dde9e4466f6daad5797e5b46cc2be7732ef6c7dd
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

WHEN greeks is called with an annualized volatility input, THE OPTIONS SERVICE SHALL return the Black-76 analytic delta, gamma, vega (per 1.00 volatility), theta (annualized), and theoretical price plus the input snapshot, defaulting the rate to 1.75% and as_of to today.