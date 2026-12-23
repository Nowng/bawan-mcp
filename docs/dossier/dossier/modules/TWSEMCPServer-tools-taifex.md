# Module TWSEMCPServer/tools/taifex

<a id="bawan.derivatives.daily-market-report"></a>
### bawan.derivatives.daily-market-report — Daily Market Report

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.daily-market-report.md
- citations:
- TWSEMCPServer/tools/taifex/daily_market_report.py:45-95 (static) sha256:6332fd55a675051cf1cb22389d02b408ae12141c9bfd628bf2c1620c0102678c
- TWSEMCPServer/tools/taifex/daily_market_report.py:99-161 (static) sha256:b404e52f2d78163788f5a897c3a3da0acf16060a95d9a3e9b2e42bceb5f77b76

WHEN a caller queries the TAIFEX futures daily market report with an optional contract code, start/end date, and stock-futures resolution, THE BAWAN SERVER SHALL list available contracts when the contract is empty, resolve stock-futures codes to their contract set, fetch the report within the server's span limit, drop calendar spreads with no volume, cap output rows, and render per-day and per-month open/high/low/close, change, volume, settlement, open interest, and best bid/ask; WHEN a caller queries the TAIFEX options daily market report with an optional contract, expiry month, call/put filter, and limit, THE BAWAN SERVER SHALL list available contracts when the contract is empty, fetch the report within the server's span limit, filter by month and side, cap output rows or take each day's top rows by volume, and render per-contract open/high/low/close, volume, settlement, open interest, and best bid/ask.

Derives from twsemcp.tools.taifex.daily-market-report.get-daily-futures-market-report, twsemcp.tools.taifex.daily-market-report.get-daily-options-market-report

<a id="bawan.derivatives.futures-position"></a>
### bawan.derivatives.futures-position — Fetch institutional futures/options split positions

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.futures-position.md
- citations:
- TWSEMCPServer/tools/taifex/futures_position.py:35-62 (static) sha256:da1a438d283680d02d293fe7bb6755312dcedf33eed3d2963b19bceed8915ab6

WHEN a caller requests the three major institutional investors' (dealers, investment trusts, foreign and mainland investors) futures and options split trading for a date or range, THE BAWAN SERVER SHALL fetch the period via the TAIFEX institutional-split source defaulting to the latest trading day, enforce a 92-day span cap and a 300-row output cap, and RETURN per-day, per-identity futures and options long/short/net lots, contract values, and open interest; IF the API fails it SHALL raise a ToolError, and IF no rows exist it SHALL report that the range may exceed the ~3-year retention.

Derives from twsemcp.tools.taifex.futures-position.get-futures-institutional

<a id="bawan.derivatives.institutional-details"></a>
### bawan.derivatives.institutional-details — Institutional Details

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.institutional-details.md
- citations:
- TWSEMCPServer/tools/taifex/institutional_details.py:88-104 (static) sha256:81c0573c72dee404e14bf5b85d4a6797d7c05f0d7cf04074fdb9364fd79bb648
- TWSEMCPServer/tools/taifex/institutional_details.py:108-124 (static) sha256:75d92f33f6a08ca606772c85cb34c06d9a3e550c7953091cd0aba3a7443d8f82
- TWSEMCPServer/tools/taifex/institutional_details.py:128-150 (static) sha256:e5e7f7a0fca6fe366a6f557359ed583e76c9e45ec7ebd33e1a15950e6b02dc2a

WHEN a caller requests the three major institutional investors' trading and open interest per futures contract (optional contract code or Chinese name, defaulting to the latest trading day, span capped at 92 days), THE BAWAN SERVER SHALL fetch the futures contract positions and RETURN per-identity, per-contract trading lots, trading value in thousands of NTD, open-interest lots, and contract value; IF the API fails it SHALL raise a ToolError and IF a named contract matches nothing it SHALL reply listing the available contracts; WHEN a caller requests the three major institutional investors' trading and open interest per options contract with calls and puts combined (optional contract filter, defaulting to the latest trading day, span capped at 92 days), THE BAWAN SERVER SHALL fetch the options contract positions and RETURN per-identity, per-contract trading lots, trading value in thousands of NTD, open-interest lots, and contract value; IF the API fails it SHALL raise a ToolError and IF a named contract matches nothing it SHALL reply listing the available contracts; WHEN a caller requests the three major institutional investors' options positions split by CALL and PUT (optional contract and CALL/PUT filters, defaulting to the latest trading day, span capped at 92 days), THE BAWAN SERVER SHALL fetch the calls-and-puts positions and RETURN per-identity buy-side/sell-side trading lots, values in thousands of NTD, and open interest; IF the CALL/PUT filter yields no rows it SHALL report the empty result and IF the API fails it SHALL raise a ToolError.

Derives from twsemcp.tools.taifex.institutional-details.get-institutional-traders-by-futures, twsemcp.tools.taifex.institutional-details.get-institutional-traders-by-options, twsemcp.tools.taifex.institutional-details.get-institutional-traders-calls-puts

<a id="bawan.derivatives.institutional-general"></a>
### bawan.derivatives.institutional-general — Fetch combined futures+options institutional totals

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.institutional-general.md
- citations:
- TWSEMCPServer/tools/taifex/institutional_general.py:27-58 (static) sha256:070d3f20a9729bd2ccbc884db87b0d898695ae9b10be420f2d81d2440c09c15e

WHEN a caller requests the three major institutional investors' combined futures-plus-options overall trading totals (defaulting to the latest trading day, range capped at 92 days within ~3-year retention), THE BAWAN SERVER SHALL fetch the TAIFEX total-table source and RETURN per-day, per-identity trading lots and value (long/short/net), open-interest lots, and contract value in millions of NTD, capped at 300 output rows; IF the API fails it SHALL raise a ToolError and IF no rows exist it SHALL report the range may exceed the retention.

Derives from twsemcp.tools.taifex.institutional-general.get-institutional-general

<a id="bawan.derivatives.intraday"></a>
### bawan.derivatives.intraday — Futures Intraday Bars

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.intraday.md
- citations:
- TWSEMCPServer/tools/taifex/intraday.py:45-68 (static) sha256:65b672f78db9360f9e3669e5f2d266dd1a60f7f06af00d5620495aeb275c42c6
- TWSEMCPServer/tools/taifex/intraday.py:133-198 (static) sha256:20455acfdfe5c358fa3a5b2bc7286ee19eb3a212eac1c3092f17d495add12be1
- TWSEMCPServer/tools/taifex/intraday.py:36-38 (static) sha256:a66ea86565390aee5a131a6628775748450330b619070209536399474714556e

WHEN chronologically ordered ticks are bucketed over an interval window, THE BAWAN SERVER SHALL build OHLCV bars aligned to the session start minute, updating high, low, close, and volume per bucket, and SHALL treat the closing call-auction print exactly at session end (13:45:00) as closing the last bar instead of opening a one-trade bar of its own; WHEN a caller requests a futures contract's intraday price action (default TX, any of the last 30 trading days, 1/5/15/30/60-minute bars, day/night/all session, optional expiry month), THE BAWAN SERVER SHALL aggregate TAIFEX per-trade tick data into per-session OHLCV bars and RETURN open/high/low/close with times, swing, VWAP, total contracts and trades, the three busiest bars, and every bar (capped at 300); IF the requested date is outside the 30-trading-day window it SHALL raise a ToolError, IF the contract is a stock/ETF code it SHALL resolve to the stock-futures contract with the most trades that day, and IF no expiry month is given it SHALL default to the highest-volume month; THE BAWAN SERVER SHALL classify a futures tick timestamp (HHMMSS) as the day session when its minute-of-day falls within 08:45–13:45 and as the night session otherwise.

Derives from twsemcp.tools.taifex.intraday.build-bars, twsemcp.tools.taifex.intraday.get-futures-intraday, twsemcp.tools.taifex.intraday.session-of

<a id="bawan.derivatives.large-traders-oi"></a>
### bawan.derivatives.large-traders-oi — Large Traders OI

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.large-traders-oi.md
- citations:
- TWSEMCPServer/tools/taifex/large_traders_oi.py:46-78 (static) sha256:e91def85c57ddd25e0dfce83bc69747b57c9e435d7279017ab28285d3c636441
- TWSEMCPServer/tools/taifex/large_traders_oi.py:82-119 (static) sha256:34b7a8d60682a0aca6dd564e5a1f1647ba713b5e57fc1a12ffe9b7eaa62a1aa0

WHEN a caller requests top-5/top-10 large traders' net open interest for futures contracts (default TX, any date range up to one month, defaulting to the latest trading day), THE BAWAN SERVER SHALL fetch the TAIFEX large-traders futures page, filter locally by contract, and RETURN per-day, per-expiry-month top-5 and top-10 long/short positions split by trader type plus total market OI, capped at 300 rows; IF the contract argument is empty it SHALL list available contract codes and IF the API fails it SHALL raise a ToolError; WHEN a caller requests top-5/top-10 large traders' net open interest for options contracts (default TXO, any date range up to one month, optional 買權/賣權 filter, defaulting to the latest trading day), THE BAWAN SERVER SHALL fetch the TAIFEX large-traders options page, filter locally by contract and call/put side, and RETURN per-day, per-expiry-month positions split by trader type plus total market OI, capped at 300 rows; IF the contract argument is empty it SHALL list available contract codes and IF the API fails it SHALL raise a ToolError.

Derives from twsemcp.tools.taifex.large-traders-oi.get-large-traders-futures-oi, twsemcp.tools.taifex.large-traders-oi.get-large-traders-options-oi

<a id="bawan.derivatives.margin"></a>
### bawan.derivatives.margin — Futures & Options Margins

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.margin.md
- citations:
- TWSEMCPServer/tools/taifex/margin.py:18-53 (static) sha256:bd2f96f40107abda9a80a42f07b9bfbab2fc52e9a83addf413688d2eea2eba92
- TWSEMCPServer/tools/taifex/margin.py:57-96 (static) sha256:8a25841fa6752e28456ecddc80438c38ae666c22af06810718cf24e41abffd45

WHEN a caller requests index-class futures/options margin requirements, THE BAWAN SERVER SHALL fetch TAIFEX's IndexFuturesAndOptionsMargining feed and RETURN each product's clearing, maintenance, and initial margin amounts (NT dollars) under a dated header; IF a contract name is given it SHALL filter by substring and, when nothing matches, list the available product names; IF the feed is empty or not a list it SHALL return the no-data message; WHEN a caller requests stock futures margin requirements, THE BAWAN SERVER SHALL fetch TAIFEX's SingleStockFuturesMargining feed and RETURN each contract's group level and clearing/maintenance/initial margin rates under a dated, counted header; IF a stock code or contract code is given it SHALL match the underlying security code exactly or the contract code case-insensitively, and when nothing matches it SHALL say so; IF the feed is empty or not a list it SHALL return the no-data message.

Derives from twsemcp.tools.taifex.margin.get-index-futures-margin, twsemcp.tools.taifex.margin.get-stock-futures-margin

<a id="bawan.derivatives.options-analytics"></a>
### bawan.derivatives.options-analytics — Options Analytics

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.options-analytics.md
- citations:
- TWSEMCPServer/tools/taifex/options_analytics.py:18-76 (static) sha256:135aaa7f219e9e5f62c44d44ac429e80611d140aee961c4b16ccab4988f1fa5e
- TWSEMCPServer/tools/taifex/options_analytics.py:80-109 (static) sha256:5593b8f78b158692947ad4d5a3debf3fa80042abe032439a586858bf35f8d182

WHEN a caller requests daily options Delta values (default contract TXO, optional expiry month/week and 買權/賣權 filter), THE BAWAN SERVER SHALL fetch TAIFEX DailyOptionsDelta data and RETURN each strike's Delta and settlement date; IF the contract argument is empty it SHALL list available contract codes, IF the expiry month is empty it SHALL list available months for that contract, and IF no Delta data exists it SHALL report that no data was found; WHEN a caller requests TXO open-interest change, THE BAWAN SERVER SHALL fetch TAIFEX daily data and RETURN today's date and open interest, the previous trading day's date and open interest, and the change marked with an up/down/flat arrow; IF the feed is empty or malformed it SHALL report that no data was found.

Derives from twsemcp.tools.taifex.options-analytics.get-options-delta, twsemcp.tools.taifex.options-analytics.get-options-oi-change

<a id="bawan.derivatives.put-call-ratio"></a>
### bawan.derivatives.put-call-ratio — Fetch options put/call ratio history

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.put-call-ratio.md
- citations:
- TWSEMCPServer/tools/taifex/put_call_ratio.py:27-60 (static) sha256:992da17978b78c28f6fbb9b32318ca2013a0171b131ff61584985dd213fe6636

WHEN a caller requests the TAIFEX options put/call ratio (default the last 30 days, or any past range), THE BAWAN SERVER SHALL RETURN per trading day the volume PCR and open-interest PCR together with each side's put/call volume and OI; IF no dates are given it SHALL default to the trailing 30 days, IF the requested span exceeds 30 calendar days or the range is invalid it SHALL raise a ToolError, and IF no data exists for the window it SHALL report that no data was found.

Derives from twsemcp.tools.taifex.put-call-ratio.get-put-call-ratio

<a id="bawan.derivatives.trading-statistics"></a>
### bawan.derivatives.trading-statistics — Trading Statistics

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.trading-statistics.md
- citations:
- TWSEMCPServer/tools/taifex/trading_statistics.py:23-58 (static) sha256:6e4e4ef2574dc097b16addcf9dba3c699a1c98687c1af88fbac1e30fe3d286a4
- TWSEMCPServer/tools/taifex/trading_statistics.py:62-103 (static) sha256:b1872aeee47c6e1ea2962b54990a867c2a902c0f84a04e1cdc97a7d8dd00d1b0

WHEN a caller requests annual trading-volume statistics for futures products (optional contract filter, default all), THE BAWAN SERVER SHALL fetch TAIFEX annual data and RETURN per product the year, annual volume, number of trading days, and average daily volume; IF the contract is unknown it SHALL report that and list available codes, and IF the feed is empty it SHALL report that no statistics were found; WHEN a caller requests monthly trading statistics for the futures (default) or options market, THE BAWAN SERVER SHALL fetch TAIFEX monthly data and RETURN per product category and month the total volume, month-end open interest, and buy/sell volumes broken down by trader type (individual, proprietary, investment trust, foreign, and futures proprietary traders); IF the feed is empty it SHALL report that no statistics were found.

Derives from twsemcp.tools.taifex.trading-statistics.get-annual-trading-volume, twsemcp.tools.taifex.trading-statistics.get-monthly-trading-statistics
