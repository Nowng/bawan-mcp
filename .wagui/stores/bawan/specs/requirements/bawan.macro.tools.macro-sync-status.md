---
id: bawan.macro.tools.macro-sync-status
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Report per-source sync status and freshness
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 61
    endLine: 70
    digest: sha256:b9ac20698c516f72d609383f3cb10ac18e80549c751f83b5e5b364280726d509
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

WHEN a caller queries sync status, THE MACRO SYNC STATUS TOOL SHALL return each source's latest sync state, row-count statistics, and last-success time from the local cache so data freshness can be judged before syncing.