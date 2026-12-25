---
id: bawan.technical.service.technical-service
type: requirement
ears: ubiquitous
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Coordinate technical analysis for a ticker
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 162
    endLine: 395
    digest: sha256:358d18a3edde9cd678e9e7f4699f8febc995d78954713cc289a0d12513db4162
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

THE TECHNICAL SERVICE SHALL fetch OHLCV history through the injected market-data source, prepare indicator-annotated frames, and run the pure analysis rubrics, guarding every method against empty fetches and NaN tails so callers never receive payloads built over missing data.