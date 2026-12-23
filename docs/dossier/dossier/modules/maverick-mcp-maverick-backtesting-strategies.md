# Module maverick-mcp/maverick/backtesting/strategies

<a id="bawan.backtest.signals"></a>
### bawan.backtest.signals — Backtest Signal Generation

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.signals.md
- citations:
- maverick-mcp/maverick/backtesting/strategies/signals.py:166-180 (static) sha256:30e4d106c64acab18f13e6c1fef7a151b5eb25cfc10f5959051c723903481930
- maverick-mcp/maverick/backtesting/strategies/signals.py:240-253 (static) sha256:0f30c356685e573d63590aad710a7d75fb29dbbadf4314059ddc1cd8e2624fd1
- maverick-mcp/maverick/backtesting/strategies/signals.py:198-213 (static) sha256:932cae67c6f00088289deac38c31013e9c7a81ec744b7c4b0568fde60e59a9de
- maverick-mcp/maverick/backtesting/strategies/signals.py:356-399 (static) sha256:0f9e6869356a76e3bc660ef2e0fdbbbb477235056d786c2483c665fe4f9d3319
- maverick-mcp/maverick/backtesting/strategies/signals.py:60-104 (static) sha256:09b20fcaab9d634e564c003675462885fb2630efe9280b332ca37cff9b7e0711
- maverick-mcp/maverick/backtesting/strategies/signals.py:142-163 (static) sha256:a52589235ffb50e7ad1607c8c121d6c1ed23114e2d0de4e7690d0279175385fd
- maverick-mcp/maverick/backtesting/strategies/signals.py:216-237 (static) sha256:848bf2b6e31de846f5a66e15071a6a83651ca05c51cf4fd8bcd3d26f21245025
- maverick-mcp/maverick/backtesting/strategies/signals.py:183-195 (static) sha256:7aad529c7c3ab80da5d59fe5a488f34816de5e9e309289d3344d4b11e01c5466
- maverick-mcp/maverick/backtesting/strategies/signals.py:284-311 (static) sha256:150a97d4bb1dceb6266770daf13ba4757cddf34e4a28091838ccfeccc9b986e4
- maverick-mcp/maverick/backtesting/strategies/signals.py:314-353 (static) sha256:c413ba2342013a46597c52e31dbfee139603290528fc3f60b756eda435ff8f6d
- maverick-mcp/maverick/backtesting/strategies/signals.py:125-139 (static) sha256:e7a6b071e0ca123900d9d230212849443c86080fb32795d0f993a369e143f207
- maverick-mcp/maverick/backtesting/strategies/signals.py:107-122 (static) sha256:966dfa34fa898fc97316f0cc18bfdb2078bb9d4f6ebc31677695d81c78fd2b56
- maverick-mcp/maverick/backtesting/strategies/signals.py:256-281 (static) sha256:8ed684eee4acf46df12811353d527a6d0bdfec8a2dfb3e1ffcc3c11f286b9a66

WHEN the bollinger strategy runs, THE SIGNAL GENERATOR SHALL emit entry signals where close crosses down through the lower band (default period 20, std_dev 2) and exit signals where it crosses up through the upper band; WHEN the breakout strategy runs, THE SIGNAL GENERATOR SHALL emit entry signals where close exceeds the previous rolling maximum of the lookback window (default 20) and exit signals where it falls below the previous rolling minimum of the exit lookback (default 10); WHEN the ema_cross strategy runs, THE SIGNAL GENERATOR SHALL emit entry signals where the fast EMA (default 12) crosses above the slow EMA (default 26) and exit signals where it crosses below; WHEN the ensemble strategy type is dispatched, THE SIGNAL GENERATOR SHALL combine SMA crossover (defaults 10/20), RSI (default 14, 30/70 levels), and momentum (20-bar, ±0.05) signals by majority vote and emit entries/exits only when at least 2 of the 3 vote, filling NaN signals with False; this does not delegate to the StrategyEnsemble ML class; WHEN entry/exit signals are requested for a strategy type, THE SIGNAL DISPATCHER SHALL route to the matching generator for the 12 known types (accepting 'sma_crossover' as an alias of 'sma_cross') and RETURN an (entries, exits) Series pair; IF the frame lacks a 'close' column or the strategy type is unknown, THEN raise ValueError; WHEN the macd strategy runs, THE SIGNAL GENERATOR SHALL emit entry signals where the MACD line (default 12/26) crosses above its signal line (default 9) and exit signals where it crosses below; WHEN the mean_reversion strategy runs, THE SIGNAL GENERATOR SHALL compute the close's deviation from its moving average (default period 20, zero-divisor-safe) and emit entry signals where deviation is below the negative entry threshold (default -0.02) and exit signals where it exceeds the exit threshold (default 0.01), returning the boolean arrays as indexed pandas Series; WHEN the momentum strategy runs, THE SIGNAL GENERATOR SHALL emit entry signals where the return over the lookback period (default 20) exceeds the threshold (default 0.05) and exit signals where it falls below the negative threshold; WHEN the online_learning strategy type is dispatched, THE SIGNAL GENERATOR SHALL apply momentum rules with adaptive thresholds — entry when the lookback return (default 20) exceeds the rolling mean plus learning_rate (default 0.01) times rolling std, exit below the symmetric lower bound — filling NaN signals with False; this is a simple pandas implementation, not a delegation to the OnlineLearningStrategy ML class; WHEN the regime_aware strategy type is dispatched, THE SIGNAL GENERATOR SHALL switch between trend-following SMA rules (close above/below the long SMA with aligned short/long SMAs) when |trend strength| over the regime window (default 50) exceeds the threshold (default 0.02) and mean-reversion bands at the long SMA ± 2 rolling volatility otherwise, filling NaN signals with False; this does not use the RegimeAwareStrategy ML class; WHEN the rsi strategy runs, THE SIGNAL GENERATOR SHALL emit entry signals where RSI (default period 14) crosses down through the oversold level (default 30) and exit signals where it crosses up through the overbought level (default 70); WHEN the sma_cross strategy runs, THE SIGNAL GENERATOR SHALL emit entry signals where the fast SMA (default 10, or 'fast_window') crosses above the slow SMA (default 20, or 'slow_window') and exit signals where it crosses below, using vectorbt moving averages; WHEN the volume_momentum strategy runs, THE SIGNAL GENERATOR SHALL require momentum above threshold (default 0.05 over 20 bars) AND a volume surge beyond the rolling average times the multiplier (default 1.5) for entries, and exit on negative momentum OR volume below 80% of its average; IF the data has no volume column, THEN fall back to pure momentum rules.

Derives from maverick.backtesting.strategies.signals.bollinger-bands-signals, maverick.backtesting.strategies.signals.breakout-signals, maverick.backtesting.strategies.signals.ema-crossover-signals, maverick.backtesting.strategies.signals.ensemble-signals, maverick.backtesting.strategies.signals.generate-signals, maverick.backtesting.strategies.signals.macd-signals, maverick.backtesting.strategies.signals.mean-reversion-signals, maverick.backtesting.strategies.signals.momentum-signals, maverick.backtesting.strategies.signals.online-learning-signals, maverick.backtesting.strategies.signals.regime-aware-signals, maverick.backtesting.strategies.signals.rsi-signals, maverick.backtesting.strategies.signals.sma-crossover-signals, maverick.backtesting.strategies.signals.volume-momentum-signals

<a id="bawan.backtest.strategies-base"></a>
### bawan.backtest.strategies-base — Define the signal-generation contract

- type: requirement
- ears: ubiquitous
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.strategies-base.md
- citations:
- maverick-mcp/maverick/backtesting/strategies/base.py:27-36 (static) sha256:3880e73ee6ab83fdf7cb0cf5d57cda56661fcdc5cead3cde19d4c18c30e01721

THE STRATEGY SHALL expose an abstract generate_signals operation that every concrete strategy implements, producing entry and exit signals as boolean Series over OHLCV price data.

Derives from maverick.backtesting.strategies.base.generate-signals

<a id="bawan.backtest.strategy-parser"></a>
### bawan.backtest.strategy-parser — Strategy Parser

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.strategy-parser.md
- citations:
- maverick-mcp/maverick/backtesting/strategies/parser.py:211-229 (static) sha256:92c8bebe45ae10adf321fd99596f5680c67850a523f804543e9aa4f4b436c1ab
- maverick-mcp/maverick/backtesting/strategies/parser.py:157-177 (static) sha256:bb8588b01dcc445d644481c5a831686463767f3eff0d16de34e7b2ee34b528f4
- maverick-mcp/maverick/backtesting/strategies/parser.py:99-121 (static) sha256:f845da9f0c62e9772f5943af6e83eb5ff460962e891dc8ef07ad72e2501e5b3c
- maverick-mcp/maverick/backtesting/strategies/parser.py:47-80 (static) sha256:72bcbdbd8774809c11ff34e1cc5aceee81a6105ca6117d3b7c05086312489891
- maverick-mcp/maverick/backtesting/strategies/parser.py:231-316 (static) sha256:ab51cbfe79b38742fab56a485c80957e6999beeda8d831b9d60bead0e5baadc8
- maverick-mcp/maverick/backtesting/strategies/parser.py:318-336 (static) sha256:431f0464b2daf14c9bc89e98031b80f1f3f46696e7bba1a293029fcc99733b71

WHEN parsing a mean reversion description, THE PARSER SHALL map integral values in 5-100 to ma_period and values in 0.001-0.2 to entry_threshold or exit_threshold depending on whether the description mentions entry or exit; WHEN parsing a momentum description, THE PARSER SHALL map integral values in 5-100 to lookback and values in 0.001-0.5 to threshold, and convert trailing-percent notation (e.g. '5%') to a fractional threshold by dividing by 100; WHEN parsing an RSI description, THE PARSER SHALL assign each integer to the first unfilled plausible slot from the rsi template: 5-30 becomes period, 15-35 becomes oversold, and 65-85 becomes overbought; WHEN a natural-language description is parsed without an LLM, THE PARSER SHALL route to the matching handler by keyword priority (SMA/moving-average-cross, RSI, MACD, Bollinger/band, momentum, EMA/exponential, breakout/channel, mean reversion); IF no keyword matches, THEN return a momentum configuration with template default parameters; WHEN a complex description is parsed with the LLM, THE PARSER SHALL invoke the configured BYOK LLM with a structured-JSON prompt listing available strategies and RETURN the parsed configuration marked method 'llm'; IF no LLM is configured or its provider package is missing, or the response is not a JSON object, THEN degrade to parse_simple and mark method 'simple_degraded'; WHEN a strategy configuration is validated, THE PARSER SHALL RETURN true only if its strategy_type names a known template and the provided parameters include every parameter that template requires.

Derives from maverick.backtesting.strategies.parser.parse-mean-reversion-strategy, maverick.backtesting.strategies.parser.parse-momentum-strategy, maverick.backtesting.strategies.parser.parse-rsi-strategy, maverick.backtesting.strategies.parser.parse-simple, maverick.backtesting.strategies.parser.parse-with-llm, maverick.backtesting.strategies.parser.validate-strategy

<a id="bawan.backtest.strategy-templates"></a>
### bawan.backtest.strategy-templates — Strategy Templates

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.strategy-templates.md
- citations:
- maverick-mcp/maverick/backtesting/strategies/templates.py:346-362 (static) sha256:09d4f4115a04d1a116b3031c481cf39ea67fa5f2296b791e5e7ad41c3a28512f
- maverick-mcp/maverick/backtesting/strategies/templates.py:317-334 (static) sha256:d8b5d65923786370f9067019fbad64e7d2ac6e33e7059879ebd0dcdac50659c7
- maverick-mcp/maverick/backtesting/strategies/templates.py:337-343 (static) sha256:165955aac6b5c180e0821d2a6d27c65c29c196403f4cbdaa99f078615723141c

WHEN strategy information is requested, THE STRATEGY CATALOG SHALL build and RETURN a typed StrategyCatalogEntry carrying the strategy type, name, description, default parameters, and optimization ranges from its template; unknown types propagate the ValueError from get_strategy_template; WHEN a strategy template is requested by type, THE STRATEGY CATALOG SHALL RETURN the template dictionary (name, description, default parameters, optimization ranges, code) for that type; IF the type is not in the catalog, THEN raise ValueError listing the available strategy types; THE STRATEGY CATALOG SHALL expose the names of all available strategy types (the 12 STRATEGY_TEMPLATES keys) as a list.

Derives from maverick.backtesting.strategies.templates.get-strategy-info, maverick.backtesting.strategies.templates.get-strategy-template, maverick.backtesting.strategies.templates.list-available-strategies
