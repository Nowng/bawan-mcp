# Module TWSEMCPServer/sources/taifex

<a id="bawan.derivatives.taifex-daily-report"></a>
### bawan.derivatives.taifex-daily-report — TAIFEX Daily Report

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.taifex-daily-report.md
- citations:
- TWSEMCPServer/sources/taifex/daily_report.py:74-98 (static) sha256:fbacb632701299df55489204a2dc36504f7d57476368f4be67dbae9b291417b0
- TWSEMCPServer/sources/taifex/daily_report.py:101-125 (static) sha256:f65e9dcbdb49eeeb9572d077de4ecf2f7a9b5ba63330c196ab2e74db4f5b86bb

WHEN a caller requests every futures quote of a contract (or all contracts) between two dates, THE BAWAN SERVER SHALL POST the futDataDown page and RETURN one FuturesQuote per row — session, prices, change, volume, settlement, open interest and best bid/ask — or None when TAIFEX has none; changed columns raise UpstreamFormatError; WHEN a caller requests every option quote of a contract (or all contracts) between two dates, THE BAWAN SERVER SHALL POST the optDataDown page and RETURN one OptionQuote per row — strike, call/put side, prices, volume, settlement, open interest and best bid/ask — or None when TAIFEX has none; changed columns raise UpstreamFormatError.

Derives from twsemcp.sources.taifex.daily-report.futures-quotes, twsemcp.sources.taifex.daily-report.option-quotes

<a id="bawan.derivatives.taifex-download"></a>
### bawan.derivatives.taifex-download — Download and validate a TAIFEX CSV table

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.taifex-download.md
- citations:
- TWSEMCPServer/sources/taifex/download.py:27-43 (static) sha256:b467be836e17f0bf951a7063df9fb8480b903d21e9f97b0f1763f4993e494897

WHEN a gateway requests a TAIFEX download page for a date range, THE BAWAN SERVER SHALL POST the page's form, decode the cp950 CSV, locate every required column by its header name and RETURN the column map with the rows — or None when TAIFEX has no data for the range; a missing required column or a row too short to hold it raises UpstreamFormatError.

Derives from twsemcp.sources.taifex.download.download-table

<a id="bawan.derivatives.taifex-institutional"></a>
### bawan.derivatives.taifex-institutional — TAIFEX Institutional

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.taifex-institutional.md
- citations:
- TWSEMCPServer/sources/taifex/institutional.py:172-175 (static) sha256:13d2f039a55efbed5fa40aca8eb7a61a74a3a136f08ebce6ad3b1ee376d650fc
- TWSEMCPServer/sources/taifex/institutional.py:143-157 (static) sha256:063514a768904175444c20e2821986e950e6d58243fb04a0dbf9b9a7028b18ab
- TWSEMCPServer/sources/taifex/institutional.py:160-163 (static) sha256:fa44e87bb11c66050e8c1f6071031f71e2f78c050d73fa043b18849cbae974d2
- TWSEMCPServer/sources/taifex/institutional.py:127-140 (static) sha256:4fa3d3c58b95a69cf9efd339c56634ab34f0894f3da6e0491ed2695ef89255e4
- TWSEMCPServer/sources/taifex/institutional.py:112-124 (static) sha256:49e78227ae9156b3a0299d2cb53232fac2e648c7b5deb9458adf89c41eeff11a
- TWSEMCPServer/sources/taifex/institutional.py:166-169 (static) sha256:6f41952211c7aa9d6c0cd22f41391cafd0f49ddc83b0db1aa5d7fe6be3c8ae52

WHEN a caller requests option 三大法人 positions split by call and put for a contract code (or every contract), THE BAWAN SERVER SHALL fetch callsAndPutsDateDown for the date range and RETURN the ContractPositions with CALL and PUT rows apart, or None when TAIFEX has none; WHEN a by-contract TAIFEX positions page is requested for a date range and an optional contract code (server-side filter), THE BAWAN SERVER SHALL POST the page with the commodityId and RETURN one ContractPositions per row — contract, identity, the twelve long-short figures in 千元, and the 買賣權別 when the page splits call/put — or None when TAIFEX has none; WHEN a caller requests futures 三大法人 positions for a contract code (e.g. TXF, MXF) or every contract, THE BAWAN SERVER SHALL fetch futContractsDateDown for the date range and RETURN the ContractPositions, or None when TAIFEX has none; WHEN a caller requests the 三大法人 positions split by market for a date range, THE BAWAN SERVER SHALL POST futAndOptDateDown and RETURN one SplitPositions per day and identity with futures and options side by side in 千元, or None when TAIFEX has none; WHEN a caller requests the 三大法人 positions for a date range, THE BAWAN SERVER SHALL POST totalTableDateDown and RETURN one IdentityPositions per day and identity (自營商 / 投信 / 外資及陸資) with futures-and-options-together amounts in 百萬元, or None when TAIFEX has none; WHEN a caller requests option 三大法人 positions for a contract code (e.g. TXO) or every contract, THE BAWAN SERVER SHALL fetch optContractsDateDown for the date range and RETURN the ContractPositions, or None when TAIFEX has none.

Derives from twsemcp.sources.taifex.institutional.calls-puts-positions, twsemcp.sources.taifex.institutional.contract-positions, twsemcp.sources.taifex.institutional.futures-contract-positions, twsemcp.sources.taifex.institutional.institutional-split, twsemcp.sources.taifex.institutional.institutional-totals, twsemcp.sources.taifex.institutional.option-contract-positions

<a id="bawan.derivatives.taifex-large-traders"></a>
### bawan.derivatives.taifex-large-traders — TAIFEX Large Traders

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.taifex-large-traders.md
- citations:
- TWSEMCPServer/sources/taifex/large_traders.py:66-68 (static) sha256:07a6010a4e0adad661c53e9101016320240e9f6867251839e103062dde1427d9
- TWSEMCPServer/sources/taifex/large_traders.py:71-73 (static) sha256:adbf4dd8fb5c26b81aba4c8ce7c35c7c30c875b1a4d9f0e77f23bdd7b8ee1b47

WHEN a caller requests large-trader open interest for every futures commodity between two dates, THE BAWAN SERVER SHALL fetch largeTraderFutDown and RETURN the positions, or None when TAIFEX has none; WHEN a caller requests large-trader open interest for every option commodity between two dates, THE BAWAN SERVER SHALL fetch largeTraderOptDown and RETURN the positions with their call/put side, or None when TAIFEX has none.

Derives from twsemcp.sources.taifex.large-traders.futures-large-traders, twsemcp.sources.taifex.large-traders.option-large-traders

<a id="bawan.derivatives.taifex-put-call-ratio"></a>
### bawan.derivatives.taifex-put-call-ratio — Fetch Put/Call ratios for a date range

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.taifex-put-call-ratio.md
- citations:
- TWSEMCPServer/sources/taifex/put_call_ratio.py:37-52 (static) sha256:07ada473d28917f44741b2cb9bd47faef22fb4d3c6c8befc939358b0e1991cf8

WHEN a caller requests the Put/Call Ratio data between two dates, THE PUT-CALL-RATIO SOURCE SHALL download TAIFEX's pcRatioDown table for the range and RETURN one record per trading day with put/call volumes, their ratio, open interest and its ratio, or None when TAIFEX has none for the range (including a range it rejects).

Derives from twsemcp.sources.taifex.put-call-ratio.put-call-ratios

<a id="bawan.derivatives.taifex-ticks"></a>
### bawan.derivatives.taifex-ticks — TAIFEX Ticks

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.taifex-ticks.md
- citations:
- TWSEMCPServer/sources/taifex/ticks.py:97-101 (static) sha256:03a9af8df91eaf94b59fb9d4b2671bf421b22606690ba579bea1fc67807d4b1d
- TWSEMCPServer/sources/taifex/ticks.py:73-94 (static) sha256:5bccd735ca077b3556c3cebba52e4c4cc239458814666b22bc8955259b4551c0
- TWSEMCPServer/sources/taifex/ticks.py:48-55 (static) sha256:c82245477114028efa53e8e617a38045af0d70716314f5227fc674d7a61ad7bb

WHEN a caller asks which futures products traded on a trading day, THE TICKS SOURCE SHALL return every distinct product code in that day's tick file, sorted; WHEN a caller asks for one futures contract's trades on a trading day, THE TICKS SOURCE SHALL return that contract's single-month trades in file order (night session, then day session), leaving calendar spreads out, and raise UpstreamFormatError when the header changed or a row does not read as numbers; WHEN a caller asks which trading days have futures tick data, THE TICKS SOURCE SHALL fetch TAIFEX's download page, extract the per-day zip links and RETURN the YYYYMMDD days newest-first, raising UpstreamFormatError when the page links no files at all (a redesigned page).

Derives from twsemcp.sources.taifex.ticks.products, twsemcp.sources.taifex.ticks.trades, twsemcp.sources.taifex.ticks.trading-days
