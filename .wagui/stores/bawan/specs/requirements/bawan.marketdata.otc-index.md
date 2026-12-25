---
id: bawan.marketdata.otc-index
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Query TPEx market index history
sources:
  - path: bawan-mcp/bawan/market_data/otc/index.py
    startLine: 20
    endLine: 56
    digest: sha256:e398d85381bd7055a9603f7b492e808a05e394d13c3a078c901d6d4d9ac778c5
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

WHEN a caller queries the TPEx (櫃買) market index history with a limit and offset, THE BAWAN SERVER SHALL fetch the index series from the TPEx OpenAPI endpoint, page it, and render each row's date, open, high, low, close, and change, or report that no index data exists.

Derives from twsemcp.tools.otc.index.get-otc-index