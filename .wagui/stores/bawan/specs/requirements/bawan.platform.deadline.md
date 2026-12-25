---
id: bawan.platform.deadline
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Bound a block of upstream requests by a budget
sources:
  - path: bawan-mcp/bawan/platform/deadline.py
    startLine: 62
    endLine: 75
    digest: sha256:210ad63de93a7ca50f83254d8b0b134b1a23c1cdddff5a8f81a79a84c0b7b33f
    certainty: static
  - path: bawan-mcp/bawan/platform/deadline.py
    startLine: 45
    endLine: 59
    digest: sha256:19c44c0742a31ebdb49586d7016ebf910cbff8a8410e8a6cb2e6d3feaa5f39b8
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

WHEN a block of upstream work runs inside a time budget, THE BAWAN TIME BUDGET SHALL cap the total time at the given seconds — a nested budget never extends the enclosing one — so requests inside can cut their timeouts or stop; it is usable as a decorator and restores the previous budget afterwards, and WHEN the timeout for the next upstream request is computed, it SHALL return that timeout shortened to what is left of the budget, or RAISE DeadlineExceeded when the budget is used up instead of sending, returning the timeout unchanged when there is no budget.

Derives from twsemcp.utils.deadline.request-timeout, twsemcp.utils.deadline.time-budget