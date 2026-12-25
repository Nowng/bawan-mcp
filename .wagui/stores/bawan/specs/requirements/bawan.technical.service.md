---
id: bawan.technical.service
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Technical Analysis Service
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 247
    endLine: 273
    digest: sha256:360c125509b46d36ebb550195fe32d6775219a66757f7e0c7ad896c40dfd21e4
    certainty: static
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 334
    endLine: 369
    digest: sha256:f0ae8772566e918b9638080db2506a238ef3d40a7fc3a53b26dc0443b7f53fcd
    certainty: static
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 221
    endLine: 245
    digest: sha256:d3c339fd0a7a4ce667d40157b0b131396dcd1a6af0b31ce146e31689b59b977f
    certainty: static
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 207
    endLine: 219
    digest: sha256:dfd33d55b06b3d9c932358e4be11501176315afec7627b1e12ce373981582b84
    certainty: static
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 275
    endLine: 299
    digest: sha256:099128a5b141869990716e2f717eefd3655e4569f351646eb368abc75f88931f
    certainty: static
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 311
    endLine: 320
    digest: sha256:472e1a5e5c83001207b81d2a295b58e3ba4e2e510c6d8151e923a7a23ce0e4f3
    certainty: static
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 301
    endLine: 309
    digest: sha256:343fa557312b4df26d431c77f0cd8d2cb8da3176170e5ba517ca6958cc3175f7
    certainty: static
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 322
    endLine: 330
    digest: sha256:0654361a6f2e26c6a611915b149ea42d8231481d207c41efa7abc112b9bfa91e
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

WHEN a Bollinger analysis is requested, THE TECHNICAL SERVICE SHALL apply optional period and std overrides to the settings, fetch the prepared frame under the analysis timeout, guard the Close and the three band columns (bb_mid, bb_upper, bb_lower), and return the BollingerAnalysis; WHEN a full technical analysis is requested, THE TECHNICAL SERVICE SHALL fetch the prepared frame under the analysis timeout, guard the Close and sma_long columns (which also guarantees Close is real before the non-optional current_price field is built), run every rubric (trend, RSI, MACD, stochastic, Bollinger, volume, levels, outlook), and return a FullTechnicalAnalysis carrying the upper-cased ticker, the rounded latest close, and analysis metadata; WHEN a MACD analysis is requested, THE TECHNICAL SERVICE SHALL apply optional fast, slow, and signal period overrides to the settings, fetch the prepared frame under the analysis timeout, guard the Close, macd, macd_signal, and macd_hist columns, and return the MACDAnalysis; WHEN an RSI analysis is requested for a ticker, THE TECHNICAL SERVICE SHALL apply the optional period override to the settings, fetch the indicator-prepared frame under the analysis timeout, guard the Close and rsi columns, and return the RSIAnalysis produced by the pure rubric; WHEN a stochastic analysis is requested, THE TECHNICAL SERVICE SHALL apply optional k, d, and smooth-k period overrides to the settings, fetch the prepared frame under the analysis timeout, guard the Close and the stoch_k and stoch_d columns, and return the StochasticAnalysis; WHEN support and resistance levels are requested, THE TECHNICAL SERVICE SHALL fetch the prepared frame under the analysis timeout and return the observed range levels computed over the caller's requested day range; WHEN a trend analysis is requested, THE TECHNICAL SERVICE SHALL fetch the prepared frame under the analysis timeout, guard the Close and sma_long columns so a resting 0 score built from missing data is never returned as if it were a real bearish reading, and return the TrendAnalysis; WHEN a volume analysis is requested, THE TECHNICAL SERVICE SHALL fetch the prepared frame under the analysis timeout, guard the Close and Volume columns, and return the VolumeAnalysis.

Derives from maverick.technical.service.get-bollinger, maverick.technical.service.get-full-analysis, maverick.technical.service.get-macd, maverick.technical.service.get-rsi, maverick.technical.service.get-stochastic, maverick.technical.service.get-support-resistance, maverick.technical.service.get-trend, maverick.technical.service.get-volume