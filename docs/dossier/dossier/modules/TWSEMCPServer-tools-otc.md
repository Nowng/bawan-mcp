# Module TWSEMCPServer/tools/otc

<a id="bawan.chips.otc-institutional-summary"></a>
### bawan.chips.otc-institutional-summary — Query OTC institutional buy/sell amounts

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.otc-institutional-summary.md
- citations:
- TWSEMCPServer/tools/otc/institutional_summary.py:29-52 (static) sha256:5fa7a0f5b8dba535703f2b04450b976ff31046aa28a6a2c4291f5683559236d4

WHEN a caller queries the OTC market's overall three-major-institutional buy/sell amounts with an optional date, a day/week/month period, and a stocks/all scope, THE BAWAN SERVER SHALL fetch the summary for the latest or a past period and render foreign-and-mainland (with its two parts), investment-trust, dealer (with self and hedge), and three-institution-total buy, sell, and net amounts in hundred-millions of NTD, or report that no data exists.

Derives from twsemcp.tools.otc.institutional-summary.get-otc-institutional-summary

<a id="bawan.marketdata.otc-daily-close"></a>
### bawan.marketdata.otc-daily-close — Query OTC daily closing quotes

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.otc-daily-close.md
- citations:
- TWSEMCPServer/tools/otc/daily_close.py:65-107 (static) sha256:5eddaa6fffc15fa47e5a3cbed0462520359c442811ed737211b5aef6f3cbbfb5

WHEN a caller queries OTC daily closing quotes with an optional date, stock code, name keyword, limit and offset, THE BAWAN SERVER SHALL return the latest trading day's whole-market snapshot when no date is given, or a past date's stock-and-ETF quotes — expanding to all securities when a requested code is missing — noting that volume and value exclude fixed-price trades.

Derives from twsemcp.tools.otc.daily-close.get-otc-daily

<a id="bawan.marketdata.otc-exright"></a>
### bawan.marketdata.otc-exright — Query OTC ex-rights and dividend results

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.otc-exright.md
- citations:
- TWSEMCPServer/tools/otc/exright.py:31-65 (static) sha256:6d65b41bc30c41b8a41c6976497cb6ba99eb6a35d249f613ed3d1aec5c5e2521

WHEN a caller queries OTC ex-rights/ex-dividend (除權除息) results with an optional date range and stock code, THE BAWAN SERVER SHALL default to today and the next trading day, fetch the report, filter by stock code, and render each result with ROC date, code, name, type, pre-ex close, reference price with rights and dividend values, cash and stock dividends, limit prices, and any cash-capital increase.

Derives from twsemcp.tools.otc.exright.get-otc-exright

<a id="bawan.marketdata.otc-history"></a>
### bawan.marketdata.otc-history — OTC Daily History & Flows

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.otc-history.md
- citations:
- TWSEMCPServer/tools/otc/history.py:57-108 (static) sha256:0c72fd78b4390e536aabdcbc02b0bf352a9cbcb16278be44a16a9a2501f13890
- TWSEMCPServer/tools/otc/history.py:112-153 (static) sha256:cd45c29b0b8538eed9b83df376289e16a009060e64b3b912f8596a396f791f26
- TWSEMCPServer/tools/otc/history.py:31-53 (static) sha256:0e04db66e8e95aa35ba3797cf6b661fc3ed5139156a2e12fde407da39ed0067b

WHEN a caller queries OTC three-major-institutional net buy/sell with an optional date, stock code, name, category, sort key, side, limit and offset, THE BAWAN SERVER SHALL fetch the flows for the latest or a past trading day, map the category to a security section, filter, rank by the chosen investor and side, and render foreign (excluding and separately the dealer), investment-trust, and dealer flows with the three-institution total; WHEN a caller queries OTC margin (融資) and short-selling (融券) balances with an optional date, stock code, name, limit and offset, THE BAWAN SERVER SHALL fetch the latest or a past trading day's balances, filter by code or name, render each stock's margin and short balances with usage rates and limits plus the offset figure, and append whole-market totals only when no per-stock filter is applied; WHEN a caller queries an OTC stock's daily trading information for a specified month with a stock code and a date in that month, THE BAWAN SERVER SHALL return every trading day of that month with open/high/low/close, change, volume in lots, value in thousands of NTD, and trade count, or report that no data exists for that code and month.

Derives from twsemcp.tools.otc.history.get-otc-institutional, twsemcp.tools.otc.history.get-otc-margin-balance, twsemcp.tools.otc.history.get-otc-stock-history

<a id="bawan.marketdata.otc-index"></a>
### bawan.marketdata.otc-index — Query TPEx market index history

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.otc-index.md
- citations:
- TWSEMCPServer/tools/otc/index.py:17-53 (static) sha256:e398d85381bd7055a9603f7b492e808a05e394d13c3a078c901d6d4d9ac778c5

WHEN a caller queries the TPEx (櫃買) market index history with a limit and offset, THE BAWAN SERVER SHALL fetch the index series from the TPEx OpenAPI endpoint, page it, and render each row's date, open, high, low, close, and change, or report that no index data exists.

Derives from twsemcp.tools.otc.index.get-otc-index

<a id="bawan.marketdata.otc-odd-lot"></a>
### bawan.marketdata.otc-odd-lot — Query OTC odd-lot trading

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.otc-odd-lot.md
- citations:
- TWSEMCPServer/tools/otc/odd_lot.py:17-59 (static) sha256:7ca209dee5fcf8c16b96f7a140c6d7a00def9fc71ac253b2820181bed00f3dc6

WHEN a caller queries OTC odd-lot (零股) trading with an optional stock code, limit, and offset, THE BAWAN SERVER SHALL fetch the odd-lot quotes from the TPEx OpenAPI endpoint, filter by stock code when given, page the result, and render each security's odd-lot price, volume, and amount, or report that no data exists.

Derives from twsemcp.tools.otc.odd-lot.get-otc-odd-lot

<a id="bawan.marketdata.otc-trading-halt"></a>
### bawan.marketdata.otc-trading-halt — OTC Trading Halt

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.otc-trading-halt.md
- citations:
- TWSEMCPServer/tools/otc/trading_halt.py:49-76 (static) sha256:de8688e82dcb2058067271bc9310e305fba04e908e3a62b61492f69a23e44f7d
- TWSEMCPServer/tools/otc/trading_halt.py:18-45 (static) sha256:98998b6d4ab3d03cfc48778c6b09efecefa91241c12ddaf2efa32f584c371f93

WHEN a caller queries OTC disposal (處置股票) stocks with an optional stock code, THE BAWAN SERVER SHALL fetch the disposal list from the TPEx OpenAPI endpoint, filter by code when given, and render each disposed stock's code, name, disposal period, and reasons, or report that the list is empty or the stock is not on it; WHEN a caller queries OTC trading-warning (注意股票) stocks with an optional stock code, THE BAWAN SERVER SHALL fetch the warning list from the TPEx OpenAPI endpoint, filter by code when given, and render each warned stock's code, name, close price, and warning reason, or report that the list is empty or the stock is not on it.

Derives from twsemcp.tools.otc.trading-halt.get-otc-disposal-stocks, twsemcp.tools.otc.trading-halt.get-otc-warning-stocks

<a id="bawan.marketdata.otc-valuation-holdings"></a>
### bawan.marketdata.otc-valuation-holdings — OTC Valuation & Foreign Holdings

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.otc-valuation-holdings.md
- citations:
- TWSEMCPServer/tools/otc/valuation_holdings.py:61-92 (static) sha256:77afebfa0debb1792766fd9568cb6095e8280dcc2b93a86667b3cf91dd0bf269
- TWSEMCPServer/tools/otc/valuation_holdings.py:26-57 (static) sha256:f4bec64062934dd1351bdc511abdeee9b31179ae970292be5e8e27e0298c6776

WHEN a caller queries foreign investor holding ratios for OTC stocks with an optional date, stock code, name, limit, and offset, THE BAWAN SERVER SHALL fetch the holdings report for the latest or a past trading day, filter by code or name, sort by holding ratio descending, paginate, and render each stock's foreign holding ratio, remaining investable ratio, investment limit, and held/issued shares with any note, or report that no data exists; WHEN a caller queries OTC stocks' P/E ratio, dividend yield, and price-to-book ratio with an optional date, stock code, name, limit, and offset, THE BAWAN SERVER SHALL fetch the valuation report for the latest or a past trading day, filter by code or name, paginate, and render each stock's ratios with its dividend year and fiscal basis, or report that no data exists.

Derives from twsemcp.tools.otc.valuation-holdings.get-otc-foreign-holdings, twsemcp.tools.otc.valuation-holdings.get-otc-valuation
