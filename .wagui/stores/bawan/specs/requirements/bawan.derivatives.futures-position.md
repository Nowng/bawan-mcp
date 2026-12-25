---
id: bawan.derivatives.futures-position
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch institutional futures/options split positions
sources:
  - path: bawan-mcp/bawan/derivatives/taifex/futures_position.py
    startLine: 38
    endLine: 65
    digest: sha256:da1a438d283680d02d293fe7bb6755312dcedf33eed3d2963b19bceed8915ab6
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

WHEN a caller requests the three major institutional investors' (dealers, investment trusts, foreign and mainland investors) futures and options split trading for a date or range, THE BAWAN SERVER SHALL fetch the period via the TAIFEX institutional-split source defaulting to the latest trading day, enforce a 92-day span cap and a 300-row output cap, and RETURN per-day, per-identity futures and options long/short/net lots, contract values, and open interest; IF the API fails it SHALL raise a ToolError, and IF no rows exist it SHALL report that the range may exceed the ~3-year retention.

Derives from twsemcp.tools.taifex.futures-position.get-futures-institutional