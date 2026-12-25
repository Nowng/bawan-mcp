---
id: bawan.marketdata.mi-index
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Market Index Board
sources:
  - path: bawan-mcp/bawan/sources/twse/mi_index.py
    startLine: 148
    endLine: 173
    digest: sha256:2545358b266cdbc167f0f6d108b04e6adc964f5b7282bfcd3b4be86e170ad609
    certainty: static
  - path: bawan-mcp/bawan/sources/twse/mi_index.py
    startLine: 115
    endLine: 145
    digest: sha256:908f15c494814f94c105ba144eed8a71bad866c8c33044f78129b517c627b297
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

WHEN a caller requests the index board for a date (YYYYMMDD; empty for the latest day), THE INDEX-QUOTE SOURCE SHALL fetch MI_INDEX with type=IND and return every non-empty index table's quotes — name, close, direction, change points, change percent and special-treatment note — or None on a non-trading day; WHEN a caller requests the daily closing-quote table for a selection (ALLBUT0999 or an industry code) on a date (YYYYMMDD; empty for the latest day), THE STOCK-QUOTE SOURCE SHALL fetch MI_INDEX and return that table's per-stock quotes with HTML-stripped direction and the group named by the table title, or None when TWSE has none (non-trading day, no such group).

Derives from twsemcp.sources.twse.mi-index.index-quotes, twsemcp.sources.twse.mi-index.stock-quotes