---
id: bawan.marketdata.bwibbu-valuation
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Market Valuation Ratios
sources:
  - path: bawan-mcp/bawan/market_data/history/simple.py
    startLine: 173
    endLine: 231
    digest: sha256:b7684a3de7852193562527c66e0ef2eab1dccbceda0f631f70f0087bb390c6c2
    certainty: static
  - path: bawan-mcp/bawan/market_data/history/simple.py
    startLine: 234
    endLine: 240
    digest: sha256:2785663a7de3737456c1bab625856785e0b263d9746b11b6a602a09daa7c6bc9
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

WHEN a caller queries valuation ratios (P/E, dividend yield with dividend year, P/B with fiscal period) with an optional date (empty means the latest trading day), optional stock code and name keyword filters, and pagination, THE BAWAN SERVER SHALL fetch the whole-market valuation table and return per-stock lines with paging hints; when the source actually serves a different date than the one requested, it must REFUSE to relabel that data and instruct the caller to query the served date instead — also returning not-found messages for missing days, unknown codes, or no name matches; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the market valuation ratios tool (get_stock_valuation_ratios) with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.history.bwibbu-all.get-stock-valuation-ratios, twsemcp.tools.history.bwibbu-all.register-tools