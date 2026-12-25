---
id: bawan.marketdata.otc-exright
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Query OTC ex-rights and dividend results
sources:
  - path: bawan-mcp/bawan/market_data/otc/exright.py
    startLine: 35
    endLine: 69
    digest: sha256:6d65b41bc30c41b8a41c6976497cb6ba99eb6a35d249f613ed3d1aec5c5e2521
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

WHEN a caller queries OTC ex-rights/ex-dividend (除權除息) results with an optional date range and stock code, THE BAWAN SERVER SHALL default to today and the next trading day, fetch the report, filter by stock code, and render each result with ROC date, code, name, type, pre-ex close, reference price with rights and dividend values, cash and stock dividends, limit prices, and any cash-capital increase.

Derives from twsemcp.tools.otc.exright.get-otc-exright