---
id: bawan.derivatives.options.live-source.expiry-from-contract-token
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Resolve expiry date from a contract token
sources:
  - path: bawan-mcp/bawan/derivatives/options/live_source.py
    startLine: 80
    endLine: 97
    digest: sha256:d94560f1b4095f6daf4e9adc8317998c23d50af311236936402265fc76c57991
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

WHEN given a contract token, THE OPTIONS LIVE SOURCE SHALL map YYYYMM to the third Wednesday of the month, YYYYMMW# to the nth Wednesday, and YYYYMMF# to the nth Friday, and raise ValueError for any other token shape.