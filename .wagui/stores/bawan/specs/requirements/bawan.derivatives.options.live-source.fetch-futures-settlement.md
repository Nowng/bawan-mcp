---
id: bawan.derivatives.options.live-source.fetch-futures-settlement
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Fetch the TAIFEX futures settlement price
sources:
  - path: bawan-mcp/bawan/derivatives/options/live_source.py
    startLine: 241
    endLine: 271
    digest: sha256:d00df2900b3ec97629dcff8c47c2b6c6e57a4205f4e31e6d455ecb5c563a1be1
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
---

IF the TAIFEX client is absent, the futures query fails, or no regular-session quote matches the contract month, THEN THE OPTIONS LIVE SOURCE SHALL return None so the caller can degrade to put-call parity; otherwise it returns the matching month's settlement price, falling back to the close price.