---
id: bawan.marketdata.mops-monthly-revenue-tools
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: MOPS Monthly Revenue Tools
sources:
  - path: bawan-mcp/bawan/market_data/mops/monthly_revenue.py
    startLine: 70
    endLine: 105
    digest: sha256:ef44026c05355a262d77606e67cdca27070dc4815f89ac900faa51d86d884a3a
    certainty: static
  - path: bawan-mcp/bawan/market_data/mops/monthly_revenue.py
    startLine: 21
    endLine: 45
    digest: sha256:84136deb12621a896c174e6eb28e7d290624ce9c9b0d8325b06796e46ddb533d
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

WHEN a caller queries a company's monthly revenue with a stock code and optional start/end months, THE BAWAN SERVER SHALL return the latest announced month by default, or a validated month range of at most 12 months, each rendered with MOPS revenue items, the month-over-month rate, and the prior-month comparison, marking unannounced months; WHEN given start and end months in YYYYMM form, THE MONTH-RANGE PARSER SHALL expand them into an inclusive list of (year, month) pairs, or return an error message when the format is invalid, the start is after the end, or the span exceeds the 12-month cap.

Derives from twsemcp.tools.mops.monthly-revenue.get-company-monthly-revenue, twsemcp.tools.mops.monthly-revenue.parse-month-range