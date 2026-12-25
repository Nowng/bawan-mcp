---
id: bawan.market-data.company.esg.get-companies-with-inclusive-finance-data
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.9
title: Query companies with inclusive finance data
sources:
  - path: bawan-mcp/bawan/market_data/company/esg.py
    startLine: 95
    endLine: 125
    digest: sha256:e3876fe69358aefea44b21ab2f79f0c520388c027f52877f09837b10c1de1cbc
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

WHEN the inclusive-finance tool is called, THE ESG TOOLSET SHALL fetch the t187ap46_L_17 dataset, keep companies with meaningful small-business and community lending counts, loan balances, or financial-education participation, and return a rendered Chinese summary per company — or a message stating that no company reported inclusive-finance data.