---
id: bawan.backtest.reporting.monthly-returns
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compound per-bar returns into a monthly frame
sources:
  - path: bawan-mcp/bawan/backtest/reporting.py
    startLine: 73
    endLine: 94
    digest: sha256:904a84099b040a44d6c51ad748696d2e976329520ec9b6f42d13549cae10925f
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

WHEN per-bar returns are supplied, THE REPORT GENERATOR SHALL compound each calendar month’s returns into a year × month frame, keeping months without data as NaN and returning an empty frame for empty input.