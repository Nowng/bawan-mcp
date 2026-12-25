---
id: bawan.market-data.company.basic-info.fmt-proposal-exercise
type: impl-note
ears: null
status: confirmed
nature: presentation
origin: explicit
confidence: 0.9
title: Format a shareholder proposal record line
sources:
  - path: bawan-mcp/bawan/market_data/company/basic_info.py
    startLine: 89
    endLine: 97
    digest: sha256:241db6a68b190c821cbe2536fbb5486da9d3e14da5f7529a9c7c695ecd08ebe1
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

Formats one shareholder-proposal record as a bullet line with the meeting date, appending the proposal acceptance period and the truncated proposal content when present.