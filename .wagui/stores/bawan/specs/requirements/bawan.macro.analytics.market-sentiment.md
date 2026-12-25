---
id: bawan.macro.analytics.market-sentiment
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Build the market-sentiment dashboard
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 579
    endLine: 640
    digest: sha256:d72a5744d6cdd0f4b7618b7617687c6115148570c60e24d357843d41abdaf59c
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

WHEN a caller requests market sentiment, THE MARKET-SENTIMENT DASHBOARD SHALL report margin balance, daily-average turnover, the stock index, and transfer deposits with their trends, emitting heuristic signals for margin expansion or fading, 3-month transfer cash inflow or outflow, and price-volume divergence (index up while turnover shrinks), and stating its method and data limitations. Missing indicators land in errors rather than aborting the dashboard.