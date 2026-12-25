---
id: bawan.technical.indicators-ext
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Extended Technical Indicators
sources:
  - path: bawan-mcp/bawan/technical/indicators.py
    startLine: 18
    endLine: 26
    digest: sha256:ae96df9ceb201d5f5e01cf8c999caf7c6bbdf845efb9d60c6c338a2adac5ffe6
    certainty: static
  - path: bawan-mcp/bawan/technical/indicators.py
    startLine: 18
    endLine: 26
    digest: sha256:ae96df9ceb201d5f5e01cf8c999caf7c6bbdf845efb9d60c6c338a2adac5ffe6
    certainty: static
  - path: bawan-mcp/bawan/technical/indicators.py
    startLine: 94
    endLine: 104
    digest: sha256:50b52e3d7ca2e183f7d359177e2b9ddcd1c1adadeed7f5db9f8a7de3df652a8c
    certainty: static
  - path: bawan-mcp/bawan/technical/indicators.py
    startLine: 29
    endLine: 40
    digest: sha256:21cc484a42f5ca96323606059e6f5f6b362368174cd09a4460b833f47d8ffa4e
    certainty: static
  - path: bawan-mcp/bawan/technical/indicators.py
    startLine: 80
    endLine: 91
    digest: sha256:a1f2755c8674b31c056f1235deeb058b14debdc7462dc002cab5b61218166696
    certainty: static
  - path: bawan-mcp/bawan/technical/indicators.py
    startLine: 43
    endLine: 61
    digest: sha256:f8aa07d9ec6f7f7a770012ea59aac694545b92b18d6ebebcf94a3cea243c72ed
    certainty: static
  - path: bawan-mcp/bawan/technical/indicators.py
    startLine: 18
    endLine: 26
    digest: sha256:ae96df9ceb201d5f5e01cf8c999caf7c6bbdf845efb9d60c6c338a2adac5ffe6
    certainty: static
  - path: bawan-mcp/bawan/technical/indicators.py
    startLine: 18
    endLine: 26
    digest: sha256:ae96df9ceb201d5f5e01cf8c999caf7c6bbdf845efb9d60c6c338a2adac5ffe6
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
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN high, low, and close series are supplied, THE ADX INDICATOR SHALL compute Wilder-smoothed +DM and -DM scaled by 100 over this module's own presma-seeded ATR to form +DI and -DI, then the Wilder-smoothed DX of 100 times the absolute +DI/-DI difference over their sum, returning an all-NaN series when history is shorter than length+1; the ATR reuse deliberately matches the TA-Lib-free pandas-ta golden recorded for this indicator; WHEN high, low, and close series are supplied, THE ATR INDICATOR SHALL compute the true range as the maximum of high-minus-low, high-minus-prior-close, and low-minus-prior-close magnitudes (high-low on the first row), seed the Wilder recursion with the mean of the first period true ranges, and return the ewm(alpha=1/period) smoothed result; IF the series is shorter than the period THEN IT SHALL return an all-NaN series; WHEN a close series is supplied with a length and std multiple, THE BOLLINGER INDICATOR SHALL return a DataFrame with mid (the length-period rolling mean), upper, and lower (mid plus/minus std times the rolling sample standard deviation with ddof=1), matching pandas-ta's bbands default; WHEN a close series and a period are supplied, THE EMA INDICATOR SHALL seed the first period-1 rows as NaN, set the period-th row to the simple average of the first period closes, and run the ewm(span=period, adjust=False) recursion from there; IF the series is shorter than the period THEN THE EMA INDICATOR SHALL return an all-NaN series; WHEN a close series is supplied with fast, slow, and signal periods, THE MACD INDICATOR SHALL swap the fast and slow periods when inverted, compute the macd line as the fast EMA minus the slow EMA built from this module's own seeded ema, the signal line as an EMA of the macd line starting at its first valid value, and the histogram as macd minus signal, returning a DataFrame with columns macd, signal, and histogram; WHEN a close series is supplied, THE RSI INDICATOR SHALL compute the relative strength index with Wilder smoothing (ewm alpha 1/period) on the gain and loss series; IF the average gain and average loss are both zero THEN THE RSI INDICATOR SHALL report 50.0 as the neutral reading instead of a 0/0 NaN; IF the series is shorter than the period THEN IT SHALL return an all-NaN series; WHEN a close series and a period are supplied, THE SMA INDICATOR SHALL return the simple moving average as a rolling mean with min_periods equal to the period, yielding NaN for the first period-1 rows, matching pandas-ta's non-TA-Lib formula; WHEN high, low, and close series are supplied, THE STOCHASTIC INDICATOR SHALL compute %K as the close's position within the k-period high/low range smoothed by smooth_k, and %D as a d-period SMA of %K, returning a DataFrame with columns k and d; IF the k-period range is ever exactly zero THEN IT SHALL add a machine-epsilon offset to the entire range series, mirroring pandas-ta's non_zero_range helper.

Derives from maverick.technical.indicators.adx, maverick.technical.indicators.atr, maverick.technical.indicators.bollinger, maverick.technical.indicators.ema, maverick.technical.indicators.macd, maverick.technical.indicators.rsi, maverick.technical.indicators.sma, maverick.technical.indicators.stochastic