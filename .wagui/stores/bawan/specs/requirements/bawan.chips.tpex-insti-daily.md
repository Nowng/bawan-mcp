---
id: bawan.chips.tpex-insti-daily
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch OTC institutional flows for a day
sources:
  - path: bawan-mcp/bawan/sources/tpex/insti_daily.py
    startLine: 27
    endLine: 44
    digest: sha256:c400ade3a3f34f90182e2ce2e7d1580f8546a740213c5838a240126081bf2d63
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

WHEN a caller requests the three major institutional investors' flows for OTC securities (EW, EE, AL or an industry code) on a date, THE INSTI-DAILY SOURCE SHALL fetch TPEx's insti/dailyTrade reply, require the exact published field list and RETURN the day's per-security buy/sell/net shares per group, or None when TPEx has none.

Derives from twsemcp.sources.tpex.insti-daily.tpex-flows