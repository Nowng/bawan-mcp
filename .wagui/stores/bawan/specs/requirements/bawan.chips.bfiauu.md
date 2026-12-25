---
id: bawan.chips.bfiauu
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch listed block trades for a day
sources:
  - path: bawan-mcp/bawan/sources/twse/bfiauu.py
    startLine: 50
    endLine: 80
    digest: sha256:a08594a9cd2a830a84dcd4cf7354a36b15f992aa3e61467df19e99fde1524009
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

WHEN a caller requests every listed block trade (鉅額交易) on a date, THE BFIAUU SOURCE SHALL fetch TWSE's BFIAUU reply, find columns by name (including the 交割期別 column that only existed until 2011-12-16), skip the closing 總計 row and RETURN the trades with the served date and title, or None when TWSE has none (not a trading day, before 2005-04-04). It raises UpstreamFormatError when the reply is not a JSON object or the columns changed.

Derives from twsemcp.sources.twse.bfiauu.block-trades