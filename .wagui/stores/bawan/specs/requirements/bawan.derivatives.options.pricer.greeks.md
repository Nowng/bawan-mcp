---
id: bawan.derivatives.options.pricer.greeks
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compute analytic Black-76 Greeks
sources:
  - path: bawan-mcp/bawan/derivatives/options/pricer.py
    startLine: 114
    endLine: 148
    digest: sha256:0f92207386553168c123bf4f93932180e07d06f046e7563c4522d297882230ec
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

WHEN the Black-76 inputs are given, THE OPTIONS PRICER SHALL return the analytic Greeks — delta, gamma, vega, and theta — alongside the option price, with theta combining the shared time-decay term and the +r·price carry term.