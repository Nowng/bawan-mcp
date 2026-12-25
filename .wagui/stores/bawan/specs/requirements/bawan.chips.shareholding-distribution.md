---
id: bawan.chips.shareholding-distribution
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch shareholding distribution or weekly trend
sources:
  - path: bawan-mcp/bawan/chips/shareholding_distribution.py
    startLine: 167
    endLine: 182
    digest: sha256:cc7828a55ac6cc9382b70d9f2d5a7a612f6d3ad127ae30f40f8f89d83e9b53eb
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

WHEN a caller queries a security's TDCC shareholding distribution (weeks=1 default, up to 13), THE BAWAN SERVER SHALL return the latest week's full 17-level table with people/shares/percent and big/small-holder summary, OR for weeks greater than 1 a newest-first weekly trend of 1000-張大戶, 400-張以上, and 10-張以下 holders with week-over-week changes; IF the security has no data it SHALL report that no distribution data was found.

Derives from twsemcp.tools.tdcc.shareholding-distribution.get-shareholding-distribution