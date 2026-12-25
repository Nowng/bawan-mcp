---
id: bawan.chips.bfi82u
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch listed institutional amounts
sources:
  - path: bawan-mcp/bawan/sources/twse/bfi82u.py
    startLine: 52
    endLine: 77
    digest: sha256:6b11bac81b3e9705497e204d046555b28f6eea6d14e7db2a3f67092d08ac2cf8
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

WHEN a caller requests the listed market's institutional buy / sell / net amounts for a day, week or month at a date ("" = the latest day), THE BFI82U SOURCE SHALL fetch TWSE's BFI82U reply, find columns by name and RETURN the units' amounts with the served date and title, or None when TWSE has none (not a trading day, not the week's first trading day). It raises UpstreamFormatError when the reply is not a JSON object or the fields changed.

Derives from twsemcp.sources.twse.bfi82u.institutional-amounts