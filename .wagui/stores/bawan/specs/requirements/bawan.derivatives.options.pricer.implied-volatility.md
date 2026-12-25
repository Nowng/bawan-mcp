---
id: bawan.derivatives.options.pricer.implied-volatility
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Infer implied volatility from a market price
sources:
  - path: bawan-mcp/bawan/derivatives/options/pricer.py
    startLine: 151
    endLine: 222
    digest: sha256:5289fcba96b70a218aa68b037f64d6220d64af4bc44b93fb5963700bb81e6e38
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

WHEN a positive market price is given, THE OPTIONS PRICER SHALL solve for the implied volatility by Newton's method from an ATM approximation, falling back to bisection on [1e-6, 10] when Newton degenerates or leaves the bracket, and raise ValueError when the market price lies outside the bracket or convergence fails.