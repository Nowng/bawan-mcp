---
id: bawan.backtest.analysis
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Backtest Analysis
sources:
  - path: bawan-mcp/bawan/backtest/analysis.py
    startLine: 162
    endLine: 209
    digest: sha256:ec0b7146f337f03f22f29ea25b242ba75105e5148dfaec6aa3f3795958f24c99
    certainty: static
  - path: bawan-mcp/bawan/backtest/analysis.py
    startLine: 316
    endLine: 328
    digest: sha256:c67bb2baf0b235439ab44540619600687fc5ac1378a7267f207ed8779e255989
    certainty: static
  - path: bawan-mcp/bawan/backtest/analysis.py
    startLine: 131
    endLine: 159
    digest: sha256:30594552de588cb09f622c62e12e8cbf8540db0de9b5b6523dd43a2a57b66382
    certainty: static
  - path: bawan-mcp/bawan/backtest/analysis.py
    startLine: 344
    endLine: 386
    digest: sha256:daf2d79e2ff28d71454e104025d181db4c4aa1663b83e5f2837ee1e59a46c0b0
    certainty: static
  - path: bawan-mcp/bawan/backtest/analysis.py
    startLine: 331
    endLine: 341
    digest: sha256:ed947d82dbc505b274c759b0176219a804c0f8a3c78c8789abb5482968d3ca40
    certainty: static
  - path: bawan-mcp/bawan/backtest/analysis.py
    startLine: 389
    endLine: 404
    digest: sha256:1ec9b1a92bf8a4a8fe36dbddf4a3175a93fa3b5d4f54e6b95ea2a782bd17fa27
    certainty: static
  - path: bawan-mcp/bawan/backtest/analysis.py
    startLine: 256
    endLine: 286
    digest: sha256:3cf03f15840924945ac211b038990500e67cf675079deda8dc3522a9157e9e3b
    certainty: static
  - path: bawan-mcp/bawan/backtest/analysis.py
    startLine: 289
    endLine: 313
    digest: sha256:72a0321decbc3ed39f5621082071874482726141f680f620235566455a0057de
    certainty: static
  - path: bawan-mcp/bawan/backtest/analysis.py
    startLine: 57
    endLine: 128
    digest: sha256:b4883f548b835b0e9753812f05e90c44a99cd89ccc545e8487b9f8160b872190
    certainty: static
  - path: bawan-mcp/bawan/backtest/analysis.py
    startLine: 212
    endLine: 233
    digest: sha256:b00a2baecbf41280abfe44e25c7a13145eb286546b33c952a1a0a239151725ba
    certainty: static
  - path: bawan-mcp/bawan/backtest/analysis.py
    startLine: 236
    endLine: 253
    digest: sha256:165ed913885ae4d99583b4c83bb41468f4d665d52cb11b9b05c492a4c94d4226
    certainty: static
  - path: bawan-mcp/bawan/backtest/analysis.py
    startLine: 407
    endLine: 474
    digest: sha256:9314835120fff57b50a6fe4fd297d6858aea6aaddc54e1a6231810cc9d7b4a3e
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

WHEN trades are analyzed, THE ANALYSIS SHALL return a 'No trades' quality record for an empty trade list, and otherwise classify frequency from the total trade count and quality from win rate with profit factor or no-losses conditions (Excellent at win rate 0.60 or above with profit factor 1.5 or more or no losses, Good at 0.50 or above with 1.2 or more or no losses, Average at 0.40 or above, else Poor), RETURNING the full TradeQuality record; WHEN a BacktestResult is analyzed, THE ANALYSIS SHALL return a BacktestAnalysis combining the performance grade, risk assessment, trade quality, strengths, weaknesses, recommendations, and narrative summary of its metrics and trades; WHEN metrics are risk-assessed, THE ANALYSIS SHALL classify the risk level from the absolute maximum drawdown (Very High above 0.40, High above 0.30, Medium above 0.20, Low-Medium above 0.10, else Low) and RETURN a RiskAssessment with drawdown, Sortino, Calmar, and recovery metrics, risk-adjusted return as Sortino when positive else Sharpe, and downside protection Good, Moderate, or Poor by Sortino thresholds; WHEN backtest results are compared, THE ANALYSIS SHALL raise ValueError for an empty result list, build one graded comparison row per result, rank them by Sharpe ratio descending, and RETURN the rankings plus the best overall, best return, best Sharpe, smallest drawdown, and best win rate rows with a summary; WHEN a comparison summary is generated, THE ANALYSIS SHALL name the best-performing strategy with its Sharpe ratio and total return, and note how many other tested strategies it outperformed; WHEN a Monte Carlo summary is generated, THE ANALYSIS SHALL state the expected return, probability of profit, and 95% Value at Risk, then append a verdict clause (strong probabilistic edge at profit probability 0.8 or above with expected return above 0.10, positive expectancy at 0.6 or above with positive expected return, else may not have sufficient edge for live trading); WHEN recommendations are generated, THE ANALYSIS SHALL list improvement recommendations triggered by metric thresholds (drawdown above 0.25, win rate below 0.45, fewer than 20 or more than 200 trades, risk-reward below 1.5, profit factor below 1.2, Sharpe below 1.0, and a Kelly-sized position when 0 < Kelly < 0.25), or 'Strategy performing well, consider live testing' when none apply; WHEN a narrative summary is generated, THE ANALYSIS SHALL describe total return, Sharpe ratio, maximum drawdown, win rate, and trade count, then append a verdict clause by Sharpe and drawdown bands (excellent, good, moderate, or needs significant improvement before live trading); WHEN backtest metrics are graded, THE ANALYSIS SHALL score them on a 100-point rubric weighting Sharpe 30, total return 25, win rate 20, maximum drawdown 15, and profit factor 10, and RETURN an A-F letter grade (A at 90 or above, B at 80, C at 70, D at 60, F below); WHEN metrics are examined for strengths, THE ANALYSIS SHALL list the strength statements whose thresholds are met (Sharpe 1.5 or above, win rate 0.60 or above, drawdown 0.15 or below, no losses or profit factor 1.5 or above, Sortino 2.0 or above, Calmar 1.0 or above, recovery factor 3.0 or above, total return 0.30 or above), or 'Consistent performance' when none apply; WHEN metrics are examined for weaknesses, THE ANALYSIS SHALL list the weakness statements whose thresholds are crossed (Sharpe below 0.5, win rate below 0.40, drawdown above 0.30, profit factor below 1.0, fewer than 10 trades, negative Sortino, negative total return), or 'Room for optimization' when none apply; WHEN trades are Monte Carlo simulated, THE ANALYSIS SHALL raise ValueError for an empty trade list, bootstrap-resample the trades' returns num_simulations times using a private seeded RNG so determinism never depends on global state, compute each simulation's compounded total return and maximum drawdown, and RETURN expected return and drawdown with standard deviations and percentiles at the requested confidence levels, probability of profit, the positional first-level VaR, and a summary.

Derives from maverick.backtesting.analysis.analyze-trades, maverick.backtesting.analysis.analyze, maverick.backtesting.analysis.assess-risk, maverick.backtesting.analysis.compare-strategies, maverick.backtesting.analysis.generate-comparison-summary, maverick.backtesting.analysis.generate-mc-summary, maverick.backtesting.analysis.generate-recommendations, maverick.backtesting.analysis.generate-summary, maverick.backtesting.analysis.grade-performance, maverick.backtesting.analysis.identify-strengths, maverick.backtesting.analysis.identify-weaknesses, maverick.backtesting.analysis.monte-carlo-simulation