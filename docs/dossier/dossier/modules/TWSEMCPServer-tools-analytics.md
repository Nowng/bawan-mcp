# Module TWSEMCPServer/tools/analytics

<a id="bawan.screening.value-screener"></a>
### bawan.screening.value-screener — Value Screener

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.screening.value-screener.md
- citations:
- TWSEMCPServer/tools/analytics/screening.py:195-253 (static) sha256:fa76164ae509806f1d499f84f638fea87f44d3b539a1419959be5fe01e6ff137
- TWSEMCPServer/tools/analytics/screening.py:136-191 (static) sha256:2a347ee3deb42aad2355d4107c29754460251e59b4ce51b4be221f639ad7dc3f
- TWSEMCPServer/tools/analytics/screening.py:123-128 (static) sha256:065eb6567db02feeef5483e26ceea2c8b18d869bf57674757fb54c5b02acbb6a

WHEN asked for a stock's industry peers, THE PEER-COMPARISON TOOL SHALL list the same-industry listed and OTC companies from the latest snapshot with industry medians for P/E, P/B, and yield, the stock's rank per metric (peers having it), and a peer list that always includes the stock even past the limit — as text and structured content; IF the code has no industry or no peer data exists, THEN raise a ToolError; WHEN screening stocks by P/E range, P/B cap, yield floor, and optional market or industry (including same-industry-as-a-code), THE SCREENER TOOL SHALL filter the latest trading day's snapshot — a stock with a null metric is excluded once that metric is conditioned on — sort and page the matches (up to 500 rows), and return them with the pre-pagination total as text and structured content; IF the reference code has no industry, THEN raise a ToolError; WHEN sorting stock rows by a chosen metric, THE SORTER SHALL order stocks having the metric by that metric (descending for yield, change, volume; ascending for pe, pb) and place stocks whose metric is null at the end.

Derives from twsemcp.tools.analytics.screening.get-industry-peers, twsemcp.tools.analytics.screening.get-stock-screener, twsemcp.tools.analytics.screening.sort-rows

<a id="bawan.technical.price-tools"></a>
### bawan.technical.price-tools — Price Tools

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.technical.price-tools.md
- citations:
- TWSEMCPServer/tools/analytics/price_tools.py:138-180 (static) sha256:da4d2b1875a5232549fc6a6fecd7a87b355de9d160809750e62a801fb8c7949b
- TWSEMCPServer/tools/analytics/price_tools.py:184-251 (static) sha256:4f4ca39f0f29fd9e81746edf2ed532f7f064d7c055967b561794bd5a92275f2c
- TWSEMCPServer/tools/analytics/price_tools.py:110-130 (static) sha256:20e1cf2e2246df0e40c5c81e16123260c2b060d1d307fbee7ef99900d949d559

WHEN asked for a stock's 還原權息 daily K-line, THE TOOL SHALL return the ex-rights/ex-dividend events and adjustment factors from the span's first day through today, plus adjusted OHLC bars with raw closes and volume, as both text and structured content — and IF the range has no listed trading data, THEN raise a ToolError saying so; WHEN asked for a stock's technical indicators, THE TOOL SHALL compute MA5/10/20/60, KD(9,3,3), RSI(14), MACD(12,26,9), Bollinger(20,2), and volume moving averages from about seven months of daily bars — using 還原權息 prices by default — and return the latest day's values with relative-position wording plus the most recent days (clamped to 1–60) as text and structured content; IF fewer than 30 valid trading days exist, THEN raise a ToolError; WHEN given start and end months as YYYYMM (end defaulting to start), THE MONTH-SPAN PARSER SHALL return the end month and the inclusive month count, defaulting to the last 3 months when start is empty; IF a month is malformed or impossible, the start is later than the end, or the span exceeds 12 months, THEN return the Chinese error message with 0 instead.

Derives from twsemcp.tools.analytics.price-tools.get-adjusted-price-history, twsemcp.tools.analytics.price-tools.get-technical-indicators, twsemcp.tools.analytics.price-tools.parse-months
