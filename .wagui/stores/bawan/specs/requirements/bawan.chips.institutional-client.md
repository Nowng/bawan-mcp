---
id: bawan.chips.institutional-client
type: requirement
ears: unwanted
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Parse a published share count
sources:
  - path: bawan-mcp/bawan/sources/institutional.py
    startLine: 64
    endLine: 69
    digest: sha256:0c9c87a40642b7bcc89b5ad46dadef7c6a340de6c3bdc4b903b063fba1a0081a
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

IF a published share-count cell (e.g. "-1,234,000") does not parse as an integer, THEN THE BAWAN SERVER SHALL raise UpstreamFormatError, because such a cell means the source layout changed; otherwise it returns the count as an int.

Derives from twsemcp.sources.institutional.shares