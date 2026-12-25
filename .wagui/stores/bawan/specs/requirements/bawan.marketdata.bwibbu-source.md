---
id: bawan.marketdata.bwibbu-source
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch daily valuation ratios for all stocks
sources:
  - path: bawan-mcp/bawan/sources/twse/bwibbu_d.py
    startLine: 50
    endLine: 75
    digest: sha256:78e6941322de34b7cffa491790b5046af495c744063fd6a99f3e8829de349221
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

WHEN a caller requests valuation ratios for a date (YYYYMMDD; empty for the latest day), THE VALUATION SOURCE SHALL fetch the BWIBBU_d report and return every listed stock's P/E, dividend yield and P/B as a ValuationReport. It returns an empty valuations list when stat is not OK or no data is served, and raises UpstreamFormatError when the reply is not a JSON object.

Derives from twsemcp.sources.twse.bwibbu-d.valuation-ratios