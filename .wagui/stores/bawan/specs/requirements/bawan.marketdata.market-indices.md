---
id: bawan.marketdata.market-indices
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Market Indices
sources:
  - path: bawan-mcp/bawan/market_data/market/indices.py
    startLine: 28
    endLine: 31
    digest: sha256:1294f140758abecb0dbde3acbae0ff95d6dc1850e72ae6cfffb9048587975371
    certainty: static
  - path: bawan-mcp/bawan/market_data/market/indices.py
    startLine: 21
    endLine: 24
    digest: sha256:3dcae1a9c1e5b990c6be55008006679197fcda599142071d19f4819b8eb50586
    certainty: static
  - path: bawan-mcp/bawan/market_data/market/indices.py
    startLine: 35
    endLine: 38
    digest: sha256:4ec2147df6f4da76b1b4a619ed138214a0d4365a4e983f727262bfa88091dab2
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

WHEN a caller queries the Taipei 50 index, THE BAWAN SERVER SHALL fetch the latest 20 records from the TAI50I indicesReport endpoint and return them formatted; WHEN a caller queries the Formosan (寶島) stock index, THE BAWAN SERVER SHALL fetch the latest 20 records from the FRMSA indicesReport endpoint and return them formatted; WHEN a caller queries the market value-weighted total return index, THE BAWAN SERVER SHALL fetch the latest 20 records from the MFI94U indicesReport endpoint and return them formatted.

Derives from twsemcp.tools.market.indices.get-taiwan-50-index-history, twsemcp.tools.market.indices.get-taiwan-island-index-history, twsemcp.tools.market.indices.get-taiwan-total-return-index