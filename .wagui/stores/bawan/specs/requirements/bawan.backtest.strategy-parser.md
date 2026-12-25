---
id: bawan.backtest.strategy-parser
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Strategy Parser
sources:
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 214
    endLine: 232
    digest: sha256:7b7c386411dc326ccc954f9df20c142db55382874f7c0f1ac7465c20b4f1c446
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 160
    endLine: 180
    digest: sha256:ef0d61b15287cabdbc2b72ca2f09e158c4e75c910932e989406ec60f0d377106
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 102
    endLine: 124
    digest: sha256:67b56c1d530b7c94f0564e02597bdf7df01eab15b2ff833a15e03823c3511387
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 50
    endLine: 83
    digest: sha256:1bc38a3e7494e077a39b69af1be046b4aa47d98a8352e0319ada721f98164205
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 234
    endLine: 319
    digest: sha256:9e1d53bf76dd3f891a3541ea2db9dcbfefb00ea7b0a7fcdfb45e7e341c642958
    certainty: static
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 321
    endLine: 339
    digest: sha256:aff5b78423bcba8e7f721df2baf1d753ff23443db7f6e019f1d3a18ab952a8f3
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

WHEN parsing a mean reversion description, THE PARSER SHALL map integral values in 5-100 to ma_period and values in 0.001-0.2 to entry_threshold or exit_threshold depending on whether the description mentions entry or exit; WHEN parsing a momentum description, THE PARSER SHALL map integral values in 5-100 to lookback and values in 0.001-0.5 to threshold, and convert trailing-percent notation (e.g. '5%') to a fractional threshold by dividing by 100; WHEN parsing an RSI description, THE PARSER SHALL assign each integer to the first unfilled plausible slot from the rsi template: 5-30 becomes period, 15-35 becomes oversold, and 65-85 becomes overbought; WHEN a natural-language description is parsed without an LLM, THE PARSER SHALL route to the matching handler by keyword priority (SMA/moving-average-cross, RSI, MACD, Bollinger/band, momentum, EMA/exponential, breakout/channel, mean reversion); IF no keyword matches, THEN return a momentum configuration with template default parameters; WHEN a complex description is parsed with the LLM, THE PARSER SHALL invoke the configured BYOK LLM with a structured-JSON prompt listing available strategies and RETURN the parsed configuration marked method 'llm'; IF no LLM is configured or its provider package is missing, or the response is not a JSON object, THEN degrade to parse_simple and mark method 'simple_degraded'; WHEN a strategy configuration is validated, THE PARSER SHALL RETURN true only if its strategy_type names a known template and the provided parameters include every parameter that template requires.

Derives from maverick.backtesting.strategies.parser.parse-mean-reversion-strategy, maverick.backtesting.strategies.parser.parse-momentum-strategy, maverick.backtesting.strategies.parser.parse-rsi-strategy, maverick.backtesting.strategies.parser.parse-simple, maverick.backtesting.strategies.parser.parse-with-llm, maverick.backtesting.strategies.parser.validate-strategy