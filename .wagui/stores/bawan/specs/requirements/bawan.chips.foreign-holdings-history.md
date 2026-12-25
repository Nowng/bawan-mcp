---
id: bawan.chips.foreign-holdings-history
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Foreign Holdings History
sources:
  - path: bawan-mcp/bawan/chips/foreign_holdings_history.py
    startLine: 31
    endLine: 76
    digest: sha256:f8c9fecbd6cecb70d10d099daad27904bb82dbaec54a92f81d166d968d8d68d5
    certainty: static
  - path: bawan-mcp/bawan/chips/foreign_holdings_history.py
    startLine: 25
    endLine: 76
    digest: sha256:80d9e08cb27e575f6c47c0b85d97c12d14b49683b6dc553019cc6843f4eaee4e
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

WHEN a caller queries foreign and mainland-China shareholding ratios with an optional date (empty means the latest trading day), optional stock code and name keyword filters, sort key code or ratio, and pagination, THE BAWAN SERVER SHALL return one line per stock with held percentage, remaining investable percentage, investment limit percentage, held shares and issued shares; sorting by ratio places missing ratios last, and not-found messages are returned for non-trading days, unknown codes, or no name matches; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the foreign/mainland-China shareholding tool (get_foreign_holdings) with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.history.foreign-holdings-history.get-foreign-holdings, twsemcp.tools.history.foreign-holdings-history.register-tools