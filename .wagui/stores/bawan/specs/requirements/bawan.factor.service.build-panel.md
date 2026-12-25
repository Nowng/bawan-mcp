---
id: bawan.factor.service.build-panel
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Build and validate the factor panel
sources:
  - path: bawan-mcp/bawan/factor/service.py
    startLine: 40
    endLine: 75
    digest: sha256:0ee3b414e49fa527e41487177eb46270d3024316b18e802a2a509309b7482230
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

WHEN factor records are supplied, THE FACTOR SERVICE SHALL validate each record (non-empty string ticker, ISO date, finite non-boolean numeric value), keep the last value for duplicate (ticker, date) pairs, reject panels above MAX_FACTOR_CELLS cells, and build a date × ticker DataFrame; every validation failure raises ValueError.