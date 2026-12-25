---
id: bawan.portfolio.service.check-position-risk
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Check the risk of a candidate position
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 421
    endLine: 445
    digest: sha256:c24627d9ae73b3c9166d3eba80ff6c13b97f04fefef9a4d37833e2e229d915a7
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

WHEN a candidate position's risk is checked, THE PORTFOLIO SERVICE SHALL normalize the ticker, reuse or resolve its sector, fetch quotes for the held tickers, and delegate the check to the risk service module.