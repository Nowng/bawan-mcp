---
id: bawan.marketdata.all-stocks-daily-close
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: All Stocks Daily Close
sources:
  - path: bawan-mcp/bawan/market_data/history/daily_close.py
    startLine: 25
    endLine: 78
    digest: sha256:c6df2c0e8aede126862810c3dc23873613ca6b5c831f361c7e1fe60ce48b831c
    certainty: static
  - path: bawan-mcp/bawan/market_data/history/daily_close.py
    startLine: 19
    endLine: 78
    digest: sha256:1cafbb2bdb55df49e202b69959aeb8be6f2a822474e7ae826d9c683aa2c5427b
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

WHEN a caller queries daily closing quotes with an optional date (YYYYMMDD; empty means the latest trading day), optional stock code and name keyword, and pagination, THE BAWAN SERVER SHALL fetch the TWSE ALLBUT0999 closing table and return per-stock lines (code, name, OHLC, signed change, volume, value, transactions, P/E) with paging hints — or not-found messages for a missing trading day, unknown code, or no name match; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the whole-market daily close snapshot tool (get_stock_daily_trading) with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.history.all-stocks-daily-close.get-stock-daily-trading, twsemcp.tools.history.all-stocks-daily-close.register-tools