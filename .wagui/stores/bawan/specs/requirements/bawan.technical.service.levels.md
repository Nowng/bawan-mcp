---
id: bawan.technical.service.levels
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compute support and resistance levels
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 146
    endLine: 159
    digest: sha256:2da6defd9d1ced60a1c770205cf189fe9914520cda081f098cb971d29c44bb6a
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

WHEN support/resistance levels are requested for an optional day range, THE TECHNICAL SERVICE SHALL select that date window independently of indicator warm-up padding — raising ValueError for non-positive days — re-apply the Close/High/Low guard, and return the levels result with the lookback matched to the selected window.