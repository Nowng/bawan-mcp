---
id: bawan.chips.short-sale-lending
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Short Sale Lending
sources:
  - path: bawan-mcp/bawan/chips/short_sale_lending.py
    startLine: 26
    endLine: 88
    digest: sha256:bb719eb26ae22134d314e5bc29722e8a7bfbeef3f82c9610be686ba0a0b1a241
    certainty: static
  - path: bawan-mcp/bawan/chips/short_sale_lending.py
    startLine: 92
    endLine: 143
    digest: sha256:9a8a16d9b7a3365f4302c0c0e5f584cf9042e1fd81cac0dd0030730357620d73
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

WHEN a caller queries the credit-quota balance table for a required trading date with optional stock-number, name, limit and offset filters, THE BAWAN SERVER SHALL return per-stock short-sale (融券) and securities-lending (借券) balances — using the legacy pre-2012-03-16 lending field layout when applicable — or a not-found message when the date is not a trading day or no rows match; WHEN a caller queries same-day short-sale and securities-lending sales for a required trading date with optional stock-number, name, limit and offset filters, THE BAWAN SERVER SHALL return per-stock short-sale and lending-sell traded volume and value, or a not-found message when the date is not a trading day or no rows match.

Derives from twsemcp.tools.history.short-sale-lending.get-short-sale-lending-balance-history, twsemcp.tools.history.short-sale-lending.get-short-sale-lending-trades-history