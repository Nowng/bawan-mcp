---
id: bawan.chips.tpex-margin-balance
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch OTC margin and short balances
sources:
  - path: bawan-mcp/bawan/sources/tpex/margin_balance.py
    startLine: 81
    endLine: 115
    digest: sha256:f5cba89d901db730ac2f896c6d7263689b4ebda61639074af1b8a2b8a0bc6ed5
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

WHEN a caller requests every OTC security's margin (融資) and short (融券) balances for a date, THE MARGIN-BALANCE SOURCE SHALL fetch TPEx's margin/balance reply, find columns by name and RETURN each security's both credit sides plus the market totals from the summary rows ([] when the day has no trading); it raises UpstreamFormatError when the reply's shape, columns or a row's width changed.

Derives from twsemcp.sources.tpex.margin-balance.otc-margin-balances