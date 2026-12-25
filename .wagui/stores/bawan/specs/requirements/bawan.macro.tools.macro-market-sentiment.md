---
id: bawan.macro.tools.macro-market-sentiment
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Report broad-market sentiment dashboard
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 291
    endLine: 304
    digest: sha256:c603f698d4147031f3e48e74bd0d399edc283fadbf469adc6e9fff314d13f981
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

WHEN a caller requests broad-market sentiment, THE MARKET SENTIMENT TOOL SHALL return margin-balance year-over-year and 3-month direction, turnover change, net settlement flow, and index momentum with volume-price divergence and fund-flow flags as structured evidence.