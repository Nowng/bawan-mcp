---
id: bawan.marketdata.macro-ndc-indicators
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Macro NDC Indicators
sources:
  - path: bawan-mcp/bawan/market_data/macro/ndc_indicators.py
    startLine: 35
    endLine: 51
    digest: sha256:484351eff6f05365b0c31dd9ea987f8cd1dcbe04cff21939f1ee34660c1e463f
    certainty: static
  - path: bawan-mcp/bawan/market_data/macro/ndc_indicators.py
    startLine: 55
    endLine: 67
    digest: sha256:0384ad1cb9ad70aa183e8aa306caed1a1447a0d06d4001c36b38b30c57198603
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller queries the National Development Council business-cycle data with a month count (1–60, default 12) and a table selector (signal, signal_components, leading, coincident, lagging), THE BAWAN SERVER SHALL return the last N months of that table newest first, or a not-found message when no data is available; WHEN a caller queries the National Development Council purchasing managers' index with a month count (1–60, default 12), THE BAWAN SERVER SHALL return the last N months of manufacturing PMI and non-manufacturing NMI values newest first, or a not-found message when no data is available.

Derives from twsemcp.tools.macro.ndc-indicators.get-business-cycle-indicators, twsemcp.tools.macro.ndc-indicators.get-taiwan-pmi