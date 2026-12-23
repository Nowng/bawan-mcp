# Module TWSEMCPServer/services

<a id="bawan.marketdata.market-snapshot"></a>
### bawan.marketdata.market-snapshot — Market Snapshot

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.market-snapshot.md
- citations:
- TWSEMCPServer/services/market_snapshot.py:121-131 (static) sha256:0de135fb05c685486a421dbde388f8a38856e0c0d6b924cbb8b36a80cbe90e2f
- TWSEMCPServer/services/market_snapshot.py:109-118 (static) sha256:a6f912ad68f52a21113da0d617207ec6a3bb13a3cfa8d8fae7bf4b0e585c47c0
- TWSEMCPServer/services/market_snapshot.py:91-101 (static) sha256:f66abbd6906543a29419a943723c4b93ff4d188f421d53276c38e45e5e628a56

WHEN an industry's members are requested, THE MARKET SNAPSHOT SERVICE SHALL return the industry name and the codes of all listed and OTC stocks in that two-digit industry group, both markets sharing the same industry-code system; WHEN a company's industry is requested, THE MARKET SNAPSHOT SERVICE SHALL return the two-digit industry code from the TWSE company profile endpoint, falling back to scanning the TPEx industry table by company code, or None if neither has it; WHEN the market snapshot service is invoked for listed and/or OTC markets, THE MARKET SNAPSHOT SERVICE SHALL return per-code snapshots and each market's data date for the latest day with valuation data, fetching prices for the date the valuation actually served to avoid mixing days.

Derives from twsemcp.services.market-snapshot.industry-members, twsemcp.services.market-snapshot.industry-of, twsemcp.services.market-snapshot.market-snapshot

<a id="bawan.marketdata.price-series"></a>
### bawan.marketdata.price-series — Price Series

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.price-series.md
- citations:
- TWSEMCPServer/services/price_series.py:115-128 (static) sha256:b0be656dfd89072cd881c2d81b530706f70bb898c186f31399c8a967ab0fe175
- TWSEMCPServer/services/price_series.py:80-103 (static) sha256:b09ee8a56ff3eddea868f494659c72bd25b75d8565105ee003a19dd793e2f1be
- TWSEMCPServer/services/price_series.py:106-112 (static) sha256:4fe33c33e09e45e7487eff8abd0de49e6b8b6f9e8dee7ee265248dcafb68bf4e

WHEN a price series is backward-adjusted for ex-rights events, THE PRICE SERIES SERVICE SHALL multiply each bar before an event's day by that event's factor, leaving bars unaffected by any event unchanged and scaling open/high/low/close of the rest; WHEN a daily price series is requested for a stock over a list of months, THE PRICE SERIES SERVICE SHALL detect the market from the newest month with trades (listed first, then OTC), fetch all months via the detected market's fetcher, and return the market, name, and day-sorted bars, or empty market/name/bars when the stock trades on neither market; WHEN ex-rights events are requested for a stock between start and end, THE PRICE SERIES SERVICE SHALL return the stock's ex-right/ex-dividend results from the listed or OTC source according to market, keeping only rows with the stock's code and both close_before and reference prices, sorted by day.

Derives from twsemcp.services.price-series.adjust-bars, twsemcp.services.price-series.fetch-daily-bars, twsemcp.services.price-series.fetch-exright-events
