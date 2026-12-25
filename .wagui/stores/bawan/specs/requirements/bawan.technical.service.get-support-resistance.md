---
id: bawan.technical.service.get-support-resistance
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Analyze support and resistance levels
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 312
    endLine: 321
    digest: sha256:d95dae8f73c837ad7b74bc5a3eed37e80c9f7e3b7f20b3b39350b5ba5f9d455c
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

WHEN support/resistance levels are requested, THE TECHNICAL SERVICE SHALL fetch the prepared frame for the ticker and delegate to the _levels helper, returning the LevelsResult for the requested window.