---
id: bawan.backtest.ml-predictor
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: ML Predictor
sources:
  - path: bawan-mcp/bawan/backtest/strategies/ml/ml_predictor.py
    startLine: 49
    endLine: 63
    digest: sha256:1d75e6965792b82fc9a7de57fa734318a4b37ea355003fd6e106003416d3e2fd
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/ml_predictor.py
    startLine: 171
    endLine: 216
    digest: sha256:6c285351ab1a7e28eb9ac87b987008cbc892a4eb82dd3b49b6c43d42149a7ab2
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/ml_predictor.py
    startLine: 65
    endLine: 91
    digest: sha256:76990c2b76a0dd447929ecca90c76194f87f0977e19b044610943f8e89f16a6e
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/ml_predictor.py
    startLine: 93
    endLine: 156
    digest: sha256:3c6cc5d6f0e227b69bce3847dbd76033a544003504af34d107c4a1f13033b4ec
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

WHEN the predictor is configured for the random_forest model type, THE ML PREDICTOR SHALL construct a RandomForestClassifier using n_estimators (default 100), max_depth (default 10), and random_state (default 42) from model_params plus any remaining parameters, and IF the model type is unsupported, THEN raise a ValueError; WHEN price data is supplied after training, THE ML PREDICTOR SHALL extract and fill missing features, scale them with the fitted scaler, and RETURN entry signals where the predicted class is 2 with probability above 0.6, and exit signals where the predicted class is 0 or class 1 with probability below 0.4; IF the model is not trained, THEN raise ValueError; WHEN OHLCV data is supplied, THE ML PREDICTOR SHALL extract features via its FeatureExtractor, build a classification target over target_periods ahead using return_threshold, drop rows where either features or target contain NaN, and RETURN the aligned (features, target) pair; WHEN training data is supplied, THE ML PREDICTOR SHALL prepare features and target, IF no valid training rows remain THEN raise ValueError, otherwise create and fit a scaled model, mark itself trained, and RETURN JSON-serializable metrics (train_accuracy, n_samples, n_features, target_distribution, and feature_importance when available); errors are logged and re-raised.

Derives from maverick.backtesting.strategies.ml.ml-predictor.create-model, maverick.backtesting.strategies.ml.ml-predictor.predict, maverick.backtesting.strategies.ml.ml-predictor.prepare-data, maverick.backtesting.strategies.ml.ml-predictor.train