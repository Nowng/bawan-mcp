---
id: bawan.derivatives.options.live-source.resolve-contract-month
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Resolve the nearest post-trade-date contract month
sources:
  - path: bawan-mcp/bawan/derivatives/options/live_source.py
    startLine: 130
    endLine: 140
    digest: sha256:b00cfc36616d9e3f0032c90f7a03de3e8219e04b3cbb629a1d538a4d1ecfa2d2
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

WHEN asked for the default contract month of a trade date, THE OPTIONS LIVE SOURCE SHALL return the nearest YYYYMM monthly series whose third-Wednesday expiry falls strictly after that date, rolling forward past same-day expiries.