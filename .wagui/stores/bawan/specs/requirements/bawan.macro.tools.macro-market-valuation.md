---
id: bawan.macro.tools.macro-market-valuation
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Report market-level valuation percentiles
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 274
    endLine: 287
    digest: sha256:20471f6e654a28c86ae311dc5cbdb2608d97839e3efb4af03a2890f1476a7b62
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

WHEN a caller requests market-level valuation, THE MARKET VALUATION TOOL SHALL return listed and OTC monthly valuation evidence (ERP, market-cap/GDP percentile ranks) with rule-based signals, explicitly not investment advice.