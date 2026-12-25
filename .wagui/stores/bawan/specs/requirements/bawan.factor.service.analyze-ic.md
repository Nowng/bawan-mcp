---
id: bawan.factor.service.analyze-ic
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Analyze factor information coefficient
sources:
  - path: bawan-mcp/bawan/factor/service.py
    startLine: 103
    endLine: 116
    digest: sha256:4e35056c14f61143ca6597f7f5b44534bdf5b39f9329550ba9e37841f855d033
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

WHEN factor records and a forward-return horizon are supplied, THE FACTOR SERVICE SHALL build the panel, fetch Close prices, and return the information-coefficient statistics of factor versus forward returns together with the horizon, window, tickers, and skipped tickers.