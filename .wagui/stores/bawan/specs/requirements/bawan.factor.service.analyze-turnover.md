---
id: bawan.factor.service.analyze-turnover
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Analyze factor turnover via rank autocorrelation
sources:
  - path: bawan-mcp/bawan/factor/service.py
    startLine: 136
    endLine: 146
    digest: sha256:050fc2f8026bcca89961d4e729989916e6a8782565ee8659754e801a6d86177c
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

WHEN factor records and a period count are supplied, THE FACTOR SERVICE SHALL compute the factor panel’s rank autocorrelation without fetching prices and return it with turnover (1 − autocorrelation when defined), the periods, window, and tickers.