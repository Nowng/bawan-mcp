---
id: bawan.derivatives.options.pricer.time-to-expiry-years
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Convert expiry days to annualized T
sources:
  - path: bawan-mcp/bawan/derivatives/options/pricer.py
    startLine: 50
    endLine: 62
    digest: sha256:96048b08fdd4bb3cec8ca8cd868787afb1bd73dc171d3a03913b352b9bf29633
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

WHEN an expiry date and an optional as-of date are given, THE OPTIONS PRICER SHALL convert the day count into an annualized time-to-expiry T using calendar days over 365, accepting date objects or ISO strings.