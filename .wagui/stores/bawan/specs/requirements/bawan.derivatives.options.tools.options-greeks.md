---
id: bawan.derivatives.options.tools.options-greeks
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compute Black-76 analytic Greeks
sources:
  - path: bawan-mcp/bawan/derivatives/options/tools.py
    startLine: 91
    endLine: 119
    digest: sha256:22fecd6602a4fe96e023fa41e39b77fbeb3fde0c843e0c864798ab510136a4f7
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

WHEN a caller supplies futures price, strike, expiry, and volatility, THE OPTIONS GREEKS TOOL SHALL return the analytic Black-76 delta, gamma, vega (per 1.00 volatility), theta (annualized), and theoretical price; any failure is returned as {"status": "error"}.