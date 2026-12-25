---
id: bawan.derivatives.options.live-source.token-matcher
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Build a contract-token row matcher
sources:
  - path: bawan-mcp/bawan/derivatives/options/live_source.py
    startLine: 100
    endLine: 120
    digest: sha256:72b83113672bbbc8774dec93d8fcfb74e5a62b42cf1b6517f80060a0e9a24c56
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

Returns a predicate that filters option rows by their contract_date token: exact match for YYYYMM (plus the YYYYMMF historical variant), all weekly series for group tokens YYYYMMW/YYYYMMF, and case-insensitive exact match for fully numbered tokens; raises ValueError otherwise.