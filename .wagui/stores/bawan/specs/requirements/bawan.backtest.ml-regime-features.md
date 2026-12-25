---
id: bawan.backtest.ml-regime-features
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Extract robust regime detection features
sources:
  - path: bawan-mcp/bawan/backtest/strategies/ml/regime_features.py
    startLine: 21
    endLine: 181
    digest: sha256:546c9c0bb240464d2c2c284c97da764a6111bc8ea94c67b5f223b7341f50be95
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

WHEN regime features are extracted from price data, THE FEATURE EXTRACTOR SHALL build a fixed-layout vector of return statistics (mean, std, skew, kurtosis over 5/10/20-bar windows), trend strength and momentum relative to the 20-bar SMA, volatility-regime and capped volatility-level measures, volume trend/surge indicators, and a high-low range regime, substituting neutral defaults wherever data is insufficient; IF the input is empty, too short, lacks a close column, or extraction fails, THEN return an empty array.

Derives from maverick.backtesting.strategies.ml.regime-features.extract-regime-features