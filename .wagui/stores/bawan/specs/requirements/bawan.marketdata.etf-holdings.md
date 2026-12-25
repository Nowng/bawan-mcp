---
id: bawan.marketdata.etf-holdings
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: ETF Holdings
sources:
  - path: bawan-mcp/bawan/market_data/etf/holdings.py
    startLine: 74
    endLine: 131
    digest: sha256:60c08f183a71dde51c5203f08cb47e92707be1b7027906b4c202e23eace04ea9
    certainty: static
  - path: bawan-mcp/bawan/market_data/etf/holdings.py
    startLine: 68
    endLine: 131
    digest: sha256:e3d1c1479d5d9e1cee074d5a93c9b2481c806e6d60c430e44f5ebebe5ffdd527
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

WHEN a caller queries ETF holdings by code with an optional period and quarterly flag, THE BAWAN SERVER SHALL reject empty codes and periods outside the available months, resolve the ETF's SITCA fund name and class from the latest statement (or the period-appropriate name by fund ID for past periods, since funds get renamed), match the fund's holdings rows by exact normalized fund name, and RETURN ranked holdings with the total NAV percentage — or explanatory no-data messages for futures ETFs, foreign-currency class codes, and newly listed ETFs; a changed SITCA column layout raises a ValueError; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the ETF holdings (constituents) tool with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.etf.holdings.get-etf-holdings, twsemcp.tools.etf.holdings.register-tools