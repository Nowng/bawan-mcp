---
id: bawan.portfolio.service.validate-price
type: requirement
ears: unwanted
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Validate a position price
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 143
    endLine: 147
    digest: sha256:977f2f627325cdb0f822691beb86147361e9299c1aef02ff51b82fa43787a2e0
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

IF the price is not positive or exceeds the configured maximum, THEN THE PORTFOLIO SERVICE SHALL raise ValueError.