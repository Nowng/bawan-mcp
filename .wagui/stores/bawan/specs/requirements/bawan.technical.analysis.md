---
id: bawan.technical.analysis
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Technical Analysis
sources:
  - path: bawan-mcp/bawan/technical/analysis.py
    startLine: 204
    endLine: 262
    digest: sha256:bc380b80a1eaa5c52bace0938be4bcd13ceded3f68d40a693a49274b5a671fb5
    certainty: static
  - path: bawan-mcp/bawan/technical/analysis.py
    startLine: 110
    endLine: 155
    digest: sha256:c54d0e3cee0473a7dd33c43447fa8cb4b60c42df2f02aa4982c472be2d3d9ea2
    certainty: static
  - path: bawan-mcp/bawan/technical/analysis.py
    startLine: 79
    endLine: 107
    digest: sha256:68688f3f190a99c26b73d017221c48836b8c94aa0d5b2ee085319a00c63b261c
    certainty: static
  - path: bawan-mcp/bawan/technical/analysis.py
    startLine: 158
    endLine: 201
    digest: sha256:0ce1277a2d93622c71bb44d5d34dbd4fb9829aa9417f7fc18f49709302a338de
    certainty: static
  - path: bawan-mcp/bawan/technical/analysis.py
    startLine: 331
    endLine: 372
    digest: sha256:cba9a4009dbded109cc5aa6732eeed75c9e8e2186d5ef48674f69a2bd94f2c31
    certainty: static
  - path: bawan-mcp/bawan/technical/analysis.py
    startLine: 265
    endLine: 318
    digest: sha256:c7e597a9b011b01b88724673ec4186e06f7ac126acbe7bdd861753e8193675b0
    certainty: static
  - path: bawan-mcp/bawan/technical/analysis.py
    startLine: 397
    endLine: 457
    digest: sha256:5b9bd91555fcba89601dc2c10e49a32972dc1fd90221e84019e3aab277c05096
    certainty: static
  - path: bawan-mcp/bawan/technical/analysis.py
    startLine: 375
    endLine: 394
    digest: sha256:f710e0a6a14cd51a56320a8b9c9bcdafea6d1c32bf9bb899b1ed7092cdb98c1b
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

WHEN a prepared frame carries Bollinger Band values, THE BOLLINGER RUBRIC SHALL label the price position relative to the bands (above upper as overbought, below lower as oversold, above middle as bullish, below middle as bearish) and SHALL read band width over five bars as contracting (potential breakout), expanding, or stable, returning a BollingerAnalysis or an 'unavailable' position when data is missing; WHEN a prepared frame carries MACD values, THE MACD RUBRIC SHALL label the indicator bullish, bearish, improving, weakening, or neutral from the MACD-vs-signal-line position and histogram sign, and SHALL report a bullish or bearish crossover when at least two rows of history show the lines crossing, returning a MACDAnalysis with rounded values or an 'unavailable' indicator when data is missing; WHEN a prepared frame carries RSI values, THE RSI RUBRIC SHALL label the current reading overbought above the configured threshold, oversold below the configured threshold, otherwise bullish above 50 and bearish at or below it, returning an RSIAnalysis with the rounded value, period, signal, and description, or an 'unavailable' signal when the data is missing; WHEN a prepared frame carries stochastic values, THE STOCHASTIC RUBRIC SHALL label %K/%D overbought or oversold when both readings exceed or fall below the configured thresholds, otherwise bullish or bearish by their relative position, and SHALL report a crossover when at least two rows of history show %K crossing %D, returning a StochasticAnalysis or an 'unavailable' signal when data is missing; WHEN a prepared frame carries trend inputs, THE TREND RUBRIC SHALL add one point each for close above the short SMA, close above the EMA, EMA above the short SMA, short SMA above the long SMA, RSI above 50, MACD above zero, and ADX above the configured trend threshold, each check contributing only when both operands are present, then bucket the 0-7 score into a direction and return a TrendAnalysis; a missing-data score of 0 deliberately reads as bearish; WHEN a prepared frame carries volume, THE VOLUME RUBRIC SHALL compare the current bar's volume against a 10-bar trailing average (or the whole frame's average when fewer than 10 bars exist) and SHALL label above-average volume as bullish or bearish by the last close's direction, below-average volume as weak conviction, and the middle band as neutral, returning a VolumeAnalysis with the ratio or an 'unavailable' signal when data is missing or the average is zero; WHEN trend, RSI, MACD, and stochastic analyses are supplied, THE OUTLOOK RUBRIC SHALL count weighted bullish and bearish signals — a trend score of 5 or more counts 2 bullish, 2 or fewer counts 2 bearish, and RSI, MACD (signal or crossover), and stochastic each contribute 1 — then return 'strongly bullish' or 'strongly bearish' at four or more signals, 'moderately' on a plain majority, and 'neutral' otherwise; WHEN a prepared frame carries High, Low, and Close columns, THE LEVELS RUBRIC SHALL take the observed minimum low and maximum high over the configured lookback window and return them as the single support and resistance levels with the bar count, raising ValueError when the window contains NaN or non-finite prices and returning empty levels for an empty frame or missing columns.

Derives from maverick.technical.analysis.analyze-bollinger, maverick.technical.analysis.analyze-macd, maverick.technical.analysis.analyze-rsi, maverick.technical.analysis.analyze-stochastic, maverick.technical.analysis.analyze-trend, maverick.technical.analysis.analyze-volume, maverick.technical.analysis.generate-outlook, maverick.technical.analysis.support-resistance