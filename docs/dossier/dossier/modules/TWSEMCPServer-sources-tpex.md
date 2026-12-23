# Module TWSEMCPServer/sources/tpex

<a id="bawan.chips.tpex-insti-daily"></a>
### bawan.chips.tpex-insti-daily — Fetch OTC institutional flows for a day

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.tpex-insti-daily.md
- citations:
- TWSEMCPServer/sources/tpex/insti_daily.py:29-46 (static) sha256:8a0d2ab1b0d742918efdf9cbcd989788841c943e48261764d6634253bf828adc

WHEN a caller requests the three major institutional investors' flows for OTC securities (EW, EE, AL or an industry code) on a date, THE INSTI-DAILY SOURCE SHALL fetch TPEx's insti/dailyTrade reply, require the exact published field list and RETURN the day's per-security buy/sell/net shares per group, or None when TPEx has none.

Derives from twsemcp.sources.tpex.insti-daily.tpex-flows

<a id="bawan.chips.tpex-insti-summary"></a>
### bawan.chips.tpex-insti-summary — Fetch OTC institutional amounts for a period

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.tpex-insti-summary.md
- citations:
- TWSEMCPServer/sources/tpex/insti_summary.py:46-74 (static) sha256:737d6486080de0ea66a613200e98b7f82fc2381dee8cf2dbd2f849b0ba25969d

WHEN a caller requests the OTC market's institutional buy / sell / net amounts for a Daily, Weekly or Monthly period containing a date (stocks or all securities), THE INSTI-SUMMARY SOURCE SHALL fetch TPEx's insti/summary reply, skip empty rows and RETURN each unit's amounts with the served date and subtitle ([] amounts for a period without data); it raises UpstreamFormatError when the reply's shape, columns or a row's width changed.

Derives from twsemcp.sources.tpex.insti-summary.otc-institutional-amounts

<a id="bawan.chips.tpex-margin-balance"></a>
### bawan.chips.tpex-margin-balance — Fetch OTC margin and short balances

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.tpex-margin-balance.md
- citations:
- TWSEMCPServer/sources/tpex/margin_balance.py:83-117 (static) sha256:f5cba89d901db730ac2f896c6d7263689b4ebda61639074af1b8a2b8a0bc6ed5

WHEN a caller requests every OTC security's margin (融資) and short (融券) balances for a date, THE MARGIN-BALANCE SOURCE SHALL fetch TPEx's margin/balance reply, find columns by name and RETURN each security's both credit sides plus the market totals from the summary rows ([] when the day has no trading); it raises UpstreamFormatError when the reply's shape, columns or a row's width changed.

Derives from twsemcp.sources.tpex.margin-balance.otc-margin-balances

<a id="bawan.chips.tpex-qfii"></a>
### bawan.chips.tpex-qfii — Fetch OTC foreign shareholding ranking

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.tpex-qfii.md
- citations:
- TWSEMCPServer/sources/tpex/qfii.py:58-91 (static) sha256:8c416f44ecafe43aa64262b4cacec2b16811b56c01f4c44d2a2955236fec8e2f

WHEN a caller requests every OTC stock's foreign (僑外資及陸資) shareholding for a date, THE QFII SOURCE SHALL fetch TPEx's insti/qfii reply, parse the percent-suffixed ratios and RETURN the ranked holdings with shares, ratios, legal limit and remark ([] on a day without trading); it raises UpstreamFormatError when the reply's shape, columns or a row's width changed.

Derives from twsemcp.sources.tpex.qfii.otc-foreign-holdings

<a id="bawan.marketdata.tpex-daily-quotes"></a>
### bawan.marketdata.tpex-daily-quotes — Fetch OTC daily quotes for a day

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.tpex-daily-quotes.md
- citations:
- TWSEMCPServer/sources/tpex/daily_quotes.py:64-99 (static) sha256:b174231bebc507e0b29d040b348044b799d0d0c797f04d1b9c5abebe76aa78e4

WHEN a caller requests the daily closing quotes of OTC securities (EW stocks and ETFs, AL everything, or an industry code) for a date, THE DAILY-QUOTES SOURCE SHALL fetch TPEx's afterTrading/otc reply, find columns by name and RETURN the day's quotes (close, published change string, OHLC, volume, value, transactions, last bid/ask) with the answered date and industry group, or None when TPEx has none (not a trading day). It raises UpstreamFormatError when the reply's shape or columns changed.

Derives from twsemcp.sources.tpex.daily-quotes.otc-daily-quotes

<a id="bawan.marketdata.tpex-etf"></a>
### bawan.marketdata.tpex-etf — TPEx ETF Specifications

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.tpex-etf.md
- citations:
- TWSEMCPServer/sources/tpex/etf.py:76-88 (static) sha256:2c051a4a336cc84d3d0626c3bece3043c5888016f33abdb642b5f403911d0198
- TWSEMCPServer/sources/tpex/etf.py:64-73 (static) sha256:638de5070cbe845aaa3ee8dba75cc8107acdecb05e68677b3fa79cc1fc4fbb17

WHEN a caller asks for one ETF's detail, THE ETF SOURCE SHALL POST TPEx's ETF/detail endpoint and RETURN its specification tables in TPEx's order as (field, value) sections with HTML stripped, leaving out the PCF link table and empty tables; it raises UpstreamFormatError when a table is not a single row matching its fields; WHEN a caller lists the TPEx-listed ETFs of a type (domestic, foreign or bond), THE ETF SOURCE SHALL POST TPEx's ETF/list endpoint and RETURN the ETFs' codes, names and listing dates in TPEx's order ([] when no table is served).

Derives from twsemcp.sources.tpex.etf.tpex-etf-detail, twsemcp.sources.tpex.etf.tpex-etfs

<a id="bawan.marketdata.tpex-ex-daily-q"></a>
### bawan.marketdata.tpex-ex-daily-q — Fetch OTC ex-rights/ex-dividend results

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.tpex-ex-daily-q.md
- citations:
- TWSEMCPServer/sources/tpex/ex_daily_q.py:65-110 (static) sha256:ad129afed905686b3c94d5e71b5934b370dc310085c51787b886cd450532ef3d

WHEN a caller requests ex-rights / ex-dividend results for a date range (both None = today and the next trading day), THE EX-DAILY-Q SOURCE SHALL fetch TPEx's bulletin/exDailyQ reply, find columns by name and RETURN every result's date, prices, rights/dividend values, limits, dividends and capital-increase fields with TPEx's stat and period, passing a non-ok stat through with empty results; it raises UpstreamFormatError when the reply's shape, columns or date format changed.

Derives from twsemcp.sources.tpex.ex-daily-q.otc-exright-results

<a id="bawan.marketdata.tpex-pe-qry-date"></a>
### bawan.marketdata.tpex-pe-qry-date — Fetch OTC valuation ratios for a day

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.tpex-pe-qry-date.md
- citations:
- TWSEMCPServer/sources/tpex/pe_qry_date.py:52-83 (static) sha256:9d31c6b92bbba9a6885101a9bf015cd974c5876a8de8de683065dcccd04330a5

WHEN a caller requests every OTC stock's P/E, dividend yield and P/B for a date, THE PE-QRY-DATE SOURCE SHALL fetch TPEx's afterTrading/peQryDate reply, find columns by name (taking the optional 財報年/季 column only when present) and RETURN each stock's valuation with None for N/A values ([] on a day without trading); it raises UpstreamFormatError when the reply's shape, columns or a row's width changed.

Derives from twsemcp.sources.tpex.pe-qry-date.otc-valuation-ratios

<a id="bawan.marketdata.tpex-trading-stock"></a>
### bawan.marketdata.tpex-trading-stock — Fetch a stock's daily trading for a month

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.tpex-trading-stock.md
- citations:
- TWSEMCPServer/sources/tpex/trading_stock.py:59-95 (static) sha256:6696a677c939a6fc4e72142eb2ece57c4c9f24c775170bc4ceca4dd65a3f994e

WHEN a caller requests one OTC security's daily trading for a calendar month, THE TRADING-STOCK SOURCE SHALL fetch TPEx's afterTrading/tradingStock reply, accept either volume column name (成交張數 from 2025-01, 成交仟股 before) and RETURN each day's lots, value in NT$ thousands, OHLC, published change and transaction count, or None when TPEx has none (not an OTC code, no trades that month). It raises UpstreamFormatError when the reply's shape, columns or date format changed.

Derives from twsemcp.sources.tpex.trading-stock.trading-stock-month
