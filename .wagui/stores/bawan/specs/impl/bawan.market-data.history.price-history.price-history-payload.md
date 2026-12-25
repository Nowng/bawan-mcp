---
id: bawan.market-data.history.price-history.price-history-payload
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Build the per-ticker history payload
sources:
  - path: bawan-mcp/bawan/market_data/history/price_history.py
    startLine: 58
    endLine: 64
    digest: sha256:f33fbe45514de1a4c50e9d63cd2e9aab203a2fd26eb5184d728c96555b19f891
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

Serializes a price DataFrame into the tool payload: split-oriented JSON with ISO dates, plus ticker, status success, and record_count fields.