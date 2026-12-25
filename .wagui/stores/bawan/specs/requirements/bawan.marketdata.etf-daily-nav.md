---
id: bawan.marketdata.etf-daily-nav
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: ETF Daily NAV
sources:
  - path: bawan-mcp/bawan/market_data/etf/daily_nav.py
    startLine: 78
    endLine: 114
    digest: sha256:1486de2ca1225c047bfddcc40d6edc3d6425c4756d373e3f54c0a7151792e0dc
    certainty: static
  - path: bawan-mcp/bawan/market_data/etf/daily_nav.py
    startLine: 72
    endLine: 114
    digest: sha256:617bdf283e3966b24892cd6d7ca8ef57aa557a9aa6dd7ed10049b57d1b0ad065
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

WHEN a caller queries ETF daily NAV data with optional comma-separated codes, sort key, and limit (max 100), THE BAWAN SERVER SHALL fetch the MIS all-ETF feed with a 30-second cache, return formatted rows for the requested codes noting any not found, or otherwise return a ranked leaderboard (by scale, premium, discount, creation, or redemption) of up to limit ETFs; empty data yields a no-data message; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the ETF daily NAV / premium-discount tool with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.etf.daily-nav.get-etf-daily-nav, twsemcp.tools.etf.daily-nav.register-tools