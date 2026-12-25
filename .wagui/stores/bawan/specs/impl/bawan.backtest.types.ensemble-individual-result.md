---
id: bawan.backtest.types.ensemble-individual-result
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Define ensemble individual result payload
sources:
  - path: bawan-mcp/bawan/backtest/types.py
    startLine: 478
    endLine: 480
    digest: sha256:81d873c5e688a79db72736863b6d000cf07daba5250558603087493f22fedfde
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

Pydantic payload pairing one symbol with its EnsembleMemberResult inside create_strategy_ensemble's individual_results list.