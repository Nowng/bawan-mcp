---
id: bawan.factor.service.analyze-quantile-returns
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Analyze quantile returns
sources:
  - path: bawan-mcp/bawan/factor/service.py
    startLine: 118
    endLine: 134
    digest: sha256:8ca0dcd45e9cfc0d6416accf0fe2109f0179534d1785316335541eb6dcd07300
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

WHEN factor records, a horizon, and a quantile count are supplied, THE FACTOR SERVICE SHALL compute the per-quantile forward returns of the factor panel and return them with the horizon, quantile count, window, tickers, and skipped tickers.