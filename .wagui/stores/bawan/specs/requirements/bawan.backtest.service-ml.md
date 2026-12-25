---
id: bawan.backtest.service-ml
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Backtest ML Service
sources:
  - path: bawan-mcp/bawan/backtest/service_ml.py
    startLine: 240
    endLine: 319
    digest: sha256:b7b4e716305d41004a35eadf14b0a4fd519ccaa90d1e8ebb15789440f4be6f46
    certainty: static
  - path: bawan-mcp/bawan/backtest/service_ml.py
    startLine: 323
    endLine: 428
    digest: sha256:1f34083c09d0eb4c0a0c3caed6517fd643a08ebbd254d71231ee4c3f356a5127
    certainty: static
  - path: bawan-mcp/bawan/backtest/service_ml.py
    startLine: 68
    endLine: 187
    digest: sha256:eae46afb572c0bad911d80d46091e4ead8d1c832ffe0483dd39dd5d9a5caeb85
    certainty: static
  - path: bawan-mcp/bawan/backtest/service_ml.py
    startLine: 191
    endLine: 236
    digest: sha256:9c7f0faa653e7fdb74b459985743983b7aecaadcafdaa3725885de5d929ec17c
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

WHEN an analyze_market_regimes request arrives, THE BACKTESTING SERVICE SHALL fetch enough history (at least lookback_period + 50 points, 365-day default range), fit a MarketRegimeDetector, walk rolling windows to build a regime history, and RETURN regime counts, percentages, average durations, the last 20 history entries, and the switch count, using the hardcoded Bear/Sideways/Bull regime-name mapping preserved from legacy; WHEN a create_strategy_ensemble request arrives, THE BACKTESTING SERVICE SHALL build real template-strategy members (default sma_cross, rsi, macd), wrap them in a StrategyEnsemble, process at most five symbols sequentially (skipping fetch failures, insufficient history, and the symbol limit), backtest each with the engine, and RETURN aggregate return/trade metrics plus final weights and skipped-symbol reasons; an empty result raises ValueError; WHEN an ML-strategy backtest request arrives, THE BACKTESTING SERVICE SHALL fetch at least 200 data points over the 730-day default range, split them train/test by train_ratio (requiring 100 training and 50 test rows), build the requested strategy (ml_predictor, adaptive/online_learning, ensemble, or regime_aware), generate signals on the test data, run the engine, and RETURN an MLBacktestResult with training metadata plus any feature-importance, regime, or weight analyses the strategy exposes; unsupported strategy types or insufficient data raise ValueError; WHEN a train_ml_predictor request arrives, THE BACKTESTING SERVICE SHALL fetch at least 200 data points over the 730-day default range, train an MLPredictor of the requested model type with the given target periods and return threshold, and RETURN an MLTrainingResult describing the period, data size, model parameters, and training metrics.

Derives from maverick.backtesting.service-ml.analyze-market-regimes, maverick.backtesting.service-ml.create-strategy-ensemble, maverick.backtesting.service-ml.run-ml-strategy-backtest, maverick.backtesting.service-ml.train-ml-predictor