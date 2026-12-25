---
id: bawan.portfolio.service.get-regime-adjusted-sizing
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Size a position by market regime
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 447
    endLine: 461
    digest: sha256:af3f17480e8e654db8a8eba6b84fc61a286db1c0728e00f307616f342fadd82c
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

WHEN regime-adjusted position sizing is requested, THE PORTFOLIO SERVICE SHALL delegate to the risk service module with the account size, entry price, stop loss, and risk percentage.