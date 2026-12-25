---
id: bawan.technical.indicators
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Technical Indicators
sources:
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
    startLine: 64
    endLine: 77
    digest: sha256:7ae7fd93ff03d3c485615e5e718a8b24512d353920268f2335a0d627693bd05c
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

WHEN Bollinger bands are requested, THE INDICATOR SHALL return (upper, middle, lower) around the n-day (20) SMA, width 2 population standard deviations of the window, emitting None until the window is full; WHEN an exponential moving average is requested, THE INDICATOR SHALL seed it with the SMA of the first n values, emit None before that, and combine each later value with smoothing factor 2/(n+1); WHEN a KD indicator is requested, THE INDICATOR SHALL compute RSV over n days (9), smooth K and D with (k-1)/k recursions (defaults 3 and 3), seed both at 50, and emit None before the window is full; WHEN MACD is requested, THE INDICATOR SHALL return (DIF, signal line, OSC histogram): DIF is the fast (12) EMA minus the slow (26) EMA, the signal is a 9-period EMA of DIF from its first defined value, and OSC is their difference; WHEN an RSI is requested, THE INDICATOR SHALL compute it over n closing prices (14 by default) with Wilder's smoothing, emit None until n changes exist, and return 100 when the average loss is zero; THE SMA SHALL return a rolling n-day simple moving average of the input series as a list of the same length, with None for the first n-1 positions where the window is not yet full.

Derives from twsemcp.utils.indicators.bollinger, twsemcp.utils.indicators.ema, twsemcp.utils.indicators.kd, twsemcp.utils.indicators.macd, twsemcp.utils.indicators.rsi, twsemcp.utils.indicators.sma