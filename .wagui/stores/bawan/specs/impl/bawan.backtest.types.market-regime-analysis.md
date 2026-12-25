---
id: bawan.backtest.types.market-regime-analysis
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Define market regime analysis payload
sources:
  - path: bawan-mcp/bawan/backtest/types.py
    startLine: 443
    endLine: 462
    digest: sha256:810da754d85966e001efdd96eea3da98049861ef5685810b42cbb04e8150b4d2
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

Pydantic payload for analyze_market_regimes; method records what was actually used (fit_regimes falls back to "threshold" on insufficient history; "hmm" is a GaussianMixture kept for backward compatibility), alongside regime counts, percentages, average durations, recent history, and switch totals.