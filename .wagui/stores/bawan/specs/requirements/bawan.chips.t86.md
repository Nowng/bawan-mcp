---
id: bawan.chips.t86
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch institutional flow daily report
sources:
  - path: bawan-mcp/bawan/sources/twse/t86.py
    startLine: 41
    endLine: 56
    digest: sha256:0f4db204fd05e8f32bf89011c5256cb2ef15eaab90660ee7c5105fe17060bdbf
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

WHEN a caller requests the 三大法人 flows for a date (YYYYMMDD; empty for the latest day) and a selection type, THE INSTITUTIONAL-FLOW SOURCE SHALL fetch T86 and return every security's foreign, trust and dealer buy/sell/net shares, adapting to whichever published column layout the reply uses, or None when TWSE has none. It raises UpstreamFormatError when the reply is not a JSON object.

Derives from twsemcp.sources.twse.t86.t86-flows