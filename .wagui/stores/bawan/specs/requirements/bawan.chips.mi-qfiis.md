---
id: bawan.chips.mi-qfiis
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch foreign shareholding statistics
sources:
  - path: bawan-mcp/bawan/sources/twse/mi_qfiis.py
    startLine: 58
    endLine: 92
    digest: sha256:83f44d6e004eafc0ea7d48a74ece57875bb438e0bc8a6cc2540712b424deaa1c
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

WHEN a caller requests foreign shareholding for a date (YYYYMMDD; empty for the latest trading day), THE FOREIGN-HOLDING SOURCE SHALL fetch MI_QFIIS and return every listed security's foreign and mainland-investor holdings, resolving columns by the field names of the era (外資及陸資 since 2009-05-04, plain 外資 before), or None when TWSE answers with anything but OK. It raises UpstreamFormatError when the fields changed.

Derives from twsemcp.sources.twse.mi-qfiis.foreign-holdings