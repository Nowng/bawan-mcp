---
id: bawan.platform.pagination
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Reject out-of-range limit and offset
sources:
  - path: bawan-mcp/bawan/platform/pagination.py
    startLine: 42
    endLine: 47
    digest: sha256:33855e6cd00de6ac879b11e6f4fb842ee34d0372f5b3484d195171e9db7879a6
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

IF the limit is below 1 or above max_limit, or the offset is negative, THEN THE PAGE SHALL raise InvalidArgument with a Chinese message stating the allowed range and the value received.

Derives from twsemcp.utils.pagination.post-init