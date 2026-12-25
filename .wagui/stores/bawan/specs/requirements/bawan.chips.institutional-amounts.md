---
id: bawan.chips.institutional-amounts
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Institutional Amounts
sources:
  - path: bawan-mcp/bawan/chips/institutional_amounts.py
    startLine: 30
    endLine: 72
    digest: sha256:d2739e01e8c7ecdf19349b2a2f2fe9ba6351d268f61d01cd9a8ec56cb7f5126a
    certainty: static
  - path: bawan-mcp/bawan/chips/institutional_amounts.py
    startLine: 24
    endLine: 72
    digest: sha256:147471e3c13ec25d4c4a9b65fdacdb5c2fe4462dba387b4785bb07529a400c4a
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

WHEN a caller queries whole-market institutional (三大法人) buy/sell/net amounts for a day, week, or month with an optional date (empty means the latest trading day; weekly queries anchor on the first trading day of the week, falling forward up to five days when Monday is a holiday), THE BAWAN SERVER SHALL return per-group amounts (dealer self/hedge, trust, foreign ex-dealer, foreign proprietary, and the institutional total) in 億元 with the raw NTD net difference, or a not-found message when the BFI82U source has no data for the requested period; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the market-level institutional buy/sell amounts tool (get_market_institutional_amounts_history) with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.history.institutional-amounts.get-market-institutional-amounts-history, twsemcp.tools.history.institutional-amounts.register-tools