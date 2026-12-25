---
id: bawan.chips.tpex-qfii
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch OTC foreign shareholding ranking
sources:
  - path: bawan-mcp/bawan/sources/tpex/qfii.py
    startLine: 56
    endLine: 89
    digest: sha256:8c416f44ecafe43aa64262b4cacec2b16811b56c01f4c44d2a2955236fec8e2f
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

WHEN a caller requests every OTC stock's foreign (僑外資及陸資) shareholding for a date, THE QFII SOURCE SHALL fetch TPEx's insti/qfii reply, parse the percent-suffixed ratios and RETURN the ranked holdings with shares, ratios, legal limit and remark ([] on a day without trading); it raises UpstreamFormatError when the reply's shape, columns or a row's width changed.

Derives from twsemcp.sources.tpex.qfii.otc-foreign-holdings