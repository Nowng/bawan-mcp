---
id: bawan.marketdata.mops-legacy
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Flatten two-row MOPS headers to names
sources:
  - path: bawan-mcp/bawan/sources/mops/legacy.py
    startLine: 18
    endLine: 28
    digest: sha256:cc14db0631fbaa179b9d1da5a33955d695d5af2fb55d73dfe5208c710a77b71f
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

WHEN a legacy MOPS table heads its columns with two rows, THE BAWAN SERVER SHALL produce one name per data cell — group columns become "group/sub" (e.g. 買回價格區間/最低), every other cell keeps its own name — and SHALL raise UpstreamFormatError when the second row no longer holds the groups' names in order.

Derives from twsemcp.sources.mops.legacy.two-row-header