---
id: bawan.market-data.trading.market.formatter-2
type: impl-note
ears: null
status: confirmed
nature: presentation
origin: inferred
confidence: 0.9
title: Format one accumulated-notice stock row
sources:
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 271
    endLine: 275
    digest: sha256:e8c8f7e8a6673be57b684e551d58d39fb49def3c38161bb88a5d03e8726e59f2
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
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

Renders one accumulated-notice record as a stock name/code line with the attention criteria it met, defaulting missing fields to N/A.