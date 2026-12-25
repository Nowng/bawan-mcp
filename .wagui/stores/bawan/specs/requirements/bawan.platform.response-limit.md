---
id: bawan.platform.response-limit
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Cap tool reply size with truncation notice
sources:
  - path: bawan-mcp/bawan/platform/response_limit.py
    startLine: 22
    endLine: 31
    digest: sha256:84c7ad22579d8a1e2559a1567b75e797090be46f77d6dd768b4de2e06a32c656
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

IF a serialized reply of a limited text tool (all tools by default) exceeds max_size bytes, THEN THE RESPONSE-LIMIT MIDDLEWARE SHALL keep the leading text cut at a UTF-8 boundary and append the localized truncation notice, while error replies are raised rather than truncated.

Derives from twsemcp.toolkit.response-limit.response-limit