# Module TWSEMCPServer/sources/mops

<a id="bawan.chips.mops-insiders"></a>
### bawan.chips.mops-insiders — MOPS Insiders

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.mops-insiders.md
- citations:
- TWSEMCPServer/sources/mops/insiders.py:87-108 (static) sha256:c6b41fbb7411de6037f6c0909c5c796ffb294c7b9fa9ba18830e73a29aa67782
- TWSEMCPServer/sources/mops/insiders.py:111-137 (static) sha256:fb2930cca67dfce40f60225c98d01d696ae519d0cc65a61df8a04dff031cc831
- TWSEMCPServer/sources/mops/insiders.py:78-84 (static) sha256:6e2d74df3e5a73214f39840071185b443088225874fba5e8a4b3f582e9691325

WHEN a caller requests a company's directors' and officers' holdings (MOPS stapap1) for the latest month or a ROC year-month, THE BAWAN SERVER SHALL POST the endpoint and RETURN the per-person holdings as published plus the category totals, note and reason, or None when MOPS has none; changed titles raise UpstreamFormatError; WHEN a caller requests a company's insiders' monthly holding changes (MOPS query6_1) for the latest month or a ROC year-month, THE BAWAN SERVER SHALL POST the endpoint and RETURN each insider's identity, share type, last- and this-month holdings, cumulative pledges and every 本月增加 / 本月減少 movement in the reply's order, or None when MOPS has none; missing required titles or change-group columns raise UpstreamFormatError; WHEN a MOPS table is read, THE BAWAN SERVER SHALL flatten its titles and return them with the data rows, and SHALL raise UpstreamFormatError when any row's width does not match the flattened titles.

Derives from twsemcp.sources.mops.insiders.board-holdings, twsemcp.sources.mops.insiders.insider-changes, twsemcp.sources.mops.insiders.rows

<a id="bawan.marketdata.mops-financial-statements"></a>
### bawan.marketdata.mops-financial-statements — Fetch a MOPS financial statement

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.mops-financial-statements.md
- citations:
- TWSEMCPServer/sources/mops/financial_statements.py:68-99 (static) sha256:6c4784dc501513b720ad493cfbdb9300139527ef30c02a918e9e18be81708e8d

WHEN a caller requests a company's income, balance-sheet or cash-flow statement for a ROC year and season (or the latest quarter), THE BAWAN SERVER SHALL POST the matching MOPS t164sb03/t164sb04/t164sb05 endpoint and RETURN the parsed statement — columns as the published flattened titles after 會計項目, one line per report row — or None when MOPS has none; a missing 會計項目 column or a row that does not match the titles raises UpstreamFormatError.

Derives from twsemcp.sources.mops.financial-statements.financial-statement

<a id="bawan.marketdata.mops-investor-conference"></a>
### bawan.marketdata.mops-investor-conference — MOPS Investor Conference

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.mops-investor-conference.md
- citations:
- TWSEMCPServer/sources/mops/investor_conference.py:50-77 (static) sha256:219e1f4fae4cfeec85816cc7653209c934d63270a565a1f649770ec1dedc935a
- TWSEMCPServer/tools/mops/investor_conference.py:25-70 (static) sha256:abd21759a087a48c50954c6052894a435f45867d57f2b50b52be96470ee9d404

WHEN a caller requests investor conferences of a market (sii / otc / rotc / pub) in a ROC year — optionally a month or a company — THE BAWAN SERVER SHALL POST the legacy ajax_t100sb02_1 page, flatten its two-row header and RETURN the conferences in MOPS's order, or an empty list when the page says 查無資料; a page without the table or a changed header raises UpstreamFormatError; WHEN a caller requests investor-conference (法說會) announcements for a market, year, optional month, and optional stock code, THE BAWAN SERVER SHALL validate the month is 1–12, fetch the matching conferences, sort them by conference date, apply limit/offset paging, and render each row with date, time, place, summary, briefing-file names, and website, or report that no data was found for the scope.

Derives from twsemcp.sources.mops.investor-conference.investor-conferences, twsemcp.tools.mops.investor-conference.get-investor-conferences

<a id="bawan.marketdata.mops-legacy"></a>
### bawan.marketdata.mops-legacy — Flatten two-row MOPS headers to names

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.mops-legacy.md
- citations:
- TWSEMCPServer/sources/mops/legacy.py:16-26 (static) sha256:e1155e7975bbe5df032ff327fab4dc535fe69ddd349d92234f6c06c7f49704d6

WHEN a legacy MOPS table heads its columns with two rows, THE BAWAN SERVER SHALL produce one name per data cell — group columns become "group/sub" (e.g. 買回價格區間/最低), every other cell keeps its own name — and SHALL raise UpstreamFormatError when the second row no longer holds the groups' names in order.

Derives from twsemcp.sources.mops.legacy.two-row-header

<a id="bawan.marketdata.mops-major-news"></a>
### bawan.marketdata.mops-major-news — MOPS Major News

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.mops-major-news.md
- citations:
- TWSEMCPServer/sources/mops/major_news.py:73-80 (static) sha256:0133e89f0153a93657b32cc72033ab2cd0acb4b91efdd0a6f31279ea32cc92cc
- TWSEMCPServer/sources/mops/major_news.py:103-111 (static) sha256:9fa590149dbc2387c43d2494632325a751d3129541ceb8379cbce96f27d14a1f
- TWSEMCPServer/sources/mops/major_news.py:114-118 (static) sha256:8a99aa54b0cb289906d4fe81b0571bba0b0227c4fbbfc2fff47213746cc0b05f
- TWSEMCPServer/sources/mops/major_news.py:121-138 (static) sha256:a12f0c47e0c404b075df9550144c9e8aa6eb7deba8fb0e032532bc7ec74412ee
- TWSEMCPServer/tools/mops/major_news.py:108-126 (static) sha256:23bc6b71418a0b94169faae37cbe286936df464cad58ca69f625f323299478e2

WHEN a MOPS news reply is read, THE BAWAN SERVER SHALL flatten its titles, locate the required columns by name and return the column map with the rows, raising UpstreamFormatError when a required column is missing or a row's width does not match the titles; WHEN a caller requests a company's announcements for a ROC year, THE BAWAN SERVER SHALL POST MOPS t05st01 and RETURN the CompanyNews — the company name and every announcement in MOPS's order — or None when MOPS has none; changed titles raise UpstreamFormatError; WHEN a caller requests every announcement MOPS lists for a day (YYYYMMDD), THE BAWAN SERVER SHALL split the date into ROC year, month and day, POST MOPS t05st02 and RETURN the announcements, or an empty list when there are none; WHEN a caller follows an announcement's full-text link, THE BAWAN SERVER SHALL POST the link's api name and parameters and RETURN the AnnouncementDetail — date, time, spokesperson and title, subject, clause, fact date and the 說明 text — or None when MOPS has none; changed titles raise UpstreamFormatError; WHEN a caller queries major information (重大訊息) with an optional company code, date, year, market filter, limit and offset, THE BAWAN SERVER SHALL list that company's yearly announcements newest-first with full text when a code is given, or the whole market's announcement subjects for a day when no code is given.

Derives from twsemcp.sources.mops.major-news.columns, twsemcp.sources.mops.major-news.company-news, twsemcp.sources.mops.major-news.market-news, twsemcp.sources.mops.major-news.news-detail, twsemcp.tools.mops.major-news.get-company-major-news

<a id="bawan.marketdata.mops-monthly-revenue"></a>
### bawan.marketdata.mops-monthly-revenue — Fetch a company's monthly revenue report

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.mops-monthly-revenue.md
- citations:
- TWSEMCPServer/sources/mops/monthly_revenue.py:48-72 (static) sha256:2413261d43c3075068c4881bfe17baad468713d064006f920e057118b91bea93

WHEN a caller requests a company's revenue report for a CE year-month (or the latest one), THE BAWAN SERVER SHALL POST MOPS t05st10_ifrs and RETURN the MonthlyRevenue — company name, the Gregorian period parsed from yymm, and every 項目 / 營業收入淨額 item in MOPS's order — or None when MOPS has none; a changed 項目 title or a row that does not match the titles raises UpstreamFormatError.

Derives from twsemcp.sources.mops.monthly-revenue.monthly-revenue

<a id="bawan.marketdata.mops-t35sc09"></a>
### bawan.marketdata.mops-t35sc09 — Fetch MOPS treasury buyback summary

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.mops-t35sc09.md
- citations:
- TWSEMCPServer/sources/mops/t35sc09.py:72-113 (static) sha256:015e981e4d2b8c6d7329ae3bc60ed965a97569f82a9e5b01cba9c67145f95499

WHEN a caller requests the buybacks a board resolved on within a CE date range for a market (sii / otc / rotc / pub), THE BAWAN SERVER SHALL POST the legacy ajax_t35sc09 page, flatten its repeated two-row headers and RETURN every buyback row in MOPS's order, or None when the page says 查無所需資料; a page without the table or a changed header raises UpstreamFormatError.

Derives from twsemcp.sources.mops.t35sc09.treasury-buybacks
