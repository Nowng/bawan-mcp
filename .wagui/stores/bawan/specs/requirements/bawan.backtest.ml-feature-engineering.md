---
id: bawan.backtest.ml-feature-engineering
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: ML Feature Engineering
sources:
  - path: bawan-mcp/bawan/backtest/strategies/ml/feature_engineering.py
    startLine: 309
    endLine: 331
    digest: sha256:4d29346eaaa357023021aaf543804d952161f375737f910de1ecffed8f05e9ee
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/feature_engineering.py
    startLine: 333
    endLine: 425
    digest: sha256:e1d91bae9d658a9c60a7eb7dda7d4332529ac06fdf05466175711c633a7bfa83
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/feature_engineering.py
    startLine: 250
    endLine: 307
    digest: sha256:d61e0adba01f79daef2dbd4464732402f19519b646aeb410f8d3664cba881ff1
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/feature_engineering.py
    startLine: 54
    endLine: 109
    digest: sha256:78603aab8924b92057b62ad55b287f55789259033a8f0516bc4f98f0a0845e74
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/feature_engineering.py
    startLine: 201
    endLine: 248
    digest: sha256:5e29741c0f2c894dc6bc30b75be068dfb01f51689bbe68516cb2381c889abfa2
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/feature_engineering.py
    startLine: 111
    endLine: 199
    digest: sha256:86d7b752283cb95e87bcc8e2347eb7f5d5f33e50cd888b9f7ce0893064092dfd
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

WHEN a target variable is requested, THE FEATURE EXTRACTOR SHALL classify each bar by the forward return over forward_periods bars (default 5): 2 (buy) when it exceeds the threshold (default 0.02), 0 (sell) when it falls below the negated threshold, and 1 (hold) otherwise; WHEN the full feature set is requested, THE FEATURE EXTRACTOR SHALL return an empty frame for None/empty input, concatenate the price, technical, statistical, and microstructure extracts each guarded individually so IF an extractor fails THEN THE SYSTEM SHALL log a warning and continue with the rest, and fall back to a minimal returns/close frame when nothing extracts successfully; results are forward-filled, zero-filled for warmup rows, and infinite values replaced with 0, while a critical error returns the minimal fallback instead of raising; WHEN microstructure features are extracted, THE FEATURE EXTRACTOR SHALL compute a high-low spread proxy over the mid price (default 0.02), Amihud illiquidity as absolute return over volume (0.0 without volume), a typical/weighted price, the overnight open gap versus the prior close, and close-to-high/close-to-low ratios, each falling back to neutral values when the required columns are missing; WHEN price features are extracted from OHLCV data, THE FEATURE EXTRACTOR SHALL compute high/low, close/open, spread, return, and log-return features with safe division and neutral fallbacks (ratio 1.0, spread 0.0) when columns are missing, and derive volume ratio, price-volume, and volume-return features from the 20-bar volume mean with zero/neutral fallbacks when volume is absent; WHEN statistical features are extracted, THE FEATURE EXTRACTOR SHALL compute per-lookback-period rolling short/long volatility and their ratio (safe-divided, neutral 1.0), rolling skewness and kurtosis of returns, rolling high/low close ratios (neutral 1.0 without high/low columns), and momentum and rate-of-change ratios, all on the close series; WHEN technical features are extracted, THE FEATURE EXTRACTOR SHALL compute SMA/EMA close ratios and SMA-EMA differences for every lookback period, RSI with 30/70 oversold/overbought flags (first rsi_period-1 rows forced NaN), MACD line/signal/histogram and a bullish flag, Bollinger band position and squeeze (zero-width guarded), a 14-period stochastic %K/%D that masks a zero price range with epsilon, and ATR with a close-relative ratio defaulting to 0.02, using neutral fallback values whenever the needed columns are missing.

Derives from maverick.backtesting.strategies.ml.feature-engineering.create-target-variable, maverick.backtesting.strategies.ml.feature-engineering.extract-all-features, maverick.backtesting.strategies.ml.feature-engineering.extract-microstructure-features, maverick.backtesting.strategies.ml.feature-engineering.extract-price-features, maverick.backtesting.strategies.ml.feature-engineering.extract-statistical-features, maverick.backtesting.strategies.ml.feature-engineering.extract-technical-features