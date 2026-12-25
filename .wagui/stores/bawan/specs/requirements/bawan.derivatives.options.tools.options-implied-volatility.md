---
id: bawan.derivatives.options.tools.options-implied-volatility
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Invert Black-76 implied volatility from market price
sources:
  - path: bawan-mcp/bawan/derivatives/options/tools.py
    startLine: 59
    endLine: 88
    digest: sha256:c25364eb6b91ded051f20e03148dfb6e2c13ed12b46ee774dff30e2f0f665553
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

WHEN a caller supplies an option market price, futures price, strike, and expiry, THE OPTIONS IMPLIED VOLATILITY TOOL SHALL invert Black-76 (Newton with bisection fallback) and return the implied volatility, the theoretical price at that IV, and an input snapshot; any failure or unsolvable price is returned as {"status": "error"}.