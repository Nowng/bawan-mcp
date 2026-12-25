---
id: bawan.market-data.history.symbols.list-symbols
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: List symbols with price history
sources:
  - path: bawan-mcp/bawan/market_data/history/symbols.py
    startLine: 62
    endLine: 88
    digest: sha256:6ff050663747567a93208bc6177ccbd2464bf29eda6e4b33b9d0285d11df7c8f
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
---

WHEN the symbols tool is invoked, THE SYMBOLS TOOL SHALL aggregate md_stocks with md_price_bars to list every symbol having price bars — symbol, company name, first/last date, bar count — and RETURN any failure as a {'status': 'error', 'error': ...} dict instead of raising.