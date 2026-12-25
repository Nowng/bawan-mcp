---
id: bawan.chips.block-trades-detail
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Block Trades Detail
sources:
  - path: bawan-mcp/bawan/chips/block_trades_detail.py
    startLine: 20
    endLine: 73
    digest: sha256:0b62be313a033eb8b5439d566492f4e90ea93f019dc9d6d4711e54339d80bc7d
    certainty: static
  - path: bawan-mcp/bawan/chips/block_trades_detail.py
    startLine: 14
    endLine: 73
    digest: sha256:cb196df3ad1cc247b2e190ee7f3d07e990629b9fef2d6f13b5cadda78cd889f0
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

WHEN a caller queries block trade (鉅額交易) detail for a required trading date with optional stock code and name keyword filters and pagination, THE BAWAN SERVER SHALL fetch the BFIAUU per-transaction block trade table — filtering stock_no/name locally since the source does not support server-side filtering — and return one line per trade (code, name, trade kind with settlement period until 2011-12-16, price, volume, value) with paging hints, or not-found messages for a non-trading day or no matches; the gateway's closing 總計 totals row is excluded from results; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the block trade daily detail tool (get_block_trades_detail) with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.history.block-trades-detail.get-block-trades-detail, twsemcp.tools.history.block-trades-detail.register-tools