# Module TWSEMCPServer/tools/history

<a id="bawan.chips.block-trades-detail"></a>
### bawan.chips.block-trades-detail — Block Trades Detail

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.block-trades-detail.md
- citations:
- TWSEMCPServer/tools/history/block_trades_detail.py:21-74 (static) sha256:0b62be313a033eb8b5439d566492f4e90ea93f019dc9d6d4711e54339d80bc7d
- TWSEMCPServer/tools/history/block_trades_detail.py:15-74 (static) sha256:d375015736bf596e1ca73b920294090bcc0eca2a0bced18d4747410882f6b01e

WHEN a caller queries block trade (鉅額交易) detail for a required trading date with optional stock code and name keyword filters and pagination, THE BAWAN SERVER SHALL fetch the BFIAUU per-transaction block trade table — filtering stock_no/name locally since the source does not support server-side filtering — and return one line per trade (code, name, trade kind with settlement period until 2011-12-16, price, volume, value) with paging hints, or not-found messages for a non-trading day or no matches; the gateway's closing 總計 totals row is excluded from results; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the block trade daily detail tool (get_block_trades_detail) with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.history.block-trades-detail.get-block-trades-detail, twsemcp.tools.history.block-trades-detail.register-tools

<a id="bawan.chips.foreign-holdings-history"></a>
### bawan.chips.foreign-holdings-history — Foreign Holdings History

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.foreign-holdings-history.md
- citations:
- TWSEMCPServer/tools/history/foreign_holdings_history.py:26-71 (static) sha256:f8c9fecbd6cecb70d10d099daad27904bb82dbaec54a92f81d166d968d8d68d5
- TWSEMCPServer/tools/history/foreign_holdings_history.py:20-71 (static) sha256:e85d217b14bcfb0670a49d356a5278abca684b44c3e1d96be0f99c5c37624345

WHEN a caller queries foreign and mainland-China shareholding ratios with an optional date (empty means the latest trading day), optional stock code and name keyword filters, sort key code or ratio, and pagination, THE BAWAN SERVER SHALL return one line per stock with held percentage, remaining investable percentage, investment limit percentage, held shares and issued shares; sorting by ratio places missing ratios last, and not-found messages are returned for non-trading days, unknown codes, or no name matches; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the foreign/mainland-China shareholding tool (get_foreign_holdings) with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.history.foreign-holdings-history.get-foreign-holdings, twsemcp.tools.history.foreign-holdings-history.register-tools

<a id="bawan.chips.institutional"></a>
### bawan.chips.institutional — Institutional Investor Detail

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.institutional.md
- citations:
- TWSEMCPServer/tools/history/institutional.py:106-151 (static) sha256:59180acf63e493b8a044cc33fc76b36624d7cd8e1a13b84dd55beccef2a1cc2d
- TWSEMCPServer/tools/history/institutional.py:43-102 (static) sha256:ac682fbac71a20503bba665f7ba40e2a2a6ed9037c6c9abfda3e90ddb26a808c
- TWSEMCPServer/tools/history/institutional.py:37-151 (static) sha256:9dc754ebc843f19d2a0118d0bd26b3ba47ec5c2e30a3e0c684adbbcdfef92773

WHEN a caller requests the full institutional trading detail for a listed stock code and optional date, THE BAWAN SERVER SHALL fetch the ALL-category T86 flows and RETURN the stock's per-group buy/sell/net shares — foreign ex-dealer and foreign proprietary separately when reported (since 2017-12-18), trust, and dealer split into self and hedge when available (since 2014-12-01) — plus the three-institution total, or a not-found message noting that OTC stocks belong to the OTC tool; WHEN a caller queries the per-stock three-institutional-investor net buy/sell ranking for an optional date (empty means the latest trading day), category (default excludes warrants/CBBCs; stock, etf, all, or an industry code), sort investor (total, foreign, trust, dealer), side (buy, sell, or absolute-value mixed, default), and pagination, THE BAWAN SERVER SHALL validate the category (raising a ToolError otherwise), fetch T86 flows, exclude 00-prefixed ETF codes when category is 'stock', rank by the chosen investor and side, and RETURN one line per stock with foreign, trust, dealer, and total net shares — or not-found messages for missing days or no ranked stocks; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the TWSE institutional (三大法人) summary and per-stock detail tools with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.history.institutional.get-twse-institutional-investors-by-stock, twsemcp.tools.history.institutional.get-twse-institutional-investors-summary, twsemcp.tools.history.institutional.register-tools

<a id="bawan.chips.institutional-amounts"></a>
### bawan.chips.institutional-amounts — Institutional Amounts

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.institutional-amounts.md
- citations:
- TWSEMCPServer/tools/history/institutional_amounts.py:28-70 (static) sha256:d2739e01e8c7ecdf19349b2a2f2fe9ba6351d268f61d01cd9a8ec56cb7f5126a
- TWSEMCPServer/tools/history/institutional_amounts.py:22-70 (static) sha256:e458cdbe134c8dc070073b83362833eb55c723209adfe9625a84e335423cc7bb

WHEN a caller queries whole-market institutional (三大法人) buy/sell/net amounts for a day, week, or month with an optional date (empty means the latest trading day; weekly queries anchor on the first trading day of the week, falling forward up to five days when Monday is a holiday), THE BAWAN SERVER SHALL return per-group amounts (dealer self/hedge, trust, foreign ex-dealer, foreign proprietary, and the institutional total) in 億元 with the raw NTD net difference, or a not-found message when the BFI82U source has no data for the requested period; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the market-level institutional buy/sell amounts tool (get_market_institutional_amounts_history) with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.history.institutional-amounts.get-market-institutional-amounts-history, twsemcp.tools.history.institutional-amounts.register-tools

<a id="bawan.chips.margin-balance"></a>
### bawan.chips.margin-balance — Query margin/short balance history by date

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.margin-balance.md
- citations:
- TWSEMCPServer/tools/history/margin_balance.py:25-96 (static) sha256:caf814052a68bd936a1e6ab714b70eb378c95fe9756ef76f7997be82859b992c

WHEN a caller queries listed-stock margin (融資) and short (融券) balances, optionally filtered by stock number, name keyword, limit and offset, THE BAWAN SERVER SHALL return the latest trading day when no date is given, or walk back up to 7 days to the nearest trading day with data for the requested date, include market-wide credit-trading totals when no stock filter is applied, and page the per-stock rows or report not-found conditions.

Derives from twsemcp.tools.history.margin-balance.get-margin-balance

<a id="bawan.chips.short-sale-lending"></a>
### bawan.chips.short-sale-lending — Short Sale Lending

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.short-sale-lending.md
- citations:
- TWSEMCPServer/tools/history/short_sale_lending.py:27-89 (static) sha256:bb719eb26ae22134d314e5bc29722e8a7bfbeef3f82c9610be686ba0a0b1a241
- TWSEMCPServer/tools/history/short_sale_lending.py:93-144 (static) sha256:9a8a16d9b7a3365f4302c0c0e5f584cf9042e1fd81cac0dd0030730357620d73

WHEN a caller queries the credit-quota balance table for a required trading date with optional stock-number, name, limit and offset filters, THE BAWAN SERVER SHALL return per-stock short-sale (融券) and securities-lending (借券) balances — using the legacy pre-2012-03-16 lending field layout when applicable — or a not-found message when the date is not a trading day or no rows match; WHEN a caller queries same-day short-sale and securities-lending sales for a required trading date with optional stock-number, name, limit and offset filters, THE BAWAN SERVER SHALL return per-stock short-sale and lending-sell traded volume and value, or a not-found message when the date is not a trading day or no rows match.

Derives from twsemcp.tools.history.short-sale-lending.get-short-sale-lending-balance-history, twsemcp.tools.history.short-sale-lending.get-short-sale-lending-trades-history

<a id="bawan.marketdata.all-stocks-daily-close"></a>
### bawan.marketdata.all-stocks-daily-close — All Stocks Daily Close

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.all-stocks-daily-close.md
- citations:
- TWSEMCPServer/tools/history/all_stocks_daily_close.py:21-74 (static) sha256:c6df2c0e8aede126862810c3dc23873613ca6b5c831f361c7e1fe60ce48b831c
- TWSEMCPServer/tools/history/all_stocks_daily_close.py:15-74 (static) sha256:2e91ca018ae4fff91df2dc90ee7e65e37c91982ca841756d1c74a6f8b18f4178

WHEN a caller queries daily closing quotes with an optional date (YYYYMMDD; empty means the latest trading day), optional stock code and name keyword, and pagination, THE BAWAN SERVER SHALL fetch the TWSE ALLBUT0999 closing table and return per-stock lines (code, name, OHLC, signed change, volume, value, transactions, P/E) with paging hints — or not-found messages for a missing trading day, unknown code, or no name match; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the whole-market daily close snapshot tool (get_stock_daily_trading) with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.history.all-stocks-daily-close.get-stock-daily-trading, twsemcp.tools.history.all-stocks-daily-close.register-tools

<a id="bawan.marketdata.bwibbu-valuation"></a>
### bawan.marketdata.bwibbu-valuation — Market Valuation Ratios

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.bwibbu-valuation.md
- citations:
- TWSEMCPServer/tools/history/bwibbu_all.py:21-79 (static) sha256:b7684a3de7852193562527c66e0ef2eab1dccbceda0f631f70f0087bb390c6c2
- TWSEMCPServer/tools/history/bwibbu_all.py:15-79 (static) sha256:d93be1f95ca48e3cd3674c3604f1521190217ae6b02e638197ed9ebf5619151d

WHEN a caller queries valuation ratios (P/E, dividend yield with dividend year, P/B with fiscal period) with an optional date (empty means the latest trading day), optional stock code and name keyword filters, and pagination, THE BAWAN SERVER SHALL fetch the whole-market valuation table and return per-stock lines with paging hints; when the source actually serves a different date than the one requested, it must REFUSE to relabel that data and instruct the caller to query the served date instead — also returning not-found messages for missing days, unknown codes, or no name matches; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the market valuation ratios tool (get_stock_valuation_ratios) with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.history.bwibbu-all.get-stock-valuation-ratios, twsemcp.tools.history.bwibbu-all.register-tools

<a id="bawan.marketdata.exright-day-trading-indices"></a>
### bawan.marketdata.exright-day-trading-indices — Ex-Rights, Day-Trading & Index Board

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.exright-day-trading-indices.md
- citations:
- TWSEMCPServer/tools/history/exright_day_trading_indices.py:85-133 (static) sha256:00354e472193cc3cf4a35b305959b5d0b3dcab788c514cafb034b0fa3e3840cc
- TWSEMCPServer/tools/history/exright_day_trading_indices.py:48-81 (static) sha256:cf267b6e5d43710cf8bb765b2dc41f5bc60a8db5ff419e07afed16c6992d3076
- TWSEMCPServer/tools/history/exright_day_trading_indices.py:137-178 (static) sha256:52075f615227d02d8a451c4e9be7b9d5e6477be7713f6e4c156393776abdf691
- TWSEMCPServer/tools/history/exright_day_trading_indices.py:42-178 (static) sha256:205d53aa087cdb78508e240dc799f7db6a9cd3e721db632e653ef0a90d847750

WHEN a caller queries same-day margin day-trading (當日沖銷) targets and statistics for an optional date (empty means the latest trading day), optional code and name keyword filters, and pagination, THE BAWAN SERVER SHALL return the whole-market summary (day-traded volume and its share, buy/sell amounts and shares) plus per-stock lines with the sell-first-suspension flag — listing only eligible codes without values until the exchange publishes the day's quantities on the evening of the trading day — or a not-found message for non-trading days; WHEN a caller queries the ex-rights/ex-dividend calculation results for a required start and end date range (data since 1993/ROC 92) with an optional stock code, and pagination, THE BAWAN SERVER SHALL return one line per event (ROC year-month-day, code, name, ex-rights/dividend kind, close before, reference price, rights-and-dividend value, price limits, opening reference, ex-dividend reference, NAV and EPS per share) or a not-found message when the source has no data for the range; WHEN a caller queries TWSE index closing quotes for an optional date (empty means the latest trading day) with a category (major, sector, esg, leverage, return, thematic, dividend, or all; default major) and optional keyword, THE BAWAN SERVER SHALL group the matching indexes by their source table title, listing each with close, signed change points with direction, and change percentage — or a not-found message when the board or no matching index exists; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the ex-rights/dividend result history tool, the day-trading targets tool, and the market index board tool with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.history.exright-day-trading-indices.get-daily-day-trading-targets, twsemcp.tools.history.exright-day-trading-indices.get-exright-results-history, twsemcp.tools.history.exright-day-trading-indices.get-market-index-info, twsemcp.tools.history.exright-day-trading-indices.register-tools

<a id="bawan.marketdata.market-turnover"></a>
### bawan.marketdata.market-turnover — Query monthly market turnover history

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.market-turnover.md
- citations:
- TWSEMCPServer/tools/history/market_turnover.py:17-43 (static) sha256:f8a7d19b13865a75e30846e821bb3bd5ddbfc6ebbff8d845bf2c3583eb4e9c9b

WHEN a caller queries market turnover with an optional YYYYMMDD date, THE BAWAN SERVER SHALL return the whole month's per-trading-day volume, turnover value, transaction count, and weighted index close and change (defaulting to the current month when no date is given), or a not-found message when the month has no data.

Derives from twsemcp.tools.history.market-turnover.get-market-turnover-history

<a id="bawan.marketdata.stock-daily"></a>
### bawan.marketdata.stock-daily — Query stock monthly daily OHLCV history

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.stock-daily.md
- citations:
- TWSEMCPServer/tools/history/stock_day.py:22-46 (static) sha256:3e7b3b4ef41e359138cbb83524bdafc191c1e17d5ad95346096472dc5d3c5d4e

WHEN a caller requests historical daily OHLCV data for a stock number and a YYYYMMDD date, THE BAWAN SERVER SHALL return every trading day of that month — date, open, high, low, close, change, volume, turnover value, and trade count — or a not-found message when no data exists for the month.

Derives from twsemcp.tools.history.stock-day.get-stock-history

<a id="bawan.marketdata.stock-daily-avg"></a>
### bawan.marketdata.stock-daily-avg — Query daily closes and monthly average

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.stock-daily-avg.md
- citations:
- TWSEMCPServer/tools/history/stock_day_avg.py:22-43 (static) sha256:4cdcab0ee8ecb61f2b3ab19359d2aa2803998b7913f213ddab671c0538e25446

WHEN a caller queries a stock's daily closing prices and monthly average close with an optional YYYYMMDD month (defaulting to the current month), THE BAWAN SERVER SHALL return every trading day's close for that month plus the monthly average close, or a not-found message when no data exists.

Derives from twsemcp.tools.history.stock-day-avg.get-stock-monthly-average

<a id="bawan.marketdata.stock-monthly-yearly-history"></a>
### bawan.marketdata.stock-monthly-yearly-history — Stock Monthly & Yearly History

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.stock-monthly-yearly-history.md
- citations:
- TWSEMCPServer/tools/history/stock_monthly_yearly_history.py:24-48 (static) sha256:0085c19e0d6b1941c7077135c571523ed3849ffd4b0b4034d473a929eafc79d0
- TWSEMCPServer/tools/history/stock_monthly_yearly_history.py:52-80 (static) sha256:0cc161cc6fc91cc248e2682f37fdaf38f6bf332449fc0d46b407dfc1d72ae080

WHEN a caller queries a stock's monthly trading information with a stock number and an optional date whose year selects the target year (defaulting to the current year), THE BAWAN SERVER SHALL return one row per month with high, low, weighted average price, volume, turnover value, trade count, and turnover rate, or a not-found message when no data exists; WHEN a caller queries a stock's yearly trading history, THE BAWAN SERVER SHALL return one row per year — highest and lowest prices with their dates, average close, volume, turnover value, and trade count — anchored at the current Taipei date so the latest year is never dropped, or a not-found message when no data exists.

Derives from twsemcp.tools.history.stock-monthly-yearly-history.get-stock-monthly-trading, twsemcp.tools.history.stock-monthly-yearly-history.get-stock-yearly-trading

<a id="bawan.marketdata.taiex-index-history"></a>
### bawan.marketdata.taiex-index-history — Query TAIEX daily OHLC history

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.taiex-index-history.md
- citations:
- TWSEMCPServer/tools/history/taiex_index_history.py:22-44 (static) sha256:53f75ab5c4ee4016558ac18644f2758c30601cde2f9667c3c32328fc088a515d

WHEN a caller queries the weighted stock index (TAIEX) daily history with an optional YYYYMMDD date (defaulting to the current month), THE BAWAN SERVER SHALL return every trading day of that month with ROC-dated open, high, low, and close index values, or a not-found message when the month has no data.

Derives from twsemcp.tools.history.taiex-index-history.get-taiex-index-history
