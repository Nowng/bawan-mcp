# Module TWSEMCPServer/tools/realtime

<a id="bawan.marketdata.realtime-quote"></a>
### bawan.marketdata.realtime-quote — Query real-time quotes

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.realtime-quote.md
- citations:
- TWSEMCPServer/tools/realtime/stock_info.py:18-114 (static) sha256:dccd40e268c08efb78e6e2a6c5d0aca813c571d4261b6de4187473c3cce9e91a

WHEN a caller queries real-time quotes for a list of stock codes, THE BAWAN SERVER SHALL fetch the MIS quote API for the listed codes, retry unmatched codes with the OTC prefix, and render each found security with last price, open/high/low/previous close, volume, computed change and percent change, limit-up/down, best bid/ask ladder, and timestamp, or report that no quote data exists.

Derives from twsemcp.tools.realtime.stock-info.get-realtime-quote
