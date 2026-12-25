---
id: bawan.screening.screens
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Screening Rubrics
sources:
  - path: bawan-mcp/bawan/screening/screens.py
    startLine: 141
    endLine: 224
    digest: sha256:07e4b01dc0d53044ab4d0371057a687cbe38bd26191b6cb02909298c1c02e189
    certainty: static
  - path: bawan-mcp/bawan/screening/screens.py
    startLine: 69
    endLine: 138
    digest: sha256:acd5882707b38ecb7dcbe5705aaae442db976af49bd43243ddd62609c5b3e6ab
    certainty: static
  - path: bawan-mcp/bawan/screening/screens.py
    startLine: 227
    endLine: 303
    digest: sha256:317ac7c15bd588d5a7c6fb3a8ab5c166d122cbbad886b25558ac8675b620bf73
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

WHEN score_bearish runs on a symbol's price history, THE BEARISH SCREEN SHALL return None unless the frame has at least settings.min_history_days bars, otherwise score +20 for close below SMA50, +20 for close below SMA200, +15 for RSI(14) below settings.rsi_oversold (else +10 for RSI below 40), +15 for MACD below its signal, +20 for a high-volume down day (volume above volume_decline_multiplier x 30-day average on a close-below-prior-close day), and +10 for ATR(14) below atr_contraction_multiplier x its 20-day average, returning a ScreeningResult only when combined_score reaches settings.bear_min_score; WHEN score_bullish runs on a symbol's price history, THE BULLISH SCREEN SHALL return None unless the frame has at least settings.min_history_days bars, otherwise score +25 each for close above SMA50/150/200, +25 for moving-average alignment (SMA50 > SMA150 > SMA200), +10 for volume above volume_surge_multiplier x its 30-day average, and +10 for RSI(14) below settings.rsi_overbought, returning a ScreeningResult only when combined_score reaches settings.bullish_min_score (legacy's separate +15 uptrend-pattern heuristic is folded into the MA-alignment criterion); WHEN score_supply_demand runs on a symbol's price history, THE SUPPLY_DEMAND SCREEN SHALL return None unless the frame has at least settings.min_history_days bars AND all seven gate conditions hold (close above SMA150 and SMA200, SMA150 above SMA200, SMA200 rising over 22 bars, SMA50 above SMA150 and SMA200, close above SMA50), otherwise returning a result whose combined_score is the 50-point-base breakout strength (+25 for volume above 1.2x its 30-day average, +25 for close within 25% of the 252-bar high) and whose momentum_score is the close-vs-SMA200 distance scaled by 5 and clipped to [0, 100].

Derives from maverick.screening.screens.score-bearish, maverick.screening.screens.score-bullish, maverick.screening.screens.score-supply-demand