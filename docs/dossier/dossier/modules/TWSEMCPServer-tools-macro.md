# Module TWSEMCPServer/tools/macro

<a id="bawan.marketdata.macro-exchange-rates"></a>
### bawan.marketdata.macro-exchange-rates — Query CBC daily inter-bank exchange rates

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.macro-exchange-rates.md
- citations:
- TWSEMCPServer/tools/macro/exchange_rates.py:24-63 (static) sha256:1e3bdc3ecf1d7020b3e5423e662e8f202a1c031f68d082d6192dd26e1420bfc1

WHEN a caller queries central-bank daily inter-bank exchange rates with optional start/end dates and a comma-separated currency filter, THE BAWAN SERVER SHALL return the selected currencies' daily rates — defaulting to the last 10 days when no start date is given and capping any range at the last 120 trading days — or a not-found message when no data or no matching currencies exist.

Derives from twsemcp.tools.macro.exchange-rates.get-exchange-rates

<a id="bawan.marketdata.macro-ndc-indicators"></a>
### bawan.marketdata.macro-ndc-indicators — Macro NDC Indicators

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.macro-ndc-indicators.md
- citations:
- TWSEMCPServer/tools/macro/ndc_indicators.py:33-49 (static) sha256:484351eff6f05365b0c31dd9ea987f8cd1dcbe04cff21939f1ee34660c1e463f
- TWSEMCPServer/tools/macro/ndc_indicators.py:53-65 (static) sha256:0384ad1cb9ad70aa183e8aa306caed1a1447a0d06d4001c36b38b30c57198603

WHEN a caller queries the National Development Council business-cycle data with a month count (1–60, default 12) and a table selector (signal, signal_components, leading, coincident, lagging), THE BAWAN SERVER SHALL return the last N months of that table newest first, or a not-found message when no data is available; WHEN a caller queries the National Development Council purchasing managers' index with a month count (1–60, default 12), THE BAWAN SERVER SHALL return the last N months of manufacturing PMI and non-manufacturing NMI values newest first, or a not-found message when no data is available.

Derives from twsemcp.tools.macro.ndc-indicators.get-business-cycle-indicators, twsemcp.tools.macro.ndc-indicators.get-taiwan-pmi
