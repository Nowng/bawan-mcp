---
id: bawan.marketdata.exright-day-trading-indices
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Ex-Rights, Day-Trading & Index Board
sources:
  - path: bawan-mcp/bawan/market_data/history/exright_indices.py
    startLine: 140
    endLine: 188
    digest: sha256:00354e472193cc3cf4a35b305959b5d0b3dcab788c514cafb034b0fa3e3840cc
    certainty: static
  - path: bawan-mcp/bawan/market_data/history/exright_indices.py
    startLine: 58
    endLine: 91
    digest: sha256:cf267b6e5d43710cf8bb765b2dc41f5bc60a8db5ff419e07afed16c6992d3076
    certainty: static
  - path: bawan-mcp/bawan/market_data/history/exright_indices.py
    startLine: 95
    endLine: 136
    digest: sha256:52075f615227d02d8a451c4e9be7b9d5e6477be7713f6e4c156393776abdf691
    certainty: static
  - path: bawan-mcp/bawan/market_data/history/exright_indices.py
    startLine: 52
    endLine: 188
    digest: sha256:dd28266eadc783757061f247da88f1d8f1c9a5fe7eb94f8e4dfe1c4bfcaf926b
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

WHEN a caller queries same-day margin day-trading (當日沖銷) targets and statistics for an optional date (empty means the latest trading day), optional code and name keyword filters, and pagination, THE BAWAN SERVER SHALL return the whole-market summary (day-traded volume and its share, buy/sell amounts and shares) plus per-stock lines with the sell-first-suspension flag — listing only eligible codes without values until the exchange publishes the day's quantities on the evening of the trading day — or a not-found message for non-trading days; WHEN a caller queries the ex-rights/ex-dividend calculation results for a required start and end date range (data since 1993/ROC 92) with an optional stock code, and pagination, THE BAWAN SERVER SHALL return one line per event (ROC year-month-day, code, name, ex-rights/dividend kind, close before, reference price, rights-and-dividend value, price limits, opening reference, ex-dividend reference, NAV and EPS per share) or a not-found message when the source has no data for the range; WHEN a caller queries TWSE index closing quotes for an optional date (empty means the latest trading day) with a category (major, sector, esg, leverage, return, thematic, dividend, or all; default major) and optional keyword, THE BAWAN SERVER SHALL group the matching indexes by their source table title, listing each with close, signed change points with direction, and change percentage — or a not-found message when the board or no matching index exists; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the ex-rights/dividend result history tool, the day-trading targets tool, and the market index board tool with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.history.exright-day-trading-indices.get-daily-day-trading-targets, twsemcp.tools.history.exright-day-trading-indices.get-exright-results-history, twsemcp.tools.history.exright-day-trading-indices.get-market-index-info, twsemcp.tools.history.exright-day-trading-indices.register-tools