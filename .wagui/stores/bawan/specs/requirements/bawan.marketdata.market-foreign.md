---
id: bawan.marketdata.market-foreign
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Query foreign investment share by industry
sources:
  - path: bawan-mcp/bawan/market_data/market/simple.py
    startLine: 33
    endLine: 40
    digest: sha256:de504cac52268439615fe92da1ecf89b37df25b737885494ba2a06ba58b08090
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

WHEN a caller queries the latest-day foreign and mainland-China investment share by industry, THE BAWAN SERVER SHALL fetch the MI_QFIIS_cat dataset and return per-industry company counts, total shares issued, foreign-held shares, and holding ratios, or an empty response when no data exists.

Derives from twsemcp.tools.market.foreign.get-foreign-investment-by-industry