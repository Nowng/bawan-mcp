---
id: bawan.chips.institutional-utils
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Rank institutional-investor rows by side
sources:
  - path: bawan-mcp/bawan/chips/ranking.py
    startLine: 26
    endLine: 35
    digest: sha256:ae958a2a2274d8a97c36e201d9177668f7a94d83bd7c2fd22574f261226427ab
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

WHEN institutional-investor rows are ranked, THE RANKING HELPER SHALL order them by largest net buy first, largest net sell first, or by absolute net value (dropping zeros), keeping only rows on the requested side so a buy ranking never shows sellers.

Derives from twsemcp.utils.institutional.rank