---
id: bawan.backtest.ml-online-features
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: ML Online Features
sources:
  - path: bawan-mcp/bawan/backtest/strategies/ml/online_features.py
    startLine: 141
    endLine: 166
    digest: sha256:181f6fca11cc6f79529e34df8c18e23a55a463b37d95fd332fce8fa18c8594cd
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/online_features.py
    startLine: 26
    endLine: 139
    digest: sha256:75bd3a85e7dee13e349bdd0a2c1bc6c4f5a78bb103e1f5cfba622c3d8070d7fd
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

WHEN a target is needed at index idx, THE ONLINE FEATURES MIXIN SHALL compute the forward close-to-close return over forward_periods and RETURN 2 (buy) if it exceeds +2%, 0 (sell) if it is below -2%, otherwise 1 (hold); IF fewer than forward_periods bars remain, THEN return 1 (hold) as the default; WHEN feature extraction is requested at a given end index, THE ONLINE FEATURES MIXIN SHALL build a fixed-length feature vector over the trailing feature_window (return statistics, price/SMA ratios, volatility ratio, and volume ratios with neutral defaults when data is insufficient), enforce consistency against the previously learned expected_feature_count, replace any non-finite values with defaults, and RETURN an empty array when data is too small, inconsistent, or extraction fails.

Derives from maverick.backtesting.strategies.ml.online-features.create-target, maverick.backtesting.strategies.ml.online-features.extract-features