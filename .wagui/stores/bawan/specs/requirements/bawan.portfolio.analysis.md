---
id: bawan.portfolio.analysis
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Portfolio Analysis
sources:
  - path: bawan-mcp/bawan/portfolio/analysis.py
    startLine: 275
    endLine: 320
    digest: sha256:2a7451fd608a52bb569888452910910b3c45575a855adb4105819a3a3ee1dbeb
    certainty: static
  - path: bawan-mcp/bawan/portfolio/analysis.py
    startLine: 125
    endLine: 208
    digest: sha256:13cc944923bb4a87e6ceb8da62d1e36eb193115eb94678a242b15b67c9178826
    certainty: static
  - path: bawan-mcp/bawan/portfolio/analysis.py
    startLine: 323
    endLine: 413
    digest: sha256:1e267d9bec392aea3616eac65a051b4ca650766b374c20521b1853d0b47efc5f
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

WHEN a side-by-side comparison is requested, THE ANALYSIS LAYER SHALL resolve days (defaulting to the compare default), fetch padded history, raise ValueError naming any ticker without price data, compute each ticker's comparison block, rank tickers by price change percent and by trend strength, and return the best performer, strongest trend, per-ticker rankings, and an as-of timestamp, with portfolio_context left None for the caller to stamp; WHEN a correlation analysis is requested for normalized tickers, THE ANALYSIS LAYER SHALL resolve days (defaulting to the correlation default), fetch calendar-padded history, and raise ValueError when fewer than 2 tickers have valid Close data, fewer than the configured minimum return rows remain, or any correlation is non-finite. It SHALL then return the correlation matrix, pairs above 0.7 as high-correlation and below -0.3 as potential hedges, the average off-diagonal correlation, a diversification score of (1 - avg) * 100, and a recommendation keyed at 0.3 and 0.5 thresholds, with portfolio_context left None for the caller to stamp; WHEN an ATR-based risk analysis is requested, THE ANALYSIS LAYER SHALL fetch a history_pad_calendar_days lookback and raise ValueError on fetch failure, missing High/Low/Close columns, NaN ATR, non-finite or out-of-range risk_level, non-positive price/ATR/account size, or a non-positive computed stop. It SHALL then size the position with risk_budget = account_size * 1% * (risk_level/100), stop distance = ATR * (2 - risk_factor), shares = min(account_size/price, risk_budget/distance), target = price + 3*ATR*risk_factor, and return position sizing, stop loss, scale-in entry levels at price, price - 0.5*ATR, and price - ATR, targets with a risk-reward ratio, and strategy/horizon classifications by risk level, with existing_position left None for the caller to stamp.

Derives from maverick.portfolio.analysis.compare-tickers, maverick.portfolio.analysis.correlation-analysis, maverick.portfolio.analysis.risk-adjusted-analysis