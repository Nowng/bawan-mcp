---
id: bawan.platform.date-helper
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Return today in the Taipei timezone
sources:
  - path: bawan-mcp/bawan/platform/date_helper.py
    startLine: 16
    endLine: 21
    digest: sha256:2f80455ed7015248a5aedd5828e33d170abefd570de5fe4b04c15055c8aa4de3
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

WHEN the current date is requested, THE DATE HELPER SHALL return today's date at midnight in the Taipei timezone (UTC+8), regardless of the server's own timezone.

Derives from twsemcp.utils.date-helper.taipei-today