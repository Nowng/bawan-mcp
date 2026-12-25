---
id: bawan.marketdata.other-tools
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Other Market Data Tools
sources:
  - path: bawan-mcp/bawan/market_data/market/simple.py
    startLine: 83
    endLine: 90
    digest: sha256:864b2ade0361f5ccc5ece8e3e62c382fdbbe22b1c99f0dc327c74b38e35b4602
    certainty: static
  - path: bawan-mcp/bawan/market_data/market/simple.py
    startLine: 94
    endLine: 107
    digest: sha256:1f05beb9a84b7bc55b8e2db049385a65d946c5f39e1e21d7e9ca9729be32836a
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

WHEN a caller requests the central-depository bond interest-redemption data, THE BAWAN SERVER SHALL fetch the BFI61U exchange report and return a list response with the standard name, code, and starting-date columns, or report that no data exists; WHEN a caller requests the market holiday schedule, THE BAWAN SERVER SHALL fetch the holiday schedule endpoint and render each entry as a date, weekday, name, and description line, defaulting missing fields, or report that no data exists.

Derives from twsemcp.tools.other.get-central-depository-bond-redemption, twsemcp.tools.other.get-market-holiday-schedule