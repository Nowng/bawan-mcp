---
id: bawan.derivatives-options-service.implied-volatility
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Solve implied volatility from market price
sources:
  - path: bawan-mcp/bawan/derivatives/options/service.py
    startLine: 67
    endLine: 102
    digest: sha256:747bbddca3fd5213da8026a3d1eb83e9b64d87190c1b8a3874830f67370f923b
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

WHEN implied_volatility is called with a market price, futures price, strike, and expiry, THE OPTIONS SERVICE SHALL solve the Black-76 implied volatility (Newton method with bisection fallback) and return the IV, the theoretical price_at_iv check, and an input snapshot, defaulting the rate to 1.75% and as_of to today.