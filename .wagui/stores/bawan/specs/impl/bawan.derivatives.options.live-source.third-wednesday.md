---
id: bawan.derivatives.options.live-source.third-wednesday
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Return the third Wednesday of a month
sources:
  - path: bawan-mcp/bawan/derivatives/options/live_source.py
    startLine: 75
    endLine: 77
    digest: sha256:e9fe4e04831150070bcd024516f80222c32635966d2df278f90d66b26f527981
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

Returns the third Wednesday of the given year and month, the TAIFEX monthly option expiry convention.