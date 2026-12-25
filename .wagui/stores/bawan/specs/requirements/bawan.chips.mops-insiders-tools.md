---
id: bawan.chips.mops-insiders-tools
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: MOPS Insiders Tools
sources:
  - path: bawan-mcp/bawan/chips/insiders.py
    startLine: 52
    endLine: 84
    digest: sha256:699784e9997c83518961ab08eff1d423063a72223415f1b72d61771b5f44ceb6
    certainty: static
  - path: bawan-mcp/bawan/chips/insiders.py
    startLine: 88
    endLine: 122
    digest: sha256:320158670362c51165d0b8a9b57cc21fd6253315ed5240b877e0b49bceb202ff
    certainty: static
  - path: bawan-mcp/bawan/chips/insiders.py
    startLine: 35
    endLine: 44
    digest: sha256:a0444e6af3180230c9dc514d4abc0ede52eab0e275e747cef101c89f8e291ed1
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

WHEN a caller queries a company's director, supervisor, manager, and major-shareholder holdings with an optional ROC/AD year and month (default latest month), THE BAWAN SERVER SHALL return per-insider title, name, shares at election and currently, pledged shares and ratio, plus per-category holding totals capped at 200 rows, or a not-found message when no report exists; WHEN a caller queries a company's insiders' monthly shareholding changes with an optional ROC/AD year and month and an only_changed flag (default true), THE BAWAN SERVER SHALL return each filer's identity, share type, last- and this-month holdings, and nonzero increases/decreases (market trades, other causes, private placements, trusts, pledges), listing only changed filers unless only_changed is false, capped at 200 rows, or a not-found message when no report exists; IF only one of year and month is given, THEN THE BAWAN SERVER SHALL raise a ToolError requiring both or neither; otherwise it SHALL return the (ROC year, month) pair to query — (None, None) for the latest month — validating that month is 1–12.

Derives from twsemcp.tools.mops.insiders.get-company-board-shareholdings, twsemcp.tools.mops.insiders.get-company-insider-holding-changes, twsemcp.tools.mops.insiders.period