---
id: bawan.macro.analytics.term-structure
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Build the term-structure dashboard
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 352
    endLine: 414
    digest: sha256:400c2e9b94046a08cd9a215fb5399f902ac0340f8d093b0d4c310d7fa5a6defa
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

WHEN a caller requests the interest-rate term structure, THE TERM-STRUCTURE DASHBOARD SHALL assemble the curve from the policy call rate, overnight rate, commercial-paper rate, bank lending rate, and 10-year government bond yield with year-over-year changes, and report the date-aligned 10Y-minus-overnight spread with its history point count and percentile rank, flagging inversion (negative spread) and extreme compression (percentile <= 5) as documented signals. Missing legs land in errors rather than aborting the dashboard.