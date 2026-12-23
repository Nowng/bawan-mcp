# Module TWSEMCPServer/tools/company

<a id="bawan.marketdata.company-basic-info"></a>
### bawan.marketdata.company-basic-info — Company Basic Info

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.company-basic-info.md
- citations:
- TWSEMCPServer/tools/company/basic_info.py:368-398 (static) sha256:8ca66505f23c25275d8da3d048030e1dc58498a59340cae7b7b12776980a9702
- TWSEMCPServer/tools/company/basic_info.py:221-250 (static) sha256:fe064794832d888d0fa0bf50087564868be29ecfd1ea21d74965492bebe4fa32
- TWSEMCPServer/tools/company/basic_info.py:180-217 (static) sha256:c749a7a5f998cc925d8e873a6f81a5f2c6aa5770a1d69a3f7c49aa0ebbf1594a
- TWSEMCPServer/tools/company/basic_info.py:254-269 (static) sha256:2bba72f808f90424c766892ca1fdcc28215c4622361bcf06f30e525bcd7cd523
- TWSEMCPServer/tools/company/basic_info.py:147-176 (static) sha256:0dbdd20cae4c4cc20a2320413472e9870874292ff253f6bcd4647f47a135c97c
- TWSEMCPServer/tools/company/basic_info.py:402-414 (static) sha256:015ad1bd9592baa186c1eac9a91394d64bae54b2115fe6280fe258445757e88c
- TWSEMCPServer/tools/company/basic_info.py:311-327 (static) sha256:dc65e37185d212c61090f7e72b4824374e569e806554fa48b4ee48db8107bc47
- TWSEMCPServer/tools/company/basic_info.py:273-307 (static) sha256:de0a410a79a4bae19faf8648547b4b6667d59c9be2cba79fd45b9cde749072e9
- TWSEMCPServer/tools/company/basic_info.py:331-364 (static) sha256:d150eef700a4b2a508b5d3244f5e48840f4e0bc75dc8b07e403b25ad5891aef8

WHEN queried for 營業範圍重大變更, THE TOOL SHALL keep only rows with both 公司代號 and 公司名稱, apply the optional name filter, and return the paginated rows with year/quarter and a truncated change description — or the 查無 message when no row qualifies; WHEN queried for the 民國103年 CSR-report companies, THE TOOL SHALL return the rows with meaningful 公司代號/公司名稱; IF the TWSE-delisted static endpoint errors (302 to its 404) or returns nothing, THEN answer with a fixed notice that the source is gone and suggest recent ESG endpoints or company announcements instead of a generic failure — while other endpoints let exceptions propagate; WHEN queried for 獨立董監事兼任情形, THE TOOL SHALL list each company with such data once, sorted by code, with a header carrying the total and page span plus a more-rows hint — applying the optional name filter (答 with 查無符合 when nothing matches) and returning an out-of-range notice when the offset is past the end; WHEN queried for 董監事持股不足連續達3個月以上, THE TOOL SHALL list every non-empty duration bucket (連續不足達3個月 through 12個月 and 逾1年以上) with its company codes, or return the 查無 message when the source has no data; WHEN queried for 董監事持股不足法定成數, THE TOOL SHALL fetch the summary list, keep only companies whose director or supervisor shortfall is recorded, apply the optional company-name filter, and return the paginated rows — or the 查無 message when the source has no data; WHEN queried for 董監事質權設定占實際持有股數, THE TOOL SHALL group the companies under each 質權比例 bucket that has entries, or return the 查無 message when the source has no data; WHEN given a stock code, THE TOOL SHALL return that company's 股東會公告 with its meaningful fields; IF no row exists for the code, THEN answer 查無, and IF the row lacks meaningful fields, THEN say the announcement data is invalid or incomplete; WHEN queried for 股東會公告, THE TOOL SHALL keep only rows with meaningful 公司代號, 公司名稱, meeting date, and meeting type, apply the optional name filter, and return the paginated announcements — or a 查無有效 message when no row qualifies; WHEN queried for 股東會日期地點電子投票, THE TOOL SHALL keep only rows with meaningful meeting date, location, and e-voting flag, apply the optional name filter, and return the paginated rows — or a 查無有效 message when no row qualifies.

Derives from twsemcp.tools.company.basic-info.get-companies-with-business-scope-changes, twsemcp.tools.company.basic-info.get-companies-with-csr-reports-103, twsemcp.tools.company.basic-info.get-companies-with-independent-directors, twsemcp.tools.company.basic-info.get-company-board-insufficient-shares-consecutive, twsemcp.tools.company.basic-info.get-company-board-insufficient-shares, twsemcp.tools.company.basic-info.get-company-board-pledged-shares, twsemcp.tools.company.basic-info.get-company-shareholder-meeting-announcements-by-code, twsemcp.tools.company.basic-info.get-company-shareholder-meeting-announcements, twsemcp.tools.company.basic-info.get-company-shareholder-meeting-dates

<a id="bawan.marketdata.company-earnings-forecast-achievement"></a>
### bawan.marketdata.company-earnings-forecast-achievement — Company Earnings Forecast Achievement

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.company-earnings-forecast-achievement.md
- citations:
- TWSEMCPServer/tools/company/financials.py:42-43 (static) sha256:0e767f0bfb8d076ccca5f76f84847ee4de48c03716823112fcd225ff69021634

WHEN a caller requests a listed company's quarterly comprehensive-earnings forecast achievement status (opendata t187ap15_L, simplified variant) by stock code, THE BAWAN SERVER SHALL fetch the dataset through the company tool factory and RETURN the record formatted as properties; IF no record exists for the requested code the factory SHALL return its no-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. Source block: CompanyToolSpec table entry at financials.py:42-43.

<a id="bawan.marketdata.company-eps-statistics"></a>
### bawan.marketdata.company-eps-statistics — Company Industry EPS Statistics

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.company-eps-statistics.md
- citations:
- TWSEMCPServer/tools/company/basic_info.py:107-108 (static) sha256:37670cb79f4883998977e6b2d0b800d61854a632f2d3c774795259c614f5c51e

WHEN a caller requests per-industry EPS statistics by stock code (opendata t187ap14_L), THE BAWAN SERVER SHALL fetch the industry EPS statistics dataset through the company tool factory and RETURN the record formatted as properties; IF no record exists for the requested code the factory SHALL return its no-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. No predecessor spec node exists in the TWSE store; the source block is the CompanyToolSpec table entry at basic_info.py:107-108.

<a id="bawan.marketdata.company-esg"></a>
### bawan.marketdata.company-esg — Company ESG Profiles

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.company-esg.md
- citations:
- TWSEMCPServer/tools/company/esg.py:67-87 (static) sha256:df188d810525ca6f57b9edee13bbece74ccbe354cff27b83c650148965d3f308
- TWSEMCPServer/tools/company/esg.py:91-121 (static) sha256:e3876fe69358aefea44b21ab2f79f0c520388c027f52877f09837b10c1de1cbc
- TWSEMCPServer/tools/company/esg.py:125-145 (static) sha256:1804fca295c8a902808889e9a0ab1532d3a726c02ad56f818f9ceff330f7ce9c
- TWSEMCPServer/tools/company/esg.py:53-145 (static) sha256:e788e8322673bf312e80d821fa0df3bc3cec2e75d8865554c76fec4f4b33274a

WHEN a caller requests listed companies that reported losses from anticompetitive litigation, THE BAWAN SERVER SHALL fetch the ESG disclosure dataset, filter out records with zero or N/A loss amounts, and RETURN a formatted list of the remaining companies or a message stating that no company reported such losses; WHEN a caller requests listed companies that reported inclusive finance activity, THE BAWAN SERVER SHALL fetch the ESG disclosure dataset, filter out records whose small-business/community loan counts, loan balances, and financial-education participant counts are zero or N/A, and RETURN a formatted report of the remaining companies or a no-data message; WHEN a caller requests listed companies that reported refineries located in populated areas, THE BAWAN SERVER SHALL fetch the ESG disclosure dataset, filter out records with zero or N/A refinery counts, and RETURN a formatted list of the remaining companies or a message stating that no company reported such refineries; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the company ESG tool suite (governance, climate, risk, supply chain, and other ESG disclosures) via the company tool factory and define the cross-company ESG query tools, using an injected API client or a singleton API client.

Derives from twsemcp.tools.company.esg.get-companies-with-anticompetitive-losses, twsemcp.tools.company.esg.get-companies-with-inclusive-finance-data, twsemcp.tools.company.esg.get-companies-with-refineries-in-populated-areas, twsemcp.tools.company.esg.register-tools

<a id="bawan.marketdata.company-financials"></a>
### bawan.marketdata.company-financials — Company Financials

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.company-financials.md
- citations:
- TWSEMCPServer/tools/company/financials.py:65-116 (static) sha256:8a014e57c1697760df5d8363abf2b617e15a72eead1873a0c08d3b8a7a5c8942
- TWSEMCPServer/tools/company/financials.py:53-116 (static) sha256:9aa86c70ec351f8ed3e4510088d2807ae1c0e2e4fab9b5c86b5ffc1171db7dad

WHEN a caller requests the profitability analysis summary, THE BAWAN SERVER SHALL fetch the t187ap17_L dataset, sort it by the selected field and direction (numeric fields ranked with missing/N/A values treated as negative infinity), apply limit/offset pagination capped at 100 rows, and RETURN a formatted page of revenue, margin, and net-margin figures or an out-of-range message when the offset exceeds the data; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the company financials tool suite (earnings forecast achievement, audit variance, profitability analysis, supervisor acknowledgment) via the company tool factory and define the profitability analysis summary tool with sorting and pagination, using an injected API client or a singleton API client.

Derives from twsemcp.tools.company.financials.get-company-profitability-analysis-summary, twsemcp.tools.company.financials.register-tools

<a id="bawan.marketdata.company-governance-info"></a>
### bawan.marketdata.company-governance-info — Company Governance Information

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.company-governance-info.md
- citations:
- TWSEMCPServer/tools/company/esg.py:10-11 (static) sha256:172da7308d761cac19abed0db6ae21aea116dac1b7e8074322bf8c11abef6daa

WHEN a caller requests a listed company's corporate-governance information by stock code (opendata t187ap46_L_9), THE BAWAN SERVER SHALL fetch the governance dataset through the company tool factory and RETURN the record formatted as properties; IF no record exists for the requested code the factory SHALL return its no-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. Source block: CompanyToolSpec table entry at esg.py:10-11.

<a id="bawan.marketdata.company-listing"></a>
### bawan.marketdata.company-listing — Company Listing

- type: requirement
- ears: state
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.company-listing.md
- citations:
- TWSEMCPServer/tools/company/listing.py:48-60 (static) sha256:b3535aa7de561d1c716980ee20ef527840f89426f987ba119d156d8cda6cf9f9
- TWSEMCPServer/tools/company/listing.py:98-102 (static) sha256:f20e07a1356169bfde62ab3c5570f524dd84b7a8f69c886f76188eae95a7862b

WHILE a /company/applylistingLocal row is served under shifted keys (its ApplicationDate holds a company name rather than a date), THE BAWAN SERVER SHALL remap the nine served columns to their true columns, blank the regulator-approval ListingDate column absent from this layout, and pass already-correct rows through unchanged; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the company listing tools (foreign and local listing applications, recently listed companies, suspended companies) via the list-tool factory.

Derives from twsemcp.tools.company.listing.normalize-local-application, twsemcp.tools.company.listing.register-tools

<a id="bawan.marketdata.company-news"></a>
### bawan.marketdata.company-news — Company News

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.company-news.md
- citations:
- TWSEMCPServer/tools/company/news.py:63-72 (static) sha256:5e9d974ff342d300f9b67d862992ae266f8014158314ccb7a8c7c2987977ae41
- TWSEMCPServer/tools/company/news.py:16-59 (static) sha256:9525bfc43af8d99cfaac57500d8c4cf25852c6b14da12a410ed95ef2d9f30369
- TWSEMCPServer/tools/company/news.py:10-72 (static) sha256:dabcd4abfd1a37f821fdfc92d01247682b86388eff847deeab8368be399b758c

WHEN a caller requests TWSE event announcements with a top count (default 10, or 0 for all), THE BAWAN SERVER SHALL fetch the event list, truncate it to the requested count when positive, and RETURN the formatted records or an empty string; WHEN a caller requests TWSE news with optional Gregorian YYYYMMDD start and end dates, THE BAWAN SERVER SHALL default a missing date to the corresponding end of the month of the other date (both missing defaults to the current month, honoring leap years), convert the range to ROC dates, fetch the news list, filter items whose Date falls in the range, and RETURN the formatted records or an empty string; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the news and major-announcement tools (TWSE news lookup and TWSE events) with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.company.news.get-twse-events, twsemcp.tools.company.news.get-twse-news, twsemcp.tools.company.news.register-tools

<a id="bawan.marketdata.company-profile"></a>
### bawan.marketdata.company-profile — Company Basic Profile

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.company-profile.md
- citations:
- TWSEMCPServer/tools/company/basic_info.py:103-104 (static) sha256:48e3857e39f4e56bd08709f90dc587a93309b5dc5a95fdde39c9326818c5016e

WHEN a caller requests a listed company's basic profile by stock code (opendata t187ap03_L), THE BAWAN SERVER SHALL fetch the company basic-information dataset through the company tool factory and RETURN the record formatted as properties: industry category, chairman, general manager, establishment and listing dates, paid-in capital, address, website, and related fields; IF no record exists for the requested code the factory SHALL return its no-data message. This tool is one of the P3e gap-fill ports: it was referenced by ported prompt templates but missing from the server's registered tool set (P3d impl-map R1).

<a id="bawan.marketdata.company-profitability-analysis"></a>
### bawan.marketdata.company-profitability-analysis — Company Profitability Analysis

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.company-profitability-analysis.md
- citations:
- TWSEMCPServer/tools/company/financials.py:46-47 (static) sha256:46614ed2f8d43a3a40eff514c25dbb01bb3e03f21eab830fd48599b59451d004

WHEN a caller requests a listed company's profitability analysis (營益分析, opendata t187ap17_L) by stock code, THE BAWAN SERVER SHALL fetch the profitability dataset through the company tool factory and RETURN the record formatted as properties; IF no record exists for the requested code the factory SHALL return its no-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. Source block: CompanyToolSpec table entry at financials.py:46-47.

<a id="bawan.marketdata.company-quarterly-audit-variance"></a>
### bawan.marketdata.company-quarterly-audit-variance — Company Quarterly Audit Variance

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.company-quarterly-audit-variance.md
- citations:
- TWSEMCPServer/tools/company/financials.py:44-45 (static) sha256:66cd5e0ff27371172b49e1f01d811d5660bdd19c573ab8c59d56ec51a2faad40

WHEN a caller requests the stocks whose audited/reviewed quarterly figures deviate from the quarterly forecast by ten percent or more (opendata t187ap16_L, simplified variant) by stock code, THE BAWAN SERVER SHALL fetch the dataset through the company tool factory and RETURN the record formatted as properties; IF no record exists for the requested code the factory SHALL return its no-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. Source block: CompanyToolSpec table entry at financials.py:44-45.

<a id="bawan.marketdata.market-disposal-stocks"></a>
### bawan.marketdata.market-disposal-stocks — Market Disposal Stocks

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.market-disposal-stocks.md
- citations:
- TWSEMCPServer/tools/company/basic_info.py:50-56 (static) sha256:17401184829146c62aa793506ee07ff7128685881c784cf3465300134bd53cc8

WHEN a caller requests the stocks the central market has announced as under disposal (endpoint /announcement/punish; optional stock-name keyword filter; limit/offset paging), THE BAWAN SERVER SHALL fetch the disposal-announcement feed through the list tool factory, apply the stock-name keyword filter when provided, paginate the result, and RETURN one line per stock formatted as name, code, disposal measures, and disposal reasons; IF the feed returns no rows the factory SHALL return its empty-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. Source block: ListToolSpec entry at basic_info.py:50-56.
