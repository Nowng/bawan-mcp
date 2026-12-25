---
id: bawan.portfolio.service.get-risk-alerts
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: List portfolio risk alerts
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 463
    endLine: 467
    digest: sha256:19a64af05089cc15c4c205a869aec8d4cc1306495d6a068efadfee8c35b12786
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

WHEN risk alerts are requested, THE PORTFOLIO SERVICE SHALL read the portfolio positions, fetch their quotes, and delegate alert evaluation to the risk service module.