---
id: bawan.macro.analytics.credit-conditions
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Build the credit-conditions dashboard
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 430
    endLine: 476
    digest: sha256:d5d6db036811e263c34104f92663c28776cc855ec9155762ce49103533c9c45b
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests credit conditions, THE CREDIT-CONDITIONS DASHBOARD SHALL report latest values and 3-month directions for total loans, consumer loans, construction loans, M1B, M2 year-over-year growth, and transfer contributions, flagging credit_expanding when loan year-over-year growth is positive and rising and credit_overheating when the loan-growth-minus-M2 gap exceeds 5 percentage points. Missing indicators land in errors rather than aborting the dashboard.