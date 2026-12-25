---
id: bawan.derivatives-options-service.iv-surface
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Build single-day IV surface across strikes
sources:
  - path: bawan-mcp/bawan/derivatives/options/service.py
    startLine: 139
    endLine: 217
    digest: sha256:af9288780e089014f3d4102f57ebc9dafaad46a0e9f93d223dee70d3db78b76c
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

WHEN iv_surface is called with a list of option rows, THE OPTIONS SERVICE SHALL solve per-row Black-76 IV (price fallback settlement_price → close → market_price), skip invalid rows with recorded reasons, and return the contracts plus an ATM/open-interest-weighted/mean summary; it raises ValueError for empty, oversized (>5000 rows), or wholly invalid inputs.