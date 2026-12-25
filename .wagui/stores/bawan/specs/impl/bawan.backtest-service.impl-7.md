---
id: bawan.backtest-service.impl-7
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Implement the export_signals body
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 570
    endLine: 592
    digest: sha256:3338f03c010fe66ede23e4b71b6e260eb539341c05e2fd205236fa093452315a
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

Implements export_signals: resolves dates, merges parameter overrides, fetches the frame, generates the entries signal, coerces non-finite values to 0.0, and emits one record per bar.