---
id: bawan.derivatives.options.pricer.black76-price
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Price a futures option with Black-76
sources:
  - path: bawan-mcp/bawan/derivatives/options/pricer.py
    startLine: 96
    endLine: 111
    digest: sha256:6b00c4a14182df125fcfae275ed86b58c14b52728f09c91b638a48ccd7d7df08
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

WHEN a futures price, strike, time-to-expiry, rate, volatility, and option type are given, THE OPTIONS PRICER SHALL return the scalar Black-76 theoretical price of the futures option, discounted at e^{-rT}.