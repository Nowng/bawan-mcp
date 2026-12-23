# Module TWSEMCPServer/tools/market

<a id="bawan.marketdata.market-foreign"></a>
### bawan.marketdata.market-foreign — Query foreign investment share by industry

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.market-foreign.md
- citations:
- TWSEMCPServer/tools/market/foreign.py:15-22 (static) sha256:de504cac52268439615fe92da1ecf89b37df25b737885494ba2a06ba58b08090

WHEN a caller queries the latest-day foreign and mainland-China investment share by industry, THE BAWAN SERVER SHALL fetch the MI_QFIIS_cat dataset and return per-industry company counts, total shares issued, foreign-held shares, and holding ratios, or an empty response when no data exists.

Derives from twsemcp.tools.market.foreign.get-foreign-investment-by-industry

<a id="bawan.marketdata.market-indices"></a>
### bawan.marketdata.market-indices — Market Indices

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.market-indices.md
- citations:
- TWSEMCPServer/tools/market/indices.py:25-28 (static) sha256:1294f140758abecb0dbde3acbae0ff95d6dc1850e72ae6cfffb9048587975371
- TWSEMCPServer/tools/market/indices.py:18-21 (static) sha256:3dcae1a9c1e5b990c6be55008006679197fcda599142071d19f4819b8eb50586
- TWSEMCPServer/tools/market/indices.py:32-35 (static) sha256:4ec2147df6f4da76b1b4a619ed138214a0d4365a4e983f727262bfa88091dab2

WHEN a caller queries the Taipei 50 index, THE BAWAN SERVER SHALL fetch the latest 20 records from the TAI50I indicesReport endpoint and return them formatted; WHEN a caller queries the Formosan (寶島) stock index, THE BAWAN SERVER SHALL fetch the latest 20 records from the FRMSA indicesReport endpoint and return them formatted; WHEN a caller queries the market value-weighted total return index, THE BAWAN SERVER SHALL fetch the latest 20 records from the MFI94U indicesReport endpoint and return them formatted.

Derives from twsemcp.tools.market.indices.get-taiwan-50-index-history, twsemcp.tools.market.indices.get-taiwan-island-index-history, twsemcp.tools.market.indices.get-taiwan-total-return-index

<a id="bawan.marketdata.market-statistics"></a>
### bawan.marketdata.market-statistics — Query 5-second order/trade statistics

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.market-statistics.md
- citations:
- TWSEMCPServer/tools/market/statistics.py:18-54 (static) sha256:d7ae09f4ff08012029261903245e4c8ab0ab9474f8d78f852206eb43e2269152

WHEN a caller queries the 5-second order and trade statistics with an optional record limit (default 20), THE BAWAN SERVER SHALL return the newest records' cumulative bid/ask order counts and volumes, cumulative trade count, volume, and value — or a no-data message when the feed is empty.

Derives from twsemcp.tools.market.statistics.get-real-time-trading-stats
