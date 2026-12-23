# Module TWSEMCPServer/tools/trading

<a id="bawan.marketdata.dividend-schedule"></a>
### bawan.marketdata.dividend-schedule — Fetch dividend and rights schedule

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.dividend-schedule.md
- citations:
- TWSEMCPServer/tools/trading/dividend_schedule.py:15-26 (static) sha256:070739e41fb96e6c99e84808db8a8edd8a9b56053925b9c2fb2d2bd89d342122

WHEN a caller requests the upcoming ex-dividend/ex-rights schedule, THE BAWAN SERVER SHALL fetch TWSE's TWT48U_ALL report and RETURN the ex-dividend and ex-rights dates with cash dividend and stock dividend rates; IF a stock code is given it SHALL return only that company's information, and IF no data is found it SHALL return an empty result.

Derives from twsemcp.tools.trading.dividend-schedule.get-dividend-rights-schedule

<a id="bawan.marketdata.financial-program-abnormal-recommendations"></a>
### bawan.marketdata.financial-program-abnormal-recommendations — Financial Program Abnormal Recommendations

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.financial-program-abnormal-recommendations.md
- citations:
- TWSEMCPServer/tools/trading/market.py:25-31 (static) sha256:59b0c5bcd202a6a69969c3926fd6464c84381c4afcaf77046f57bbb2e39627d6

WHEN a caller requests the stocks anomalously recommended by investment/financial TV programs (endpoint /Announcement/BFZFZU_T; optional stock-name keyword filter; limit/offset paging), THE BAWAN SERVER SHALL fetch the abnormal-recommendation feed through the list tool factory, apply the stock-name keyword filter when provided, paginate the result, and RETURN one line per stock formatted with its name, code, and program appearance count; IF the feed returns no rows the factory SHALL return its empty-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. Source block: ListToolSpec entry at market.py:25-31.

<a id="bawan.marketdata.margin-loan-restrictions-announcement"></a>
### bawan.marketdata.margin-loan-restrictions-announcement — Margin Loan Restrictions Announcement

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.margin-loan-restrictions-announcement.md
- citations:
- TWSEMCPServer/tools/trading/market.py:66-72 (static) sha256:ca60d8db9fc2e6325067dc44a9e913a84273f1c7753c5e6b18ce00262236fcf9

WHEN a caller requests the central-market margin-loan restriction (停資停券) advance-announcement table (endpoint /exchangeReport/BFI84U; optional stock-name keyword filter; limit/offset paging), THE BAWAN SERVER SHALL fetch the announcement feed through the list tool factory, apply the stock-name keyword filter when provided, paginate the result, and RETURN one line per stock formatted with its name, code, and restriction reason; IF the feed returns no rows the factory SHALL return its empty-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. Source block: ListToolSpec entry at market.py:66-72.

<a id="bawan.marketdata.securities-trading-changes"></a>
### bawan.marketdata.securities-trading-changes — Securities Trading Changes

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.securities-trading-changes.md
- citations:
- TWSEMCPServer/tools/trading/market.py:98-104 (static) sha256:3bb4c807cb4670542a1622e9965859daff02d3705879c4d90e5942d6593310aa

WHEN a caller requests the central-market securities trading-changes table (endpoint /exchangeReport/TWT85U; optional stock-name keyword filter; limit/offset paging), THE BAWAN SERVER SHALL fetch the announcement feed through the list tool factory, apply the stock-name keyword filter when provided, paginate the result, and RETURN one line per stock formatted with its name, code, and periodic-call-auction trading status; IF the feed returns no rows the factory SHALL return its empty-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. Source block: ListToolSpec entry at market.py:98-104.

<a id="bawan.marketdata.suspended-day-trading-announcement"></a>
### bawan.marketdata.suspended-day-trading-announcement — Suspended Day-Trading Announcement

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.suspended-day-trading-announcement.md
- citations:
- TWSEMCPServer/tools/trading/market.py:32-38 (static) sha256:2049db5531acbe4e78b2011405b311b3ddd372f12186f9571549abd1bc693ac5

WHEN a caller requests the securities suspended from same-day buy-then-sell day-trading offset in the central market, per the suspension announcement table (endpoint /exchangeReport/TWTBAU1; optional stock-name keyword filter; limit/offset paging), THE BAWAN SERVER SHALL fetch the announcement feed through the list tool factory, apply the stock-name keyword filter when provided, paginate the result, and RETURN one line per stock formatted with its name, code, and suspension date; IF the feed returns no rows the factory SHALL return its empty-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. Source block: ListToolSpec entry at market.py:32-38.

<a id="bawan.marketdata.trading-etf"></a>
### bawan.marketdata.trading-etf — Fetch ETF regular-investment ranking

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.trading-etf.md
- citations:
- TWSEMCPServer/tools/trading/etf.py:15-18 (static) sha256:649c9b5fb1e2271674a92aade86e6022904530b5020744a30fb0ceb1b97e69c3

WHEN a caller requests the ETF regular-investment account-count ranking, THE BAWAN SERVER SHALL fetch the TWSE ETFRank monthly report and RETURN the ranking table; IF no data is found it SHALL return an empty result.

Derives from twsemcp.tools.trading.etf.get-etf-regular-investment-ranking

<a id="bawan.marketdata.trading-market"></a>
### bawan.marketdata.trading-market — Trading Market Notices & Statistics

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.trading-market.md
- citations:
- TWSEMCPServer/tools/trading/market.py:257-282 (static) sha256:a3c199184970bb7a34398178dd273dfe4295964dd03a4881a46a9734a41f8a21
- TWSEMCPServer/tools/trading/market.py:176-223 (static) sha256:c658c2cf33383788c9bbc1cb3a8c1c8ae28fed34fdcc030725dccb7efdfc978e
- TWSEMCPServer/tools/trading/market.py:325-358 (static) sha256:57dfcfcfa9e9c12e7d8b1b7a3bb0fa3343b2b61ece26533c17b359b59dcb5701
- TWSEMCPServer/tools/trading/market.py:227-253 (static) sha256:1019170803e6d86a400cea495493e0e0d6b36a6f3435c865e35b1d04d20af261
- TWSEMCPServer/tools/trading/market.py:286-321 (static) sha256:cde691a8befe0c1d178e5fcd5dc3bbc9ad441cc8f0213e95ec21268c605201b3
- TWSEMCPServer/tools/trading/market.py:127-172 (static) sha256:8907ddd0f409300754aa6c98952e66cd838e3e39c60b5331c4c1beb8d1650c82

WHEN a caller requests securities flagged for abnormal accumulated announcement counts (optional name filter, limit/offset paging), THE BAWAN SERVER SHALL fetch the notetrans feed, drop records without a code, and RETURN each stock's name, code, and the attention criteria met; IF no valid records exist it SHALL return the no-data message; WHEN a caller requests after-hours (盤後定價) trading results, THE BAWAN SERVER SHALL fetch BFT41U and RETURN either a single stock's detail (trade price, volume/value/transaction when traded, 無成交 status otherwise, plus bid/ask volumes) or the paginated list of traded stocks with price, volume, and value; IF a given code has no record it SHALL say so, IF no stock traded it SHALL report no trades, and IF the feed is empty it SHALL return the no-data message; WHEN a caller requests today's lendable shares for short-selling (limit/offset paging), THE BAWAN SERVER SHALL fetch TWT96U and RETURN separate TWSE-listed and GREDAI-OTC sections listing each stock's available lending volume, sharing one offset across both markets and skipping a section when it has no rows; IF both markets are past their end it SHALL report out-of-range, and IF the feed is empty it SHALL return the no-data message; WHEN a caller requests the market gain/loss securities-count statistics, THE BAWAN SERVER SHALL fetch the twtazu_od dataset and RETURN per category and date the counts of rising (with limit-up), falling (with limit-down), unchanged, no-trade, and no-comparison securities; IF the feed is empty it SHALL return the no-data message; WHEN a caller requests securities announced as notice stocks today (optional name filter, limit/offset paging), THE BAWAN SERVER SHALL fetch the notice feed, drop records without a code, and RETURN each stock's number, name, code, announcement count, date, closing price, P/E ratio, and trading notes; IF no valid records exist it SHALL return the no-data message; WHEN a caller requests the TWSE daily top-20 most-traded securities (optional name filter, limit/offset paging), THE BAWAN SERVER SHALL fetch the MI_INDEX20 report and RETURN each rank's code, volume, trade count, closing price, and signed change with a dated total-count header; IF the feed is empty or no record matches the name filter it SHALL return the corresponding no-data/no-match message, and IF the offset runs past the end it SHALL report out-of-range.

Derives from twsemcp.tools.trading.market.get-abnormal-accumulated-notice-stocks, twsemcp.tools.trading.market.get-after-hours-trading, twsemcp.tools.trading.market.get-daily-securities-lending-volume, twsemcp.tools.trading.market.get-market-gain-loss-statistics, twsemcp.tools.trading.market.get-today-notice-stocks, twsemcp.tools.trading.market.get-top-20-volume-stocks

<a id="bawan.marketdata.warrants"></a>
### bawan.marketdata.warrants — Warrant Data

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.warrants.md
- citations:
- TWSEMCPServer/tools/trading/warrants.py:32-50 (static) sha256:4af8ec2868c9c76ab673760c1004fce64dad40b637897640684e0899103507b5
- TWSEMCPServer/tools/trading/warrants.py:54-67 (static) sha256:a64e1e9bcdc7a180396a989f8e5845af2e47841d51328474de834b4fdc3e4b7b
- TWSEMCPServer/tools/trading/warrants.py:71-74 (static) sha256:2e2e4297672929530dfaae66ce743483890475b9fca509c202050631868a7475
- TWSEMCPServer/tools/trading/warrants.py:78-86 (static) sha256:a86bc706840a2665ce89c68cb2a3de63991e9b5009ae3ce5850da2617d3fa51f

WHEN a caller requests listed warrant basic information, THE BAWAN SERVER SHALL fetch t187ap37_L and RETURN either all fields for one warrant (when a code is given) or a paginated list of summary lines that omit the 備註 changelog column, because expanding all ~40,000 warrants would produce roughly 40 MB of output; IF no data is found the single-warrant mode SHALL return an empty result; WHEN a caller requests daily trading data for listed call/put warrants, THE BAWAN SERVER SHALL fetch t187ap42_L and RETURN either all fields for one warrant (when a code is given) or a paginated list of the daily records; IF no data is found the single-warrant mode SHALL return an empty result; WHEN a caller requests the listed warrant trader-count dataset, THE BAWAN SERVER SHALL fetch t187ap43_L and RETURN the records; IF no data is found it SHALL return an empty result; WHEN a caller requests yearly issuance statistics for listed call/put warrants (limit/offset paging), THE BAWAN SERVER SHALL fetch t187ap36_L and RETURN the paginated statistics records.

Derives from twsemcp.tools.trading.warrants.get-warrant-basic-info, twsemcp.tools.trading.warrants.get-warrant-daily-trading, twsemcp.tools.trading.warrants.get-warrant-trader-count, twsemcp.tools.trading.warrants.get-warrant-yearly-issuance-statistics
