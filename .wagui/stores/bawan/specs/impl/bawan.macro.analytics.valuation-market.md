---
id: bawan.macro.analytics.valuation-market
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Build a per-market valuation block
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 484
    endLine: 534
    digest: sha256:74d8e77f1882f55d54ca747baf607e914b7362f1dbf3f3b07733e14cb4eadc45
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

Builds one market's valuation block — PE, PBR (market value per share over book value per share), E/P (100/PE with non-positive PE filtered out), ERP (E/P minus the 10-year government bond yield, with percentile rank), market-cap-to-GDP with percentile rank, and turnover — collecting per-leg errors instead of raising.