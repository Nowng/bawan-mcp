# Module TWSEMCPServer/sources/tdcc

<a id="bawan.chips.tdcc-opendata"></a>
### bawan.chips.tdcc-opendata — Fetch a stock's latest holding distribution

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.tdcc-opendata.md
- citations:
- TWSEMCPServer/sources/tdcc/opendata.py:40-69 (static) sha256:8e142908aedf7fd23dd09d6b1421b94e9f839ca397eff1258530bec16950d892

WHEN a caller asks for a security's holding-size distribution, THE OPENDATA SOURCE SHALL download TDCC's open-data 1-5 CSV (cached for an hour), parse the rows for that code and RETURN its date and holding levels, or None when the file has no rows for the code; it raises UpstreamFormatError on a changed header, a wrong-width row, or numbers or dates that no longer parse.

Derives from twsemcp.sources.tdcc.opendata.latest-distribution

<a id="bawan.chips.tdcc-qry-stock"></a>
### bawan.chips.tdcc-qry-stock — Query one week's distribution by code

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.tdcc-qry-stock.md
- citations:
- TWSEMCPServer/sources/tdcc/qry_stock.py:103-120 (static) sha256:a1a2d13fa2b32b76985e78036795c954dd27c7341ad7941353ed674892bf1511

WHEN a caller asks for a security's holding distribution in one of the query page's weeks, THE STOCK-QUERY SESSION SHALL POST that week with the one-time token the previous reply issued, RETURN the parsed distribution when the table carries a 合計 row, None when TDCC answers 查無此資料, and raise UpstreamFormatError when the reply carries neither; it reloads the page for a fresh token when the reply has none.

Derives from twsemcp.sources.tdcc.qry-stock.week
