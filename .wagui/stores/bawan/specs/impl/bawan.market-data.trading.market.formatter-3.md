---
id: bawan.market-data.trading.market.formatter-3
type: impl-note
ears: null
status: confirmed
nature: presentation
origin: inferred
confidence: 0.9
title: Format one today-notice stock row
sources:
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 300
    endLine: 314
    digest: sha256:babf87ac93613392bed6387bfdd205697c7827ee119daa4e2eef9a8882a2e14e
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

Renders one today-notice record as a numbered stock line with announcement count, date, closing price, P/E ratio, and trading attention notes, defaulting missing fields to N/A.