---
id: bawan.marketdata.fmnptk-source
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch yearly trading history for a stock
sources:
  - path: bawan-mcp/bawan/sources/twse/fmnptk.py
    startLine: 49
    endLine: 84
    digest: sha256:077104ecfaa22ee380ced7c2cc6451256e00199c23d7de52eed3e933fb1214ce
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

WHEN a caller requests yearly trading for a security code up to the year of a date, THE YEARLY-TRADING SOURCE SHALL fetch the FMNPTK report and return the per-year volume, value, transactions, high/low and average close oldest-first, or None when TWSE has no record (unlisted code). It raises UpstreamFormatError when the reply is malformed or the yearly table is missing.

Derives from twsemcp.sources.twse.fmnptk.yearly-trading