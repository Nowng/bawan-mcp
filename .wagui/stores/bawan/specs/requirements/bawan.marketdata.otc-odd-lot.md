---
id: bawan.marketdata.otc-odd-lot
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Query OTC odd-lot trading
sources:
  - path: bawan-mcp/bawan/market_data/otc/odd_lot.py
    startLine: 20
    endLine: 62
    digest: sha256:7ca209dee5fcf8c16b96f7a140c6d7a00def9fc71ac253b2820181bed00f3dc6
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

WHEN a caller queries OTC odd-lot (零股) trading with an optional stock code, limit, and offset, THE BAWAN SERVER SHALL fetch the odd-lot quotes from the TPEx OpenAPI endpoint, filter by stock code when given, page the result, and render each security's odd-lot price, volume, and amount, or report that no data exists.

Derives from twsemcp.tools.otc.odd-lot.get-otc-odd-lot