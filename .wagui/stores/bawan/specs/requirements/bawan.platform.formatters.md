---
id: bawan.platform.formatters
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Format and cap list responses for display
sources:
  - path: bawan-mcp/bawan/platform/formatters.py
    startLine: 171
    endLine: 179
    digest: sha256:d6e98f0fd82e298827963d19f97115d8eb2e63f15ae799c293e3b0ad97c42014
    certainty: static
  - path: bawan-mcp/bawan/platform/formatters.py
    startLine: 80
    endLine: 114
    digest: sha256:73643a9a34d09b1ba89c18c0f399a99f387884b761b2f24e91e18c34e58ea291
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

WHEN a list of records is formatted for display, THE BAWAN FORMATTER SHALL say there is no matching data when the list is empty, report the offset out of range when it skips past the last record, and otherwise emit a header with the total count and displayed span, the page's rows rendered by the given (or default) formatter, and a hint pointing to the next offset; WHEN the row-oriented result list exceeds the display limit, it SHALL keep only the first limit rows and return a header note saying only the first rows are shown, the note being empty when nothing was dropped.

Derives from twsemcp.utils.formatters.cap-rows, twsemcp.utils.formatters.format-list-response