---
id: bawan.market-data.company.esg.get-companies-with-refineries-in-populated-areas
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.9
title: Query companies with refineries in populated areas
sources:
  - path: bawan-mcp/bawan/market_data/company/esg.py
    startLine: 129
    endLine: 149
    digest: sha256:1804fca295c8a902808889e9a0ab1532d3a726c02ad56f818f9ceff330f7ce9c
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

WHEN the refineries-in-populated-areas tool is called, THE ESG TOOLSET SHALL fetch the t187ap46_L_15 dataset, keep companies with a meaningful refinery count, and return a rendered Chinese list of company name, code, refinery count, and report year — or a message stating that no company reported refineries in populated areas.