---
id: bawan.backtest.ml-online-learning
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: ML Online Learning
sources:
  - path: bawan-mcp/bawan/backtest/strategies/ml/online_learning.py
    startLine: 246
    endLine: 319
    digest: sha256:9fd665034f008f4588e94992807f56f8e245ba2ddc26f03e21944d0fc4ef7a2a
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/online_learning.py
    startLine: 111
    endLine: 178
    digest: sha256:ff2ceff043df8ad34e81034e7ee26c3b520717589820bcf38ecd52a304ad7ccd
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/online_learning.py
    startLine: 79
    endLine: 97
    digest: sha256:a655cf5dca486c271a10e603bb1802abaf2052b7a88bbd6f9506d25cd90924f1
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/ml/online_learning.py
    startLine: 180
    endLine: 244
    digest: sha256:aec208c8b70f9f8afd5010eac87d5fe3ea02af30258c39d633c6052d86c13cc9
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

WHEN price data is supplied, THE ONLINE LEARNING STRATEGY SHALL walk the series from max(feature_window, initial_training_period + 10), updating the model as it goes, and SET entry signals where the prediction is buy (2) and exit signals where it is sell (0), but only when the prediction confidence meets confidence_threshold (using predict_proba, a sigmoid-style decision-function fallback, or a 0.6 default); IF the data is too short, THEN return all-False signal Series, and per-point prediction errors are skipped; WHEN the current index reaches the initial training period, THE ONLINE LEARNING STRATEGY SHALL collect feature/target examples over the trailing historical window (reserving the last 10 bars), fit a StandardScaler and the model only when at least min_training_samples exist and at least two classes are present, mark itself trained, and RETURN True; otherwise it returns False without training; WHEN the model type is sgd, THE ONLINE LEARNING STRATEGY SHALL create an SGDClassifier configured for incremental learning (log_loss, adaptive learning rate with eta0=0.01, random_state=42, warm_start=True, alpha=0.01) and leave the scaler unset until first fit; IF the model type is unsupported, THEN raise ValueError; WHEN new data arrives, THE ONLINE LEARNING STRATEGY SHALL perform initial batch training if not yet trained, otherwise apply an incremental partial_fit update every update_frequency bars over recent examples (skipping when fewer than 2 samples); IF a partial_fit fails, THEN reset the training flags so re-initialization can be attempted.

Derives from maverick.backtesting.strategies.ml.online-learning.generate-signals, maverick.backtesting.strategies.ml.online-learning.initial-training, maverick.backtesting.strategies.ml.online-learning.initialize-model, maverick.backtesting.strategies.ml.online-learning.update-model