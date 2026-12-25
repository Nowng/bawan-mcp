---
id: bawan.macro.analytics.market-valuation
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Build the market-valuation dashboard
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 537
    endLine: 573
    digest: sha256:cd29be1ece311a25d3e5b0f63eaebb999f496cd32a5e971949f165957cb706b9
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

WHEN a caller requests market valuation, THE MARKET-VALUATION DASHBOARD SHALL compute PE, PBR, E/P, ERP, market-cap-to-GDP, and turnover for both listed and OTC markets with historical percentile ranks, emitting heuristic flags when the ERP percentile is <= 20 (expensive) or >= 80 (cheap) and the market-cap-to-GDP percentile is >= 80 (elevated), and stating its method and limitations. Missing indicators land in errors rather than aborting the dashboard.