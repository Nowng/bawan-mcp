---
id: bawan.portfolio.service.existing-position-block
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Build the existing-position P&L block
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 362
    endLine: 391
    digest: sha256:2d0c57c04a55d8755bc6a9c85717ef633a05c0368e829115dfc054a529346faa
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

WHEN the portfolio already holds the given ticker, THE PORTFOLIO SERVICE SHALL compute the position's current value and unrealized P&L via the ledger's Decimal math and return a float-converted block recommending averaging down below cost, partial profits above 20 percent gain, or holding otherwise; it returns None when no position exists.