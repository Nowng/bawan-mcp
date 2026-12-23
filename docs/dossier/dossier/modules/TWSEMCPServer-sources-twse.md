# Module TWSEMCPServer/sources/twse

<a id="bawan.chips.bfi82u"></a>
### bawan.chips.bfi82u — Fetch listed institutional amounts

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.bfi82u.md
- citations:
- TWSEMCPServer/sources/twse/bfi82u.py:54-79 (static) sha256:65ed588e19ca0a5d885f0a3417c972dadf1b3fcf9ab8b624c237f635e7990295

WHEN a caller requests the listed market's institutional buy / sell / net amounts for a day, week or month at a date ("" = the latest day), THE BFI82U SOURCE SHALL fetch TWSE's BFI82U reply, find columns by name and RETURN the units' amounts with the served date and title, or None when TWSE has none (not a trading day, not the week's first trading day). It raises UpstreamFormatError when the reply is not a JSON object or the fields changed.

Derives from twsemcp.sources.twse.bfi82u.institutional-amounts

<a id="bawan.chips.bfiauu"></a>
### bawan.chips.bfiauu — Fetch listed block trades for a day

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.bfiauu.md
- citations:
- TWSEMCPServer/sources/twse/bfiauu.py:52-82 (static) sha256:c0632f7015cec4e5fb2f29da6cc8fdcb030412615533b8509cf43f19513953dc

WHEN a caller requests every listed block trade (鉅額交易) on a date, THE BFIAUU SOURCE SHALL fetch TWSE's BFIAUU reply, find columns by name (including the 交割期別 column that only existed until 2011-12-16), skip the closing 總計 row and RETURN the trades with the served date and title, or None when TWSE has none (not a trading day, before 2005-04-04). It raises UpstreamFormatError when the reply is not a JSON object or the columns changed.

Derives from twsemcp.sources.twse.bfiauu.block-trades

<a id="bawan.chips.mi-margn"></a>
### bawan.chips.mi-margn — Fetch margin and short balances

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.mi-margn.md
- citations:
- TWSEMCPServer/sources/twse/mi_margn.py:91-140 (static) sha256:9c96f43a08888d8b8a50cadbe3dae8de307cd3e63d229f6c06d9b468497e66df

WHEN a caller requests credit-trading data for a date (YYYYMMDD; empty for the latest trading day), THE MARGIN-BALANCE SOURCE SHALL fetch MI_MARGN and return the market's credit-trading totals plus every listed security's margin and short balances, resolving repeated column names through group-qualified fields, or None when TWSE has none for that day. It raises UpstreamFormatError when the tables are missing or malformed.

Derives from twsemcp.sources.twse.mi-margn.margin-balances

<a id="bawan.chips.mi-qfiis"></a>
### bawan.chips.mi-qfiis — Fetch foreign shareholding statistics

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.mi-qfiis.md
- citations:
- TWSEMCPServer/sources/twse/mi_qfiis.py:60-94 (static) sha256:e259947073026a37c23a0ab6c4b480e7a48fb7d04ad3b83b66fbee8145123f64

WHEN a caller requests foreign shareholding for a date (YYYYMMDD; empty for the latest trading day), THE FOREIGN-HOLDING SOURCE SHALL fetch MI_QFIIS and return every listed security's foreign and mainland-investor holdings, resolving columns by the field names of the era (外資及陸資 since 2009-05-04, plain 外資 before), or None when TWSE answers with anything but OK. It raises UpstreamFormatError when the fields changed.

Derives from twsemcp.sources.twse.mi-qfiis.foreign-holdings

<a id="bawan.chips.t86"></a>
### bawan.chips.t86 — Fetch institutional flow daily report

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.t86.md
- citations:
- TWSEMCPServer/sources/twse/t86.py:42-57 (static) sha256:d8e3758219af4509e60ae008af68b6b526c7bfb894986608ed8c807ad3608488

WHEN a caller requests the 三大法人 flows for a date (YYYYMMDD; empty for the latest day) and a selection type, THE INSTITUTIONAL-FLOW SOURCE SHALL fetch T86 and return every security's foreign, trust and dealer buy/sell/net shares, adapting to whichever published column layout the reply uses, or None when TWSE has none. It raises UpstreamFormatError when the reply is not a JSON object.

Derives from twsemcp.sources.twse.t86.t86-flows

<a id="bawan.chips.twt93u"></a>
### bawan.chips.twt93u — Fetch short-sale and lending balances

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.twt93u.md
- citations:
- TWSEMCPServer/sources/twse/twt93u.py:88-124 (static) sha256:9015bec66edc457fa341062a0079e1a78c0978a57f3bce70ee4fb834c0d9a49c

WHEN a caller requests short-sale (融券) and securities-lending sale (借券賣出) balances for a date, THE SHORT-LENDING-BALANCE SOURCE SHALL fetch TWT93U and return every listed security's balances, resolving columns by group and name, honoring both the pre- and post-2012-03-19 lending layouts and skipping 合計 summary rows, or None when TWSE has none. It raises UpstreamFormatError when the columns changed.

Derives from twsemcp.sources.twse.twt93u.short-sale-lending-balances

<a id="bawan.chips.twtasu"></a>
### bawan.chips.twtasu — Fetch short and lending sale volumes

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.twtasu.md
- citations:
- TWSEMCPServer/sources/twse/twtasu.py:49-79 (static) sha256:3658c39a95087aa005fd6855cc37ee93a7528e889f5b76835cf999386194d610

WHEN a caller requests short-sale (融券賣出) and securities-lending sale (借券賣出) volumes for a date, THE SHORT-LENDING-SALES SOURCE SHALL fetch TWTASU and return every listed security's short and lending volume and value, splitting the combined code-and-name cell and dropping the 合計 summary row, or None when TWSE has none (non-trading day, before 2008-09-26). It raises UpstreamFormatError when the columns changed.

Derives from twsemcp.sources.twse.twtasu.short-lending-sales

<a id="bawan.chips.twtb4u"></a>
### bawan.chips.twtb4u — Fetch day-trading list and totals

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.twtb4u.md
- citations:
- TWSEMCPServer/sources/twse/twtb4u.py:81-127 (static) sha256:c2196dc6638ff8dae99e854385e178b59e96246d88a262fc4c2962435bd91c76

WHEN a caller requests the day-trading list for a date (YYYYMMDD; empty for the latest trading day), THE DAY-TRADING SOURCE SHALL fetch TWTB4U and return the market summary plus each eligible security's day-trading volume and values — or the list alone with unpublished figures when TWSE has not yet published the day's numbers — or None when TWSE has none. It raises UpstreamFormatError when the tables' fields changed.

Derives from twsemcp.sources.twse.twtb4u.day-trading

<a id="bawan.marketdata.bwibbu-source"></a>
### bawan.marketdata.bwibbu-source — Fetch daily valuation ratios for all stocks

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.bwibbu-source.md
- citations:
- TWSEMCPServer/sources/twse/bwibbu_d.py:52-77 (static) sha256:78e6941322de34b7cffa491790b5046af495c744063fd6a99f3e8829de349221

WHEN a caller requests valuation ratios for a date (YYYYMMDD; empty for the latest day), THE VALUATION SOURCE SHALL fetch the BWIBBU_d report and return every listed stock's P/E, dividend yield and P/B as a ValuationReport. It returns an empty valuations list when stat is not OK or no data is served, and raises UpstreamFormatError when the reply is not a JSON object.

Derives from twsemcp.sources.twse.bwibbu-d.valuation-ratios

<a id="bawan.marketdata.fmnptk-source"></a>
### bawan.marketdata.fmnptk-source — Fetch yearly trading history for a stock

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.fmnptk-source.md
- citations:
- TWSEMCPServer/sources/twse/fmnptk.py:51-86 (static) sha256:5a249c2f182aafa38e0d98d4c4c8b0668f3a07161d862092ca65526c6a2b219e

WHEN a caller requests yearly trading for a security code up to the year of a date, THE YEARLY-TRADING SOURCE SHALL fetch the FMNPTK report and return the per-year volume, value, transactions, high/low and average close oldest-first, or None when TWSE has no record (unlisted code). It raises UpstreamFormatError when the reply is malformed or the yearly table is missing.

Derives from twsemcp.sources.twse.fmnptk.yearly-trading

<a id="bawan.marketdata.fmsrfk-source"></a>
### bawan.marketdata.fmsrfk-source — Fetch monthly trading for a stock's year

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.fmsrfk-source.md
- citations:
- TWSEMCPServer/sources/twse/fmsrfk.py:50-86 (static) sha256:d0efff181de3279bea7c5c9f0e82d0e948a7b5d2923fb00b3be45faf1f1afcf0

WHEN a caller requests a security code's monthly trading for the year of a date (YYYYMMDD; empty for this year), THE MONTHLY-TRADING SOURCE SHALL fetch the FMSRFK report and return each month's high, low, weighted average price, transactions, value, volume and turnover rate as a MonthlyTradingYear, or None when TWSE has no record (unlisted code). It raises UpstreamFormatError when the reply is malformed.

Derives from twsemcp.sources.twse.fmsrfk.monthly-trading

<a id="bawan.marketdata.fmtqik-source"></a>
### bawan.marketdata.fmtqik-source — Fetch monthly market turnover and TAIEX close

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.fmtqik-source.md
- citations:
- TWSEMCPServer/sources/twse/fmtqik.py:48-81 (static) sha256:0fbc26f14f1f151aa1af2d49b51b4a1d385db85d64603d8abc21b77589ef93dc

WHEN a caller requests market turnover for the month of a date (YYYYMMDD; empty for this month), THE MARKET-TURNOVER SOURCE SHALL fetch the FMTQIK report and return every trading day's volume, value, transactions, TAIEX close and signed change points as a MarketMonth, or None when TWSE answers with anything but OK. It raises UpstreamFormatError when the reply is malformed.

Derives from twsemcp.sources.twse.fmtqik.market-turnover

<a id="bawan.marketdata.mi-5mins-source"></a>
### bawan.marketdata.mi-5mins-source — Fetch monthly TAIEX OHLC history

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.mi-5mins-source.md
- citations:
- TWSEMCPServer/sources/twse/mi_5mins_hist.py:47-79 (static) sha256:89af0f49c3eb5f813494e0109c2692401ffbcb4838db759eb0230e56676657d4

WHEN a caller requests TAIEX history for the month of a date (YYYYMMDD; empty for this month), THE TAIEX-HISTORY SOURCE SHALL fetch the MI_5MINS_HIST report and return every trading day's open, high, low and close index as an IndexMonth, or None when TWSE answers with anything but OK. It raises UpstreamFormatError when the reply is malformed.

Derives from twsemcp.sources.twse.mi-5mins-hist.taiex-history

<a id="bawan.marketdata.mi-index"></a>
### bawan.marketdata.mi-index — Market Index Board

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.mi-index.md
- citations:
- TWSEMCPServer/sources/twse/mi_index.py:150-175 (static) sha256:0a8a088978cff3d142689dd933d9afa0f7982182cd98b2b9a85c262b74885141
- TWSEMCPServer/sources/twse/mi_index.py:117-147 (static) sha256:dbe2c222ec1ca653e1ce98c1e6f178461bb66159272784c57682c6f02c3fdde5

WHEN a caller requests the index board for a date (YYYYMMDD; empty for the latest day), THE INDEX-QUOTE SOURCE SHALL fetch MI_INDEX with type=IND and return every non-empty index table's quotes — name, close, direction, change points, change percent and special-treatment note — or None on a non-trading day; WHEN a caller requests the daily closing-quote table for a selection (ALLBUT0999 or an industry code) on a date (YYYYMMDD; empty for the latest day), THE STOCK-QUOTE SOURCE SHALL fetch MI_INDEX and return that table's per-stock quotes with HTML-stripped direction and the group named by the table title, or None when TWSE has none (non-trading day, no such group).

Derives from twsemcp.sources.twse.mi-index.index-quotes, twsemcp.sources.twse.mi-index.stock-quotes

<a id="bawan.marketdata.stock-daily-avg-source"></a>
### bawan.marketdata.stock-daily-avg-source — Fetch daily closes and monthly average

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.stock-daily-avg-source.md
- citations:
- TWSEMCPServer/sources/twse/stock_day_avg.py:48-78 (static) sha256:0ce5068c82d9da2d9bd14cc7c6793664b8d1684bf4840f7430807b78c2093769

WHEN a caller requests a security's daily closes for the month of a date (YYYYMMDD; empty for this month), THE MONTHLY-CLOSES SOURCE SHALL fetch STOCK_DAY_AVG and return the per-day closes plus the separately labelled 月平均收盤價 row as the month's average, or None when TWSE has none (unlisted code, no trades that month). It raises UpstreamFormatError when the reply is malformed.

Derives from twsemcp.sources.twse.stock-day-avg.monthly-closes

<a id="bawan.marketdata.stock-daily-source"></a>
### bawan.marketdata.stock-daily-source — Fetch a stock's daily trading for a month

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.stock-daily-source.md
- citations:
- TWSEMCPServer/sources/twse/stock_day.py:53-86 (static) sha256:261e9d8b0b4d6d27b86931641628647675f42ee3c899cc516963b1394ffffe31

WHEN a caller requests a security's daily trading for a year and month, THE STOCK-DAY SOURCE SHALL fetch STOCK_DAY and return each trading day's volume, value, OHLC prices, published change string and transaction count, with the security name parsed from the title, or None when TWSE has none (unlisted code, no trades that month). It raises UpstreamFormatError when the columns changed.

Derives from twsemcp.sources.twse.stock-day.stock-day-month

<a id="bawan.marketdata.twt49u-source"></a>
### bawan.marketdata.twt49u-source — Fetch ex-rights and ex-dividend results

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.twt49u-source.md
- citations:
- TWSEMCPServer/sources/twse/twt49u.py:58-91 (static) sha256:4d79761b5c234ef89abd09833c4ae34509089ddfd3135b3cf85a1c64e24f1ba0

WHEN a caller requests ex-rights / ex-dividend results between a start and end date (inclusive), THE EX-RIGHTS SOURCE SHALL fetch TWT49U and return every result with its reference prices, price limits, opening reference and last filed NAV/EPS, passing TWSE's own stat through when there is nothing to report. It raises UpstreamFormatError when the reply is malformed or a date column changed.

Derives from twsemcp.sources.twse.twt49u.exright-results
