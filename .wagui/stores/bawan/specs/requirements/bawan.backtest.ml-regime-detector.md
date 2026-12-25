---
id: bawan.backtest.ml-regime-detector
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: ML Regime Detector
sources:
  - path: bawan-mcp/bawan/backtest/strategies/ml/regime_detector.py
    startLine: 334
    endLine: 398
    digest: sha256:5ab2473a37be2c5c53f7a25e51f1016b05689eba47b98e12fecd36d2b1a3b5d4
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/regime_detector.py
    startLine: 134
    endLine: 167
    digest: sha256:42be7b0c832aeb111b195e0638ea791c34f7847ff06e79c989a858a55fc5b0ee
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/regime_detector.py
    startLine: 191
    endLine: 332
    digest: sha256:5a64a0149726ff3f0fc592f45ebe99de747cb0634bba499e058ad0a0b53655ed
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/regime_detector.py
    startLine: 419
    endLine: 465
    digest: sha256:60ea8eca1113480f6aed1117b596c8a4951500e028472026186ce5ba0677f27c
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/regime_detector.py
    startLine: 90
    endLine: 118
    digest: sha256:0921192055f79474b580d3400993322fa3f128739c9a21a34e47267e59045a14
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

WHEN recent data is supplied, THE REGIME DETECTOR SHALL extract features, scale them with the fitted scaler, and RETURN the predicted regime label (0 bear, 1 sideways, 2 bull); IF the detector is unfitted, features are empty or mismatched, the prediction is out of range, or any error occurs, THEN fall back to the threshold classifier so a valid label is always returned; WHEN the rule-based classifier is requested, THE REGIME DETECTOR SHALL classify 2 (bull) when the normalized 20-day slope exceeds +0.001 and 20-day annualized volatility is below 0.25, 0 (bear) when the slope is below -0.001 and volatility exceeds 0.25, otherwise 1 (sideways); IF fewer than 20 bars are supplied, THEN return 1 (sideways); WHEN historical data is fitted, THE REGIME DETECTOR SHALL build overlapping-window features (skipping dimension-inconsistent or non-finite windows), clean NaN/inf, inject small noise into zero-variance features, scale them, and fit the GaussianMixture or KMeans after validating the fitted result; IF data or valid samples are insufficient or fitting fails for any reason, THEN fall back to the threshold method instead of raising; WHEN regime probabilities are requested, THE REGIME DETECTOR SHALL return the fitted model's real predict_proba output when available, or a one-hot vector of the predicted regime otherwise, and RETURN an honest one-hot fallback whenever no genuinely fitted probabilistic model is usable — never a fabricated uniform distribution; WHEN the detector is initialized, THE REGIME DETECTOR SHALL build a GaussianMixture (diagonal covariance, seeded, n_regimes components) for method 'hmm' or a KMeans (lloyd, seeded) for 'kmeans', or no model for 'threshold'; IF the method is unsupported, THEN raise ValueError.

Derives from maverick.backtesting.strategies.ml.regime-detector.detect-current-regime, maverick.backtesting.strategies.ml.regime-detector.detect-regime-threshold, maverick.backtesting.strategies.ml.regime-detector.fit-regimes, maverick.backtesting.strategies.ml.regime-detector.get-regime-probabilities, maverick.backtesting.strategies.ml.regime-detector.initialize-model