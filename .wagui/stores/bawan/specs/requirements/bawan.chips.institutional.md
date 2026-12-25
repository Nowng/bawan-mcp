---
id: bawan.chips.institutional
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Institutional Investor Detail
sources:
  - path: bawan-mcp/bawan/chips/institutional.py
    startLine: 109
    endLine: 154
    digest: sha256:59180acf63e493b8a044cc33fc76b36624d7cd8e1a13b84dd55beccef2a1cc2d
    certainty: static
  - path: bawan-mcp/bawan/chips/institutional.py
    startLine: 46
    endLine: 105
    digest: sha256:ac682fbac71a20503bba665f7ba40e2a2a6ed9037c6c9abfda3e90ddb26a808c
    certainty: static
  - path: bawan-mcp/bawan/chips/institutional.py
    startLine: 40
    endLine: 154
    digest: sha256:d84fb0d97cdb75fe033bf0b91e5495f8b102de8ec245ff36a14622796a1a0b38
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

WHEN a caller requests the full institutional trading detail for a listed stock code and optional date, THE BAWAN SERVER SHALL fetch the ALL-category T86 flows and RETURN the stock's per-group buy/sell/net shares — foreign ex-dealer and foreign proprietary separately when reported (since 2017-12-18), trust, and dealer split into self and hedge when available (since 2014-12-01) — plus the three-institution total, or a not-found message noting that OTC stocks belong to the OTC tool; WHEN a caller queries the per-stock three-institutional-investor net buy/sell ranking for an optional date (empty means the latest trading day), category (default excludes warrants/CBBCs; stock, etf, all, or an industry code), sort investor (total, foreign, trust, dealer), side (buy, sell, or absolute-value mixed, default), and pagination, THE BAWAN SERVER SHALL validate the category (raising a ToolError otherwise), fetch T86 flows, exclude 00-prefixed ETF codes when category is 'stock', rank by the chosen investor and side, and RETURN one line per stock with foreign, trust, dealer, and total net shares — or not-found messages for missing days or no ranked stocks; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the TWSE institutional (三大法人) summary and per-stock detail tools with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.history.institutional.get-twse-institutional-investors-by-stock, twsemcp.tools.history.institutional.get-twse-institutional-investors-summary, twsemcp.tools.history.institutional.register-tools