# Module TWSEMCPServer/tools/mops

<a id="bawan.chips.mops-insiders-tools"></a>
### bawan.chips.mops-insiders-tools — MOPS Insiders Tools

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.mops-insiders-tools.md
- citations:
- TWSEMCPServer/tools/mops/insiders.py:50-82 (static) sha256:699784e9997c83518961ab08eff1d423063a72223415f1b72d61771b5f44ceb6
- TWSEMCPServer/tools/mops/insiders.py:86-120 (static) sha256:320158670362c51165d0b8a9b57cc21fd6253315ed5240b877e0b49bceb202ff
- TWSEMCPServer/tools/mops/insiders.py:33-42 (static) sha256:a7b3124c410bd23a6d066387b4b429efd871e6cec987a023bac339e51ed858fb

WHEN a caller queries a company's director, supervisor, manager, and major-shareholder holdings with an optional ROC/AD year and month (default latest month), THE BAWAN SERVER SHALL return per-insider title, name, shares at election and currently, pledged shares and ratio, plus per-category holding totals capped at 200 rows, or a not-found message when no report exists; WHEN a caller queries a company's insiders' monthly shareholding changes with an optional ROC/AD year and month and an only_changed flag (default true), THE BAWAN SERVER SHALL return each filer's identity, share type, last- and this-month holdings, and nonzero increases/decreases (market trades, other causes, private placements, trusts, pledges), listing only changed filers unless only_changed is false, capped at 200 rows, or a not-found message when no report exists; IF only one of year and month is given, THEN THE BAWAN SERVER SHALL raise a ToolError requiring both or neither; otherwise it SHALL return the (ROC year, month) pair to query — (None, None) for the latest month — validating that month is 1–12.

Derives from twsemcp.tools.mops.insiders.get-company-board-shareholdings, twsemcp.tools.mops.insiders.get-company-insider-holding-changes, twsemcp.tools.mops.insiders.period

<a id="bawan.marketdata.mops-dividend"></a>
### bawan.marketdata.mops-dividend — Query company dividend distribution history

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.mops-dividend.md
- citations:
- TWSEMCPServer/tools/mops/dividend.py:68-116 (static) sha256:83e247bb7aa356d9eb2b0331bde90491137cbb0bdaabb5cffde13ce37834c1f1

WHEN a caller queries a company's dividend distribution from MOPS with a company code, optional ROC/AD start and end years (default last two resolutions, span capped at 10 years), and a year basis (dividend year or board-resolution year), THE BAWAN SERVER SHALL POST the t05st09_2 query and return per-distribution resolution progress, period, meeting dates, net profit, cash and stock dividends for common and special stock, or a not-found message when no data exists.

Derives from twsemcp.tools.mops.dividend.get-company-dividend

<a id="bawan.marketdata.mops-financial-statements-tools"></a>
### bawan.marketdata.mops-financial-statements-tools — MOPS Financial Statements Tools

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.mops-financial-statements-tools.md
- citations:
- TWSEMCPServer/tools/mops/financial_statements.py:81-93 (static) sha256:59751466aebc6dc825da449b12bd5349545dbf8de24c3860f6dc8e8577b0ab13
- TWSEMCPServer/tools/mops/financial_statements.py:97-109 (static) sha256:cdad9edc24d0eaa236d210173dfaede8e7da9137a3c8543dca040cd8f0562a49
- TWSEMCPServer/tools/mops/financial_statements.py:64-77 (static) sha256:335355993af38ff65ef50852c12248db6dd174a03720f9ea1b5f560ea8940707
- TWSEMCPServer/tools/mops/financial_statements.py:46-60 (static) sha256:a016f992d5eceda0f871f64d363b7a1e27df039a703be7c88e447b3a9ad18f0b

WHEN a caller queries a company's balance sheet with an optional AD/ROC year and season (1–4, default latest quarter), THE BAWAN SERVER SHALL return the MOPS balance sheet in the company's industry format with comparison dates, or a not-found message when unavailable; WHEN a caller queries a company's cash-flow statement with an optional AD/ROC year and season (1–4, default latest quarter), THE BAWAN SERVER SHALL return the MOPS year-to-date cash-flow statement in the company's industry format with prior-year comparison, or a not-found message when unavailable; WHEN a caller queries a company's consolidated income statement with an optional AD/ROC year and season (1–4, default latest quarter), THE BAWAN SERVER SHALL return the MOPS income statement in the company's industry format with comparison columns, or a not-found message when unavailable; WHEN a statement query is issued for a company code, THE BAWAN SERVER SHALL fetch the latest quarter when both year and season are empty, validate that year and season (1–4) are given together otherwise, and return the rendered statement or a not-found message.

Derives from twsemcp.tools.mops.financial-statements.get-company-balance-sheet, twsemcp.tools.mops.financial-statements.get-company-cash-flow-statement, twsemcp.tools.mops.financial-statements.get-company-income-statement, twsemcp.tools.mops.financial-statements.query

<a id="bawan.marketdata.mops-monthly-revenue-tools"></a>
### bawan.marketdata.mops-monthly-revenue-tools — MOPS Monthly Revenue Tools

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.mops-monthly-revenue-tools.md
- citations:
- TWSEMCPServer/tools/mops/monthly_revenue.py:69-104 (static) sha256:ef44026c05355a262d77606e67cdca27070dc4815f89ac900faa51d86d884a3a
- TWSEMCPServer/tools/mops/monthly_revenue.py:20-44 (static) sha256:a3cf00e93fb09dac9be8cd7816540e3db7b44f7c4af7d650e9dfecc01d1341fc

WHEN a caller queries a company's monthly revenue with a stock code and optional start/end months, THE BAWAN SERVER SHALL return the latest announced month by default, or a validated month range of at most 12 months, each rendered with MOPS revenue items, the month-over-month rate, and the prior-month comparison, marking unannounced months; WHEN given start and end months in YYYYMM form, THE MONTH-RANGE PARSER SHALL expand them into an inclusive list of (year, month) pairs, or return an error message when the format is invalid, the start is after the end, or the span exceeds the 12-month cap.

Derives from twsemcp.tools.mops.monthly-revenue.get-company-monthly-revenue, twsemcp.tools.mops.monthly-revenue.parse-month-range

<a id="bawan.marketdata.mops-treasury-guarantees"></a>
### bawan.marketdata.mops-treasury-guarantees — MOPS Treasury Guarantees

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.mops-treasury-guarantees.md
- citations:
- TWSEMCPServer/tools/mops/treasury_guarantees.py:77-117 (static) sha256:3b61f113def64a22dd42204365e93abf32d6a33c0b7ed3dc340342d6883caf2f
- TWSEMCPServer/tools/mops/treasury_guarantees.py:31-73 (static) sha256:b00de386f87eac930dc4b123b1af88235bb20290af8811f9c4da6e34e979d765

WHEN a caller queries a company's endorsement-guarantee and fund-lending balances with a stock code and optional year and month, THE BAWAN SERVER SHALL require year and month together (or both empty for the latest month), POST the MOPS legacy page, and render the company's tables, or report no data or raise when the page is not the expected response; WHEN a caller queries treasury-stock (庫藏股) buybacks for a market over a board-resolution date range, optionally filtered by stock code, THE BAWAN SERVER SHALL default the range to the last 90 days and render each case with resolution date, purpose, amount cap, planned shares, price range, buyback period, completion status, and bought shares/amount when execution has begun.

Derives from twsemcp.tools.mops.treasury-guarantees.get-company-lending-and-guarantees, twsemcp.tools.mops.treasury-guarantees.get-treasury-stock-buybacks
