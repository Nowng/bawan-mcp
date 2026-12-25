---
id: bawan.backtest.ml-regime-aware
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: ML Regime Aware
sources:
  - path: bawan-mcp/bawan/backtest/strategies/ml/regime_aware.py
    startLine: 82
    endLine: 88
    digest: sha256:109be50adf37b3f72079a34936d853f063cb0f5c171a859df7779115478fe5ee
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/regime_aware.py
    startLine: 160
    endLine: 257
    digest: sha256:0ed9de198d4028ee5486c63e8624dd5e3cf34263ae36c07064d3b20caf6dfaa4
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/regime_aware.py
    startLine: 259
    endLine: 321
    digest: sha256:2202113d47453ba2b5dbff2a7055299f5b8434f4de6d459a118db44f4a198ce8
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/regime_aware.py
    startLine: 90
    endLine: 146
    digest: sha256:9381381ebf14f620d408a6a2f7ebedde7604cbf769f16189b2afa38897a42b74
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/regime_aware.py
    startLine: 323
    endLine: 343
    digest: sha256:53e84acabbf97250154e5b483f11b92ae88b22104c6a6615755e5ffe9a33b9d5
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
---

WHEN historical price data is supplied, THE REGIME-AWARE STRATEGY SHALL fit its market regime detector to that data; WHEN price data is supplied, THE REGIME-AWARE STRATEGY SHALL fit only an unfitted detector (never refitting a pre-fitted one, to avoid train/test leakage), then walk the series updating the regime and regenerating signals from the active per-regime strategy whenever the regime or strategy changes; IF data is empty/too short or fitting fails, THEN it falls back to all-False signals or the first strategy's signals, and any error still yields valid all-False Series; WHEN regime analysis is requested, THE REGIME-AWARE STRATEGY SHALL RETURN a report of the current regime, total switches, per-regime counts, average regime durations, the last 50 history records, and the active strategy name; IF no regime history exists, THEN return an empty dictionary; WHEN updated at an index, THE REGIME-AWARE STRATEGY SHALL compute regime probabilities over the detector's lookback window and SWITCH to the most likely regime only when it differs from the current one, its probability meets switch_threshold, and the current regime has lasted at least min_regime_duration bars; it appends a regime history record and RETURNs whether a switch occurred; THE REGIME-AWARE STRATEGY SHALL consider its parameters valid only when at least one regime strategy is mapped, switch_threshold lies within [0, 1], min_regime_duration is non-negative, and every mapped strategy validates itself; otherwise it reports invalid.

Derives from maverick.backtesting.strategies.ml.regime-aware.fit-regime-detector, maverick.backtesting.strategies.ml.regime-aware.generate-signals, maverick.backtesting.strategies.ml.regime-aware.get-regime-analysis, maverick.backtesting.strategies.ml.regime-aware.update-current-regime, maverick.backtesting.strategies.ml.regime-aware.validate-parameters