---
id: bawan.chips.mops-insiders
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: MOPS Insiders
sources:
  - path: bawan-mcp/bawan/sources/mops/insiders.py
    startLine: 86
    endLine: 107
    digest: sha256:438a0c4f3a5fe14b5dd21fe666e7928f8f7239f7afd93dbbbc63ac1f482395d3
    certainty: static
  - path: bawan-mcp/bawan/sources/mops/insiders.py
    startLine: 110
    endLine: 136
    digest: sha256:8b308d0ad68ab8b1d686e55f32698d9dc4941f31e3afa07da78398353027b9e5
    certainty: static
  - path: bawan-mcp/bawan/sources/mops/insiders.py
    startLine: 77
    endLine: 83
    digest: sha256:5730b1bbf3c2fe78370451dec2f351b9202d63aba7e862fade8cf726158d62f6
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

WHEN a caller requests a company's directors' and officers' holdings (MOPS stapap1) for the latest month or a ROC year-month, THE BAWAN SERVER SHALL POST the endpoint and RETURN the per-person holdings as published plus the category totals, note and reason, or None when MOPS has none; changed titles raise UpstreamFormatError; WHEN a caller requests a company's insiders' monthly holding changes (MOPS query6_1) for the latest month or a ROC year-month, THE BAWAN SERVER SHALL POST the endpoint and RETURN each insider's identity, share type, last- and this-month holdings, cumulative pledges and every 本月增加 / 本月減少 movement in the reply's order, or None when MOPS has none; missing required titles or change-group columns raise UpstreamFormatError; WHEN a MOPS table is read, THE BAWAN SERVER SHALL flatten its titles and return them with the data rows, and SHALL raise UpstreamFormatError when any row's width does not match the flattened titles.

Derives from twsemcp.sources.mops.insiders.board-holdings, twsemcp.sources.mops.insiders.insider-changes, twsemcp.sources.mops.insiders.rows