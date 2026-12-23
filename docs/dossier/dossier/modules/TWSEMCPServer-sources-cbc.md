# Module TWSEMCPServer/sources/cbc

<a id="bawan.marketdata.exchange-rates"></a>
### bawan.marketdata.exchange-rates — Fetch the CBC daily exchange-rate table

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.exchange-rates.md
- citations:
- TWSEMCPServer/sources/cbc/exchange_rates.py:53-75 (static) sha256:ed5122ef8b2e30d494bf7ef93d06e795259975dd3e7337449beb2c38c55709c1

WHEN a caller requests the central bank's daily exchange rates, THE BAWAN SERVER SHALL fetch the whole BP01D01 file over HTTP (cached for one hour) and RETURN the RateTable of every currency rate since 1993, or None when the file holds no currencies or days; a changed JSON shape, row width, date or rate value raises UpstreamFormatError.

Derives from twsemcp.sources.cbc.exchange-rates.exchange-rates
