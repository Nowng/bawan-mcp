---
id: bawan.chips.margin-balance
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Query margin/short balance history by date
sources:
  - path: bawan-mcp/bawan/chips/margin_balance.py
    startLine: 29
    endLine: 100
    digest: sha256:caf814052a68bd936a1e6ab714b70eb378c95fe9756ef76f7997be82859b992c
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

WHEN a caller queries listed-stock margin (融資) and short (融券) balances, optionally filtered by stock number, name keyword, limit and offset, THE BAWAN SERVER SHALL return the latest trading day when no date is given, or walk back up to 7 days to the nearest trading day with data for the requested date, include market-wide credit-trading totals when no stock filter is applied, and page the per-stock rows or report not-found conditions.

Derives from twsemcp.tools.history.margin-balance.get-margin-balance