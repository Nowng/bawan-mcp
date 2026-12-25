---
id: bawan.marketdata.etf-monthly-stats
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: ETF Monthly Stats
sources:
  - path: bawan-mcp/bawan/market_data/etf/monthly_stats.py
    startLine: 123
    endLine: 160
    digest: sha256:f436d241955d4e5a705710848a90cc39dffed6fd16ab19b9401c097ebe2ed6ed
    certainty: static
  - path: bawan-mcp/bawan/market_data/etf/monthly_stats.py
    startLine: 91
    endLine: 160
    digest: sha256:9b19f4422040a467a5e6510493153f3fa0523ed8fac6b803903493f0fa46dca5
    certainty: static
  - path: bawan-mcp/bawan/market_data/etf/monthly_stats.py
    startLine: 91
    endLine: 160
    digest: sha256:9b19f4422040a467a5e6510493153f3fa0523ed8fac6b803903493f0fa46dca5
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

WHEN a caller queries ETF monthly statistics with optional code, months (max 24), period, sort key, and limit (max 100), THE BAWAN SERVER SHALL validate the period against the available months (raising a ToolError otherwise), return the per-code monthly history when a code is given, or otherwise rank that month's funds by scale, holders, net flow, or regular-investment amount and RETURN the top-limit lines, or a no-data message when the month has no records; WHEN an ETF code's history is requested, THE BAWAN SERVER SHALL resolve the code to its 基金統編 in the newest month (older months lack 證券代號), walk back up to the requested number of months querying by fund ID, pick the row matching the code or its share class (stopping before the fund existed), and RETURN month-by-month formatted lines from newest to oldest — or not-found / not-yet-published messages; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the ETF monthly statistics tool (with its per-code history helper) with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.etf.monthly-stats.get-etf-monthly-stats, twsemcp.tools.etf.monthly-stats.history, twsemcp.tools.etf.monthly-stats.register-tools