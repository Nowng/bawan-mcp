# Module TWSEMCPServer/sources/ndc

<a id="bawan.marketdata.ndc-indicators"></a>
### bawan.marketdata.ndc-indicators — NDC Indicators

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.ndc-indicators.md
- citations:
- TWSEMCPServer/sources/ndc/indicators.py:90-103 (static) sha256:812c1b5808b497693c146cf960a63c53e668c9f0104a572d07b5160048626e05
- TWSEMCPServer/sources/ndc/indicators.py:70-87 (static) sha256:a702496dab518fb20a5e70df43f58da1d1c1dec18b7c17edf531ae8198201cde
- TWSEMCPServer/sources/ndc/indicators.py:106-110 (static) sha256:0365ab303de9ee2d6357ab566349b468340394fceb517fd2dff1c943fa2da242

WHEN a caller requests one of the 國發會 business-cycle tables (signal, signal components, leading, coincident or lagging), THE BAWAN SERVER SHALL download the 6099 zip, read the matching UTF-8 CSV out of it and RETURN the monthly table, or None when its CSV has no rows; a download that is not a zip, a missing CSV or a changed layout raises UpstreamFormatError; WHEN an NDC monthly CSV is parsed, THE BAWAN SERVER SHALL return a MonthlyTable of year-month rows with one value per series column (None for "-" or empty), or None when the text has no data rows; a row width or a Date that is not YYYYMM raises UpstreamFormatError; WHEN a caller requests the 國發會 purchasing managers' indices, THE BAWAN SERVER SHALL download the 6100 CSV and RETURN its monthly Date, PMI and NMI table, or None when the CSV has no rows; a changed layout raises UpstreamFormatError.

Derives from twsemcp.sources.ndc.indicators.business-cycle, twsemcp.sources.ndc.indicators.monthly-table, twsemcp.sources.ndc.indicators.pmi
