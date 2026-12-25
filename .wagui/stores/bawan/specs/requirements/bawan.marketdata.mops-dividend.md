---
id: bawan.marketdata.mops-dividend
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Query company dividend distribution history
sources:
  - path: bawan-mcp/bawan/market_data/mops/dividend.py
    startLine: 70
    endLine: 118
    digest: sha256:83e247bb7aa356d9eb2b0331bde90491137cbb0bdaabb5cffde13ce37834c1f1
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

WHEN a caller queries a company's dividend distribution from MOPS with a company code, optional ROC/AD start and end years (default last two resolutions, span capped at 10 years), and a year basis (dividend year or board-resolution year), THE BAWAN SERVER SHALL POST the t05st09_2 query and return per-distribution resolution progress, period, meeting dates, net profit, cash and stock dividends for common and special stock, or a not-found message when no data exists.

Derives from twsemcp.tools.mops.dividend.get-company-dividend