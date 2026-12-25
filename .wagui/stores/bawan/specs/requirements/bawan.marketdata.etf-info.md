---
id: bawan.marketdata.etf-info
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: ETF Info
sources:
  - path: bawan-mcp/bawan/market_data/etf/info.py
    startLine: 97
    endLine: 150
    digest: sha256:479fa48ac0a5fac9a60c9590ce66af3d7c8b696c2ab22ca2a727ad34129119f4
    certainty: static
  - path: bawan-mcp/bawan/market_data/etf/info.py
    startLine: 51
    endLine: 150
    digest: sha256:80c50efb7678afa8511ae2c11d235351e9f9c0e9f10fb62c59f5c01bad5ca204
    certainty: static
  - path: bawan-mcp/bawan/market_data/etf/info.py
    startLine: 69
    endLine: 93
    digest: sha256:a3d6341950fbf1efaea9612f3f8f10d05d4e7b4459df63e977149305d76d98b5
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

WHEN a caller queries ETF basic information with an optional code, issuer, category, keyword, limit, and offset, THE BAWAN SERVER SHALL return the full single-ETF report when a code is given, or otherwise build a list from SITCA records supplemented with TWSE t187ap47_L rows (covering futures-trust and foreign-currency codes SITCA lacks), filter it by the keyword matchers, sort by code, and RETURN the paginated list; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the ETF basic-info tool with the MCP instance and wire its SITCA, TWSE openapi, and TPEx source helpers, using an injected API client or a singleton API client; WHEN a single ETF code is looked up, THE BAWAN SERVER SHALL gather its records from SITCA (manager, inception, category, index, distribution), TWSE t187ap47_L (fund metadata minus the 出表日期 field), and TPEx (fees and trading rules), and RETURN a combined report or a not-found message when no source has the code.

Derives from twsemcp.tools.etf.info.get-etf-info, twsemcp.tools.etf.info.register-tools, twsemcp.tools.etf.info.single