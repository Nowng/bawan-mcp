# Module TWSEMCPServer/tools/etf

<a id="bawan.marketdata.etf-daily-nav"></a>
### bawan.marketdata.etf-daily-nav — ETF Daily NAV

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.etf-daily-nav.md
- citations:
- TWSEMCPServer/tools/etf/daily_nav.py:77-113 (static) sha256:1486de2ca1225c047bfddcc40d6edc3d6425c4756d373e3f54c0a7151792e0dc
- TWSEMCPServer/tools/etf/daily_nav.py:71-113 (static) sha256:62b4098c6316e89d1af6fa14d6dc1369744a2e06af63334e316ccc4bbd9d1ade

WHEN a caller queries ETF daily NAV data with optional comma-separated codes, sort key, and limit (max 100), THE BAWAN SERVER SHALL fetch the MIS all-ETF feed with a 30-second cache, return formatted rows for the requested codes noting any not found, or otherwise return a ranked leaderboard (by scale, premium, discount, creation, or redemption) of up to limit ETFs; empty data yields a no-data message; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the ETF daily NAV / premium-discount tool with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.etf.daily-nav.get-etf-daily-nav, twsemcp.tools.etf.daily-nav.register-tools

<a id="bawan.marketdata.etf-holdings"></a>
### bawan.marketdata.etf-holdings — ETF Holdings

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.etf-holdings.md
- citations:
- TWSEMCPServer/tools/etf/holdings.py:74-131 (static) sha256:60c08f183a71dde51c5203f08cb47e92707be1b7027906b4c202e23eace04ea9
- TWSEMCPServer/tools/etf/holdings.py:68-131 (static) sha256:8723f800d5d354443db535b5a536535562b58b61f2e5addddb6b8ad82396ff79

WHEN a caller queries ETF holdings by code with an optional period and quarterly flag, THE BAWAN SERVER SHALL reject empty codes and periods outside the available months, resolve the ETF's SITCA fund name and class from the latest statement (or the period-appropriate name by fund ID for past periods, since funds get renamed), match the fund's holdings rows by exact normalized fund name, and RETURN ranked holdings with the total NAV percentage — or explanatory no-data messages for futures ETFs, foreign-currency class codes, and newly listed ETFs; a changed SITCA column layout raises a ValueError; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the ETF holdings (constituents) tool with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.etf.holdings.get-etf-holdings, twsemcp.tools.etf.holdings.register-tools

<a id="bawan.marketdata.etf-info"></a>
### bawan.marketdata.etf-info — ETF Info

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.etf-info.md
- citations:
- TWSEMCPServer/tools/etf/info.py:94-147 (static) sha256:383bcacab74becfd245c00f0b67ed2c5dd07e9e27dfe79a484612f4e1ca27c3b
- TWSEMCPServer/tools/etf/info.py:48-147 (static) sha256:d380151ef5f860040cc85b1641dd675ddbafeb150e11469a8fb2a54b72424aea
- TWSEMCPServer/tools/etf/info.py:66-90 (static) sha256:a3d6341950fbf1efaea9612f3f8f10d05d4e7b4459df63e977149305d76d98b5

WHEN a caller queries ETF basic information with an optional code, issuer, category, keyword, limit, and offset, THE BAWAN SERVER SHALL return the full single-ETF report when a code is given, or otherwise build a list from SITCA records supplemented with TWSE t187ap47_L rows (covering futures-trust and foreign-currency codes SITCA lacks), filter it by the keyword matchers, sort by code, and RETURN the paginated list; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the ETF basic-info tool with the MCP instance and wire its SITCA, TWSE openapi, and TPEx source helpers, using an injected API client or a singleton API client; WHEN a single ETF code is looked up, THE BAWAN SERVER SHALL gather its records from SITCA (manager, inception, category, index, distribution), TWSE t187ap47_L (fund metadata minus the 出表日期 field), and TPEx (fees and trading rules), and RETURN a combined report or a not-found message when no source has the code.

Derives from twsemcp.tools.etf.info.get-etf-info, twsemcp.tools.etf.info.register-tools, twsemcp.tools.etf.info.single

<a id="bawan.marketdata.etf-monthly-stats"></a>
### bawan.marketdata.etf-monthly-stats — ETF Monthly Stats

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.etf-monthly-stats.md
- citations:
- TWSEMCPServer/tools/etf/monthly_stats.py:122-159 (static) sha256:f436d241955d4e5a705710848a90cc39dffed6fd16ab19b9401c097ebe2ed6ed
- TWSEMCPServer/tools/etf/monthly_stats.py:94-118 (static) sha256:32715e9e6c0b6f85cdb55b7ee88d13a306135ea003f2d95dd1433f332e685ad2
- TWSEMCPServer/tools/etf/monthly_stats.py:90-159 (static) sha256:047496f186f5522595ca3cc9e43392112a96980362dc35ef0edeaa28683bb463

WHEN a caller queries ETF monthly statistics with optional code, months (max 24), period, sort key, and limit (max 100), THE BAWAN SERVER SHALL validate the period against the available months (raising a ToolError otherwise), return the per-code monthly history when a code is given, or otherwise rank that month's funds by scale, holders, net flow, or regular-investment amount and RETURN the top-limit lines, or a no-data message when the month has no records; WHEN an ETF code's history is requested, THE BAWAN SERVER SHALL resolve the code to its 基金統編 in the newest month (older months lack 證券代號), walk back up to the requested number of months querying by fund ID, pick the row matching the code or its share class (stopping before the fund existed), and RETURN month-by-month formatted lines from newest to oldest — or not-found / not-yet-published messages; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the ETF monthly statistics tool (with its per-code history helper) with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.etf.monthly-stats.get-etf-monthly-stats, twsemcp.tools.etf.monthly-stats.history, twsemcp.tools.etf.monthly-stats.register-tools
