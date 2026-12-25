---
id: bawan.marketdata.tpex-pe-qry-date
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch OTC valuation ratios for a day
sources:
  - path: bawan-mcp/bawan/sources/tpex/pe_qry_date.py
    startLine: 50
    endLine: 81
    digest: sha256:9d31c6b92bbba9a6885101a9bf015cd974c5876a8de8de683065dcccd04330a5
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

WHEN a caller requests every OTC stock's P/E, dividend yield and P/B for a date, THE PE-QRY-DATE SOURCE SHALL fetch TPEx's afterTrading/peQryDate reply, find columns by name (taking the optional 財報年/季 column only when present) and RETURN each stock's valuation with None for N/A values ([] on a day without trading); it raises UpstreamFormatError when the reply's shape, columns or a row's width changed.

Derives from twsemcp.sources.tpex.pe-qry-date.otc-valuation-ratios