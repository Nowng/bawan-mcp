---
id: bawan.backtest.tools-ml
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Backtest ML Tools
sources:
  - path: bawan-mcp/bawan/backtest/tools_ml.py
    startLine: 81
    endLine: 113
    digest: sha256:ddb4598a2a3b577dc5f3d7fd58cc1efff0a59b4a2adc944ca0ddef8538f01b31
    certainty: static
  - path: bawan-mcp/bawan/backtest/tools_ml.py
    startLine: 116
    endLine: 137
    digest: sha256:a2697ab3f6572f887db730df616fd7f27698612ab70b2e69bce12bbd1b2cf923
    certainty: static
  - path: bawan-mcp/bawan/backtest/tools_ml.py
    startLine: 16
    endLine: 48
    digest: sha256:adfb053e7446b4ad0c31a4a55706e36a6179c2ae67a480a8b37f7a6311847d43
    certainty: static
  - path: bawan-mcp/bawan/backtest/tools_ml.py
    startLine: 51
    endLine: 78
    digest: sha256:4445f260fcd700af92aee890c2d36a3807be5a3211b169b0d4338231029f722e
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

WHEN a caller requests market-regime analysis for a symbol, THE BACKTESTING MCP SERVER SHALL classify bear/sideways/bull regimes through the service using the requested method — hmm (actually a GaussianMixture fit, name kept for backward compatibility), kmeans, or threshold — silently falling back to threshold when history is too short to fit a statistical model, and RETURN per-bar regime assignments whose probabilities are the fitted model's real posterior when one exists, otherwise an honest one-hot, never a fabricated uniform distribution; WHEN a caller requests a strategy ensemble over multiple symbols, THE BACKTESTING MCP SERVER SHALL create and backtest a weighted ensemble of the base strategies through the service using the chosen weighting method, and RETURN the ensemble backtest or an error status; WHEN a caller requests an ML-strategy backtest for a symbol with a model type (ml_predictor, adaptive, ensemble, or regime_aware), train/test ratio, and model parameters, THE BACKTESTING MCP SERVER SHALL run the backtest through the backtesting service and RETURN the result or an error status; WHEN a caller requests ML predictor training for a symbol, THE BACKTESTING MCP SERVER SHALL train the chosen model (default random forest) over the price history through the service, targeting multi-period returns above a threshold, and RETURN the trained model metrics or an error status.

Derives from maverick.backtesting.tools-ml.backtesting-analyze-market-regimes, maverick.backtesting.tools-ml.backtesting-create-strategy-ensemble, maverick.backtesting.tools-ml.backtesting-run-ml-strategy-backtest, maverick.backtesting.tools-ml.backtesting-train-ml-predictor