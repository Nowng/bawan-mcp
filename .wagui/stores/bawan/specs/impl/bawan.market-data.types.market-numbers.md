---
id: bawan.market-data.types.market-numbers
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Market numbers payload model
sources:
  - path: bawan-mcp/bawan/market_data/types.py
    startLine: 53
    endLine: 58
    digest: sha256:863696ffe73696f1a1c889a258bee1eda178fca7a94832cc4e4f0c30e51018c3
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

Pydantic model of optional market figures: current price, market cap, enterprise value, shares outstanding, and float shares.