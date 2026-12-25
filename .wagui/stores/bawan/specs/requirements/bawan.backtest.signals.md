---
id: bawan.backtest.signals
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Backtest Signal Generation
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 169
    endLine: 183
    digest: sha256:034e7044b6cfe6f1bcffe3192f704e8c09da4a8f95dc5d1b0973e75a556c83dd
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 243
    endLine: 256
    digest: sha256:36dbe9f1468e641e35529489ce64ab4dd3c84567604cfd4338ddbb566a00170d
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 201
    endLine: 216
    digest: sha256:7a44559afd96fc1372aeedbb6d1e2938eb876e3fc959a1a87d44d60fb2dd38b6
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 359
    endLine: 402
    digest: sha256:f48a7039a98041bb868659189ceeb23f690ada3c555a3b2738a8fb6a869e973d
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 63
    endLine: 107
    digest: sha256:606168f898476c89c9a55f5c5aaec1a79e9d4e82c960021c32542ec460cec4cb
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 145
    endLine: 166
    digest: sha256:ff164621ff14373d9a590a24d4a32e01f58321e56f2f86db05876961300a6fcd
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 219
    endLine: 240
    digest: sha256:cfa6fac8d71d9562195538f72b6cbc3c97e9e53f4368f29e02ddd8a1c43bc62f
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 186
    endLine: 198
    digest: sha256:7b550d13f55ae4f6d131199a240a8fef507417136042c3e4ed4fce07bf180710
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 287
    endLine: 314
    digest: sha256:266d383e40e9b0c206ebe5fe609ca321a6b49e413235a56feff235c5dec85936
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 317
    endLine: 356
    digest: sha256:2cdeea0cc3424451a038daad7308f44ef5ee2d08b488fcc454709f8eb082318f
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 128
    endLine: 142
    digest: sha256:d28d57ace148c23fe342c1725df700e7d214a18d4ebfe12e173f27e089d9d185
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 110
    endLine: 125
    digest: sha256:7079876989144bb60dd4453aedf026f6028b202a11b4dd9fd2d03f11d7e29f8e
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 259
    endLine: 284
    digest: sha256:cb7b2a621d62161d3ac02e5cd89ca1cce286849f8879f7ec0f82f4706d371981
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

WHEN the bollinger strategy runs, THE SIGNAL GENERATOR SHALL emit entry signals where close crosses down through the lower band (default period 20, std_dev 2) and exit signals where it crosses up through the upper band; WHEN the breakout strategy runs, THE SIGNAL GENERATOR SHALL emit entry signals where close exceeds the previous rolling maximum of the lookback window (default 20) and exit signals where it falls below the previous rolling minimum of the exit lookback (default 10); WHEN the ema_cross strategy runs, THE SIGNAL GENERATOR SHALL emit entry signals where the fast EMA (default 12) crosses above the slow EMA (default 26) and exit signals where it crosses below; WHEN the ensemble strategy type is dispatched, THE SIGNAL GENERATOR SHALL combine SMA crossover (defaults 10/20), RSI (default 14, 30/70 levels), and momentum (20-bar, ±0.05) signals by majority vote and emit entries/exits only when at least 2 of the 3 vote, filling NaN signals with False; this does not delegate to the StrategyEnsemble ML class; WHEN entry/exit signals are requested for a strategy type, THE SIGNAL DISPATCHER SHALL route to the matching generator for the 12 known types (accepting 'sma_crossover' as an alias of 'sma_cross') and RETURN an (entries, exits) Series pair; IF the frame lacks a 'close' column or the strategy type is unknown, THEN raise ValueError; WHEN the macd strategy runs, THE SIGNAL GENERATOR SHALL emit entry signals where the MACD line (default 12/26) crosses above its signal line (default 9) and exit signals where it crosses below; WHEN the mean_reversion strategy runs, THE SIGNAL GENERATOR SHALL compute the close's deviation from its moving average (default period 20, zero-divisor-safe) and emit entry signals where deviation is below the negative entry threshold (default -0.02) and exit signals where it exceeds the exit threshold (default 0.01), returning the boolean arrays as indexed pandas Series; WHEN the momentum strategy runs, THE SIGNAL GENERATOR SHALL emit entry signals where the return over the lookback period (default 20) exceeds the threshold (default 0.05) and exit signals where it falls below the negative threshold; WHEN the online_learning strategy type is dispatched, THE SIGNAL GENERATOR SHALL apply momentum rules with adaptive thresholds — entry when the lookback return (default 20) exceeds the rolling mean plus learning_rate (default 0.01) times rolling std, exit below the symmetric lower bound — filling NaN signals with False; this is a simple pandas implementation, not a delegation to the OnlineLearningStrategy ML class; WHEN the regime_aware strategy type is dispatched, THE SIGNAL GENERATOR SHALL switch between trend-following SMA rules (close above/below the long SMA with aligned short/long SMAs) when |trend strength| over the regime window (default 50) exceeds the threshold (default 0.02) and mean-reversion bands at the long SMA ± 2 rolling volatility otherwise, filling NaN signals with False; this does not use the RegimeAwareStrategy ML class; WHEN the rsi strategy runs, THE SIGNAL GENERATOR SHALL emit entry signals where RSI (default period 14) crosses down through the oversold level (default 30) and exit signals where it crosses up through the overbought level (default 70); WHEN the sma_cross strategy runs, THE SIGNAL GENERATOR SHALL emit entry signals where the fast SMA (default 10, or 'fast_window') crosses above the slow SMA (default 20, or 'slow_window') and exit signals where it crosses below, using vectorbt moving averages; WHEN the volume_momentum strategy runs, THE SIGNAL GENERATOR SHALL require momentum above threshold (default 0.05 over 20 bars) AND a volume surge beyond the rolling average times the multiplier (default 1.5) for entries, and exit on negative momentum OR volume below 80% of its average; IF the data has no volume column, THEN fall back to pure momentum rules.

Derives from maverick.backtesting.strategies.signals.bollinger-bands-signals, maverick.backtesting.strategies.signals.breakout-signals, maverick.backtesting.strategies.signals.ema-crossover-signals, maverick.backtesting.strategies.signals.ensemble-signals, maverick.backtesting.strategies.signals.generate-signals, maverick.backtesting.strategies.signals.macd-signals, maverick.backtesting.strategies.signals.mean-reversion-signals, maverick.backtesting.strategies.signals.momentum-signals, maverick.backtesting.strategies.signals.online-learning-signals, maverick.backtesting.strategies.signals.regime-aware-signals, maverick.backtesting.strategies.signals.rsi-signals, maverick.backtesting.strategies.signals.sma-crossover-signals, maverick.backtesting.strategies.signals.volume-momentum-signals