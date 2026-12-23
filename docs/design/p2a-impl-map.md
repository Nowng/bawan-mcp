# P2a (marketdata) Implementation Map

**Scope:** 66 confirmed spec nodes `bawan.marketdata.*` in `/mnt/md0/raid0_home/sensei/works/stock/../../../.wagui/stores/bawan/specs/requirements/`.
**Oracle:** `TWSEMCPServer/` reference code (ground truth). Where a spec and the reference disagree, it is FLAGGED below (not resolved).
**Target layout:** MCP tools → `bawan-mcp/bawan/market_data/`; data-source clients → `bawan-mcp/bawan/sources/` (registry `_INFRASTRUCTURE_PACKAGES`, excluded from tool discovery).
**Method:** every node's frontmatter `sources[]` was extracted from disk and verified to resolve against the actual reference files (paths exist, line ranges in range, def/class names match). Reference column below = spec frontmatter (authoritative).
**ID convention:** all node ids carry prefix `bawan.marketdata.`; the Per-node map uses the short suffix for width. Full id = `bawan.marketdata.<suffix>`.

---

## 1. Per-node map (66 rows)

Classification key: **FL**=FACTORY-LIST, **FC**=FACTORY-COMPANY, **CT**=CUSTOM-TOOL, **SC**=SOURCE-CLIENT, **OT**=OTHER.
Complexity: **S**imple / **M**edium / **C**omplex.

| id | title | cls | reference (file:lines) | interfaces / what it does | deps | cx |
|----|-------|-----|------------------------|---------------------------|------|----|
| all-stocks-daily-close | All Stocks Daily Close | CT | tools/history/all_stocks_daily_close.py:15-74 | iterate all listed stocks → fetch daily close per stock (aggregation) | stock-daily-source; company list | M |
| bwibbu-source | Fetch daily valuation ratios for all stocks | SC | sources/twse/bwibbu_d.py:52-77 | `valuation_ratios()` → ValuationReport (P/E, div-yield, P/B) via `fetch_json` https://www.twse.com.tw/rwd/zh/afterTrading/BWIBBU_d | column-normalization | S |
| bwibbu-valuation | Market Valuation Ratios | CT | tools/history/bwibbu_all.py:15-79 | thin MCP tool over bwibbu-source | bwibbu-source | S |
| column-normalization | Column Normalization | OT | sources/columns.py:8-36 | shared helpers `column_index`, `qualified_fields` — prerequisite for all source clients | — (prereq) | S |
| company-basic-info | Company Basic Info | CT | tools/company/basic_info.py:147-414 (9 ranges) | 9 custom company tools (basic_info.py:147-414); SAME FILE also holds SIMPLE_LIST_TOOLS(6)+SIMPLE_BASIC_INFO_TOOLS(14) NOT in mined range → see Conflict #1 | P1 factory; t187ap endpoints | C |
| company-esg | Company ESG Profiles | CT | tools/company/esg.py:53-145 | 3 custom filter tools via `has_meaningful_data`; SAME FILE holds SIMPLE_ESG_TOOLS(20) NOT mined → Conflict #1 | P1 factory; formatters | C |
| company-financials | Company Financials | CT | tools/company/financials.py:53-116 | custom `get_company_profitability_analysis_summary` (t187ap17_L sort + Page max_limit=100); SAME FILE holds SIMPLE_FINANCIAL_TOOLS(4) NOT mined → Conflict #1 | P1 factory; pagination | C |
| company-listing | Company Listing | FL | tools/company/listing.py:48-60,98-102 | 4 ListToolSpec loop: /company/applylistingForeign, newlisting, suspendListingCsvAndHtml, applylistingLocal (+`normalize_local_application` shifts column keys) | P1 factory | M |
| company-news | Company News | CT | tools/company/news.py:10-72 | company vs market news (t05st01/t05st02 + detail) | MOPS client | M |
| dividend-schedule | Fetch dividend and rights schedule | FL | tools/trading/dividend_schedule.py:15-26 | single factory-able tool /exchangeReport/TWT48U_ALL (ref returns full list; factory adds limit/offset) | P1 factory | S |
| etf-daily-nav | ETF Daily NAV | CT | tools/etf/daily_nav.py:71-113 | MIS https://mis.twse.com.tw/stock/data/all_etf.txt (cache_ttl=30) NAV lookup | MIS helper | M |
| etf-holdings | ETF Holdings | CT | tools/etf/holdings.py:68-131 | SITCA IN2629/IN2630 + `etf_statement` name resolution (`fund_name_key` exact, 318/340) | sitca-client | C |
| etf-info | ETF Info | CT | tools/etf/info.py:48-147 | SITCA etf_info + tpex_etf_detail merge | sitca-client; tpex-etf | M |
| etf-monthly-stats | ETF Monthly Stats | CT | tools/etf/monthly_stats.py:90-159 | SITCA monthly stats | sitca-client | M |
| exchange-rates | Fetch the CBC daily exchange-rate table | SC | sources/cbc/exchange_rates.py:53-75 | `get_exchange_rates()` GET https://cpx.cbc.gov.tw/API/DataAPI/Get?FileName=BP01D01 (~1.3MB JSON) | — | M |
| exright-day-trading-indices | Ex-Rights, Day-Trading & Index Board | CT | tools/history/exright_day_trading_indices.py:42-178 | 3 tools: twt49u `exright_results`, twtb4u `day_trading` (CHIPS domain), mi_index `index_quotes` | twt49u-source; **twb4u (chips)**; mi-index | C |
| fmnptk-source | Fetch yearly trading history for a stock | SC | sources/twse/fmnptk.py:51-86 | `yearly_trading()` via rwd/zh/afterTrading/FMNPTK | column-normalization | S |
| fmsrfk-source | Fetch monthly trading for a stock's year | SC | sources/twse/fmsrfk.py:50-86 | `monthly_trading()` via rwd/zh/afterTrading/FMSRFK | column-normalization | S |
| fmtqik-source | Fetch monthly market turnover and TAIEX close | SC | sources/twse/fmtqik.py:48-81 | `market_turnover()` via rwd/zh/afterTrading/FMTQIK | column-normalization | S |
| macro-exchange-rates | Query CBC daily inter-bank exchange rates | CT | tools/macro/exchange_rates.py:24-63 | thin MCP tool over exchange-rates source | exchange-rates | S |
| macro-ndc-indicators | Macro NDC Indicators | CT | tools/macro/ndc_indicators.py:33-65 | 2 tools: business_cycle + pmi | ndc-indicators | M |
| market-foreign | Query foreign investment share by industry | FL | tools/market/foreign.py:15-22 | single factory-able tool /fund/MI_QFIIS_cat | P1 factory | S |
| market-indices | Market Indices | CT | tools/market/indices.py:18-35 | 3 tools `fetch_latest_market_data` /indicesReport/FRMSA, TAI50I, MFI94U (count=20) + `format_multiple_records` | P1 client; formatters | M |
| market-snapshot | Market Snapshot | OT | services/market_snapshot.py:91-131 | SERVICE `industry_members`/`industry_of`/`market_snapshot` (OpenAPI tpex_index + MOPS profile); consumed by research-domain tools, NO MCP tool here | tpex index; mops | M |
| market-statistics | Query 5-second order/trade statistics | CT | tools/market/statistics.py:18-54 | /exchangeReport/MI_5MINS (limit default 20) | P1 factory | M |
| market-turnover | Query monthly market turnover history | CT | tools/history/market_turnover.py:17-43 | thin tool over fmtqik-source | fmtqik-source | S |
| mi-5mins-source | Fetch monthly TAIEX OHLC history | SC | sources/twse/mi_5mins_hist.py:47-79 | `taiex_history()` → IndexMonth via rwd/zh/TAIEX/MI_5MINS_HIST | column-normalization | S |
| mi-index | Market Index Board | SC | sources/twse/mi_index.py:117-175 | `index_quotes`+`stock_quotes` via /exchangeReport/MI_INDEX (type IND/ALLBUT0999/industry) | column-normalization | M |
| mops-client | MOPS Client | SC | utils/mops.py:52-78,187-198 | `mops_post(apiName,params)` POST https://mops.twse.com.tw/mops/api/{apiName} (code 200 payload / 406 None / else MopsQueryError); `parse_html_table(html)` | — (prereq) | M |
| mops-dividend | Query company dividend distribution history | CT | tools/mops/dividend.py:68-116 | t05st09_2; last-two resolutions, span capped at 10 years | mops-client | M |
| mops-financial-statements-tools | MOPS Financial Statements Tools | CT | tools/mops/financial_statements.py:46-109 | 3 tools wrap financial_statements gateway | mops-financial-statements | M |
| mops-financial-statements | Fetch a MOPS financial statement | SC | sources/mops/financial_statements.py:68-99 | `financial_statement(kind,year,season)` t164sb03/04/05 | mops-client | M |
| mops-investor-conference | MOPS Investor Conference | CT | sources/mops/investor_conference.py:50-77; tools/mops/investor_conference.py:25-70 | source `investor_conferences(market,year,month,code)` via legacy POST https://mopsov.twse.com.tw/mops/web/ajax_t100sb02_1 + MCP tool | mops-client; mops-legacy | M |
| mops-legacy | Flatten two-row MOPS headers to names | OT | sources/mops/legacy.py:16-26 | helper `two_row_header` + MOPS_LEGACY_HIDDEN_FIELDS | — (prereq) | S |
| mops-major-news | MOPS Major News | CT | sources/mops/major_news.py:73-138; tools/mops/major_news.py:108-126 | source `company_news`/`market_news`/`news_detail` t05st01/t05st02(+_detail) + MCP tool | mops-client | M |
| mops-monthly-revenue-tools | MOPS Monthly Revenue Tools | CT | tools/mops/monthly_revenue.py:20-104 | `parse_month_range` (≤12mo) + tool over monthly_revenue gateway | mops-monthly-revenue | M |
| mops-monthly-revenue | Fetch a company's monthly revenue report | SC | sources/mops/monthly_revenue.py:48-72 | t05st10_ifrs | mops-client | M |
| mops-t35sc09 | Fetch MOPS treasury buyback summary | SC | sources/mops/t35sc09.py:72-113 | treasury_buybacks ajax_t35sc09 | mops-client; mops-legacy | M |
| mops-treasury-guarantees | MOPS Treasury Guarantees | CT | tools/mops/treasury_guarantees.py:31-117 | 2 tools: ajax_t35sc09 (90-day default) + legacy lending/guarantees (year+month together) | mops-t35sc09; mops-legacy | M |
| ndc-indicators | NDC Indicators | SC | sources/ndc/indicators.py:70-110 | `business_cycle` (zip 6099, 5 tables) + `pmi` (csv 6100) via https://ws.ndc.gov.tw/Download.ashx?u=… | — | M |
| otc-daily-close | Query OTC daily closing quotes | CT | tools/otc/daily_close.py:65-107 | tpex daily_quotes (types EW/AL/industry) | tpex-daily-quotes | M |
| otc-exright | Query OTC ex-rights and dividend results | CT | tools/otc/exright.py:31-65 | tpex ex_daily_q | tpex-ex-daily-q | M |
| otc-history | OTC Daily History & Flows | CT | tools/otc/history.py:31-153 | 3 tools; imports utils/institutional (SIDES/SORT_LABELS/Investor/Side/rank) + tpex insti_daily.tpex_flows + margin_balance.otc_margin_balances (**CHIPS domain**) | **institutional; insti_daily; margin_balance (chips)** | C |
| otc-index | Query TPEx market index history | CT | tools/otc/index.py:17-53 | TPEX OpenAPI https://www.tpex.org.tw/openapi/v1/tpex_index via fetch_json + Page | P1 client | S |
| otc-odd-lot | Query OTC odd-lot trading | CT | tools/otc/odd_lot.py:17-59 | TPEX OpenAPI tpex_odd_stock | P1 client | S |
| otc-trading-halt | OTC Trading Halt | CT | tools/otc/trading_halt.py:18-76 | 2 tools: tpex_trading_warning_information + tpex_disposal_information (OpenAPI) | P1 client | M |
| otc-valuation-holdings | OTC Valuation & Foreign Holdings | CT | tools/otc/valuation_holdings.py:26-92 | 2 tools: tpex peQryDate + insti/qfii sort by holding ratio desc | tpex-pe-qry-date; tpex insti/qfii | M |
| other-tools | Other Market Data Tools | CT | tools/other.py:21-45 | 2 factory-able tools: /exchangeReport/BFI61U + /holidaySchedule/holidaySchedule | P1 factory | S |
| price-series | Price Series | OT | services/price_series.py:80-128 | SERVICE `fetch_daily_bars`/`adjust_bars`/`fetch_exright_events`/`months_back`; backward-adjust factor from twt49u+exDailyQ; consumed by research-domain tools | stock-daily; trading-stock; twt49u; ex-daily-q | C |
| realtime-quote | Query real-time quotes | CT | tools/realtime/stock_info.py:18-114 | MIS https://mis.twse.com.tw/stock/api/getStockInfo.jsp (ex_ch/json=1/delay=0); retry unmatched w/ OTC prefix | MIS helper | M |
| sitca-client | SITCA Fund Holdings Client | SC | utils/sitca.py:34-162 | `available_months`/`query_rows`/`holdings_months`/`holdings_by_class`/`parse_holdings`(rowspan continuation)/`fund_name_key`; ASP.NET postback __VIEWSTATE+__EVENTTARGET ddlQ_YM+BtnQuery on https://www.sitca.org.tw/ROC/SITCA_ETF IN2629/IN2630/etf_statement | — (prereq) | C |
| stock-daily-avg-source | Fetch daily closes and monthly average | SC | sources/twse/stock_day_avg.py:48-78 | `monthly_closes` + AVERAGE_LABEL row via /exchangeReport/STOCK_DAY_AVG | column-normalization | S |
| stock-daily-avg | Query daily closes and monthly average | CT | tools/history/stock_day_avg.py:22-43 | thin tool over stock-daily-avg-source | stock-daily-avg-source | S |
| stock-daily-source | Fetch a stock's daily trading for a month | SC | sources/twse/stock_day.py:53-86 | `stock_day_month` via /exchangeReport/STOCK_DAY | column-normalization | S |
| stock-daily | Query stock monthly daily OHLCV history | CT | tools/history/stock_day.py:22-46 | thin tool over stock-daily-source | stock-daily-source | S |
| stock-monthly-yearly-history | Stock Monthly & Yearly History | CT | tools/history/stock_monthly_yearly_history.py:24-80 | 2 tools: fmsrfk yearly-from-date, fmnptk taipei_today anchor (ROC conversion) | fmsrfk-source; fmnptk-source; **date_helper.roc_*** | M |
| taiex-index-history | Query TAIEX daily OHLC history | CT | tools/history/taiex_index_history.py:22-44 | thin tool over mi-5mins-source + roc_day | mi-5mins-source; **date_helper.roc_day** | S |
| tpex-daily-quotes | Fetch OTC daily quotes for a day | SC | sources/tpex/daily_quotes.py:64-99 | `otc_daily_quotes` via https://www.tpex.org.tw/www/zh-tw/afterTrading/otc (types EW/AL/industry; OtcQuoteDay) | column-normalization | M |
| tpex-etf | TPEx ETF Specifications | SC | sources/tpex/etf.py:64-88 | `tpex_etfs(type domestic/foreign/bond)` + `tpex_etf_detail` via /ETF/list + /ETF/detail | column-normalization | M |
| tpex-ex-daily-q | Fetch OTC ex-rights/ex-dividend results | SC | sources/tpex/ex_daily_q.py:65-110 | `otc_exright_results` via /bulletin/exDailyQ | column-normalization | M |
| tpex-pe-qry-date | Fetch OTC valuation ratios for a day | SC | sources/tpex/pe_qry_date.py:52-83 | `otc_valuation_ratios` via /afterTrading/peQryDate | column-normalization | S |
| tpex-trading-stock | Fetch a stock's daily trading for a month | SC | sources/tpex/trading_stock.py:59-95 | `trading_stock_month` via /afterTrading/tradingStock (volume col 成交張數 2025-01+ vs 成交仟股 before; lots vs shares vs TWSE) | column-normalization | M |
| trading-etf | Fetch ETF regular-investment ranking | FL | tools/trading/etf.py:15-18 | single factory-able tool /ETFReport/ETFRank | P1 factory | S |
| trading-market | Trading Market Notices & Statistics | CT | tools/trading/market.py:127-358 (6 ranges) | 6 tools: MI_INDEX20 top-20 volume, BFT41U after-hours single/list, announcement/notetrans, /opendata/twtazu_od gain/loss, announcement/notice, /SBL/TWT96U lending (TWSE+GREDAI shared offset) | P1 factory/client | C |
| twt49u-source | Fetch ex-rights and ex-dividend results | SC | sources/twse/twt49u.py:58-91 | `exright_results` via rwd/zh/exRight/TWT49U | column-normalization | S |
| warrants | Warrant Data | CT | tools/trading/warrants.py:32-86 | 4 tools: t187ap37_L (code→all-fields else paged list omitting 備註 ~40MB rationale), t187ap42_L daily, t187ap43_L trader-count, t187ap36_L yearly paged | P1 factory; pagination | C |

---

## 2. Cluster summary — recommended implementation tasks

Ordering principle: **foundation → source clients → services → tools**. Factory-loop tasks (many near-identical tools registered in a loop from specs) are marked **[loop]**; everything else is **[custom]**.

### Phase A — Foundation / shared helpers (do first; blocks everything)
- **A1 [custom] column-normalization** — `sources/columns.py` (`column_index`, `qualified_fields`). Prerequisite for ALL source clients. Simple.
- **A2 [custom] Port P1 date helpers** — `roc_date`, `roc_to_ad`, `ad_to_roc`, `slash_date`, `parse_roc_date`, `roc_day` (P1 has ONLY `taipei_today`). Needed by stock-monthly-yearly-history, taiex-index-history, most OTC tools. (P1 gap — see Conflicts.)
- **A3 [custom] Port P1 formatters** — `format_multiple_records`, `is_empty_or_na`, `has_meaningful_data`, `filter_meaningful_fields`, `format_meaningful_fields_only`, `printed`, `plain`, `truncate`, `create_simple_list_formatter` (P1 formatters.py lacks these). Needed by market-indices, company-esg, many list tools. (P1 gap.)

### Phase B — Data-source clients (`bawan/sources/`)
- **B1 [custom] MOPS client core** — `utils/mops.py` (`mops_post`, `parse_html_table`, `MopsQueryError`) + `sources/mops/legacy.py` (`two_row_header`, MOPS_LEGACY_HIDDEN_FIELDS). Prereq for all MOPS source/tools. (mops-client, mops-legacy)
- **B2 [custom] SITCA client** — `utils/sitca.py` (ASP.NET postback + rowspan parse + fund-name resolution). Prereq for etf-holdings/info/monthly-stats. (sitca-client) Complex.
- **B3 [loop] TWSE rwd/exchangeReport source clients** — bwibbu-source, fmnptk-source, fmsrfk-source, fmtqik-source, mi-5mins-source, stock-daily-source, stock-daily-avg-source, twt49u-source (near-identical `fetch_json` + column-normalize modules). + **B3b [custom] mi-index** (index_quotes+stock_quotes, type filtering). Needs A1.
- **B4 [loop] TPEx source clients** — tpex-daily-quotes, tpex-etf, tpex-ex-daily-q, tpex-pe-qry-date, tpex-trading-stock (website gateways). Needs A1.
- **B5 [custom] CBC + NDC clients** — exchange-rates (CBC ~1.3MB JSON), ndc-indicators (business_cycle 6099 zip + pmi 6100 csv).
- **B6 [custom] MOPS source clients** (need B1) — mops-financial-statements (t164sb03/04/05), mops-monthly-revenue (t05st10_ifrs), mops-t35sc09 (ajax_t35sc09), + source gateways mops-investor-conference (ajax_t100sb02_1), mops-major-news (t05st01/02).
- **B7 [custom] MIS helpers** — `getStockInfo.jsp` (realtime), `all_etf.txt` (etf-daily-nav).

### Phase C — Services (need B)
- **C1 [custom] market-snapshot** — `services/market_snapshot.py` (industry_members/industry_of/market_snapshot). No MCP tool (research-domain consumer). (market-snapshot)
- **C2 [custom] price-series** — `services/price_series.py` (fetch_daily_bars/adjust_bars/fetch_exright_events; backward-adjust). No MCP tool. (price-series) Needs B3/B4.

### Phase D — MCP tools (`bawan/market_data/`), consume B/C
- **D1 [loop] Factory-loop company bundles** — company-listing (4 ListToolSpec + normalize_local_application). **Scope-gated:** company-basic-info SIMPLE bundles (6+14), company-esg SIMPLE_ESG_TOOLS (20), company-financials SIMPLE_FINANCIAL_TOOLS (4) are **NOT covered by any spec** → see Conflict #1; do NOT build until scope confirmed.
- **D2 [custom] Company custom tools** — company-basic-info (9), company-esg (3), company-financials (1), company-news. Needs A3 + t187ap endpoints.
- **D3 [loop] Simple history tools** — stock-daily, stock-daily-avg, taiex-index-history, market-turnover, bwibbu-valuation (thin wrappers over B3 sources). + **D3b [custom]** stock-monthly-yearly-history (2 tools, ROC), all-stocks-daily-close (aggregation), exright-day-trading-indices (3 tools; needs chips twtb4u).
- **D4 [loop] Simple market tools** — market-foreign, dividend-schedule, trading-etf, other-tools (2). + **D4b [custom]** market-indices (3, format_multiple_records), market-statistics.
- **D5 [custom] OTC tools** — otc-index, otc-odd-lot, otc-trading-halt (2), otc-daily-close, otc-exright, otc-valuation-holdings (2), otc-history (3; **needs chips institutional/insti_daily/margin_balance**). Needs B4 + A2.
- **D6 [custom] MOPS tools** — mops-dividend, mops-financial-statements-tools (3), mops-investor-conference, mops-major-news, mops-monthly-revenue-tools, mops-treasury-guarantees (2). Needs B1/B6.
- **D7 [custom] ETF tools** — etf-daily-nav, etf-info, etf-monthly-stats, etf-holdings. Needs B2/B7.
- **D8 [custom] Macro tools** — macro-exchange-rates, macro-ndc-indicators (2). Needs B5.
- **D9 [custom] Trading tools** — trading-market (6 tools), warrants (4 tools). Needs A3 + pagination.
- **D10 [custom] Realtime** — realtime-quote. Needs B7.

**Suggested order:** A1 → A2/A3 → B1/B2 → B3/B4/B5/B7 → B6 → C1/C2 → D1(scope-gated) → D3/D4 (loop, cheap) → D5/D6/D7/D8/D9/D10 (custom) → D2.

**Task count:** 3 foundation (A1-A3) + 7 source-client (B1-B7) + 2 service (C1-C2) + 10 tool-group (D1-D10) = **22 recommended tasks** (D1 gated on Conflict #1).

---

## 3. Data-layer inventory — NEW source clients / endpoint groups NOT in P1 `TWSEAPIClient`

P1 `TWSEAPIClient` already provides the HTTP layer (`fetch_data`, `fetch_company_data`, `fetch_latest_market_data`, `fetch_json`, `fetch_bytes`). The following are NEW client/endpoint groups that must be added under `bawan/sources/` (or `bawan/market_data/` for MIS helpers):

| # | Client / group | Reference file | Key methods / endpoints |
|---|----------------|----------------|--------------------------|
| 1 | **MOPS client** | `utils/mops.py` | `mops_post(apiName,params)` POST `https://mops.twse.com.tw/mops/api/{apiName}` (200→payload, 406→None, else `MopsQueryError`); `parse_html_table(html)`. Gateways: t164sb03/04/05, t05st10_ifrs, t05st01/02(+_detail), t05st09_2, ajax_t35sc09. Legacy: `mopsov.twse.com.tw/mops/web/ajax_t100sb02_1`, `ajax_t35sc09`. |
| 2 | **SITCA client** | `utils/sitca.py` | `available_months`, `query_rows`, `holdings_months`, `holdings_by_class`, `parse_holdings` (rowspan continuation), `fund_name_key`. ASP.NET postback `__VIEWSTATE`+`__EVENTTARGET` `ddlQ_YM`+`BtnQuery` on `https://www.sitca.org.tw/ROC/SITCA_ETF` IN2629/IN2630/etf_statement/etf_statement2. |
| 3 | **TWSE rwd/exchangeReport sources** | `sources/twse/*.py` | bwibbu_d, fmnptk, fmsrfk, fmtqik, mi_5mins_hist, mi_index, stock_day, stock_day_avg, twt49u, (day_trading/twtb4u = chips). `fetch_json` absolute URLs under `https://www.twse.com.tw/rwd/zh/...` and `/exchangeReport/...`. |
| 4 | **TPEx sources** | `sources/tpex/*.py` | daily_quotes (`/www/zh-tw/afterTrading/otc`), etf (`/ETF/list`,`/ETF/detail`), ex_daily_q (`/bulletin/exDailyQ`), pe_qry_date (`/afterTrading/peQryDate`), trading_stock (`/afterTrading/tradingStock`), qfii (`/insti/qfii`), insti_daily (`/insti/dailyTrade`), margin_balance (`/margin/balance`). OpenAPI: `https://www.tpex.org.tw/openapi/v1/{tpex_index, tpex_odd_stock, tpex_trading_warning_information, tpex_disposal_information}`. |
| 5 | **CBC client** | `sources/cbc/exchange_rates.py` | `get_exchange_rates()` GET `https://cpx.cbc.gov.tw/API/DataAPI/Get?FileName=BP01D01` (~1.3MB JSON). |
| 6 | **NDC client** | `sources/ndc/indicators.py` | `business_cycle` (zip 6099, 5 tables), `pmi` (csv 6100) via `https://ws.ndc.gov.tw/Download.ashx?u=…`. |
| 7 | **MIS helpers** | `tools/realtime/stock_info.py`, `tools/etf/daily_nav.py` | `https://mis.twse.com.tw/stock/api/getStockInfo.jsp` (ex_ch/json=1/delay=0); `https://mis.twse.com.tw/stock/data/all_etf.txt` (cache_ttl=30). |
| 8 | **utils/institutional** (CHIPS) | `utils/institutional.py` | `SIDES`, `SORT_LABELS`, `Investor`, `Side`, `rank` — consumed by otc-history. No marketdata node (chips domain). |
| 9 | **formatters extensions** | `utils/formatters.py` | `format_multiple_records`, `is_empty_or_na`, `has_meaningful_data`, `filter_meaningful_fields`, `format_meaningful_fields_only`, `printed`, `plain`, `truncate`, `create_simple_list_formatter` — MISSING from P1 formatters.py. |
| 10 | **date_helper extensions** | `utils/date_helper.py` | `roc_date`, `roc_to_ad`, `ad_to_roc`, `slash_date`, `parse_roc_date`, `roc_day` — P1 has ONLY `taipei_today`. |

---

## 4. Conflicts / ambiguities (block the implementation gate)

> All 66 spec `sources[]` were verified to resolve against the reference code, and every def/class named in a spec range matches the reference. **No spec-vs-reference contradiction was found.** The items below are real scope/dependency/infeasibility problems, each with evidence.

1. **COVERAGE GAP — ~44 simple company tools uncovered by any spec (scope ambiguity).** `company-basic-info`, `company-esg`, `company-financials` specs mine ONLY the custom tools (`basic_info.py:147-414`, `esg.py:53-145`, `financials.py:53-116`). The SIMPLE bundles in the SAME files — `SIMPLE_LIST_TOOLS`(6) + `SIMPLE_BASIC_INFO_TOOLS`(14), `SIMPLE_ESG_TOOLS`(20), `SIMPLE_FINANCIAL_TOOLS`(4) — lie OUTSIDE the mined line ranges, and a grep across ALL 11 spec domains for their endpoints (`t187ap46_L_1..20`, `t187ap03_L`, `t187ap15_L`, `announcement/punish`, `t187ap24_L`) returns **ZERO** hits. **Impact:** ~44 near-identical company tools referenced by the oracle are not specified anywhere → D1 factory-loop is scope-gated. **Action:** confirm whether these are in P2a scope before implementing D1.

2. **CROSS-DOMAIN DEP — `twtb4u` (day_trading) owned by chips.** `exright-day-trading-indices` (`exright_day_trading_indices.py`) consumes `day_trading` from `sources/twse/twtb4u.py`, but that module is mined by `bawan.chips.twtb4u`, NOT a marketdata node. **Impact:** a marketdata tool depends on a client owned by another domain. **Action:** coordinate ownership or duplicate the client; order B before D3b.

3. **CROSS-DOMAIN DEP — `otc-history` needs chips institutional/flows.** `otc/history.py:31-53` imports `utils/institutional` (`SIDES`,`SORT_LABELS`,`Investor`,`Side`,`rank`) + `sources/tpex/insti_daily.tpex_flows` + `margin_balance.otc_margin_balances` — none have marketdata nodes (chips domain). **Impact:** otc-history (D5) cannot be built until those chips clients exist. **Action:** sequence chips clients first or stub.

4. **P1 GAP — date helpers missing (infeasible-as-written without porting).** P1 `bawan/platform/date_helper.py` provides ONLY `taipei_today`; `roc_date`/`roc_to_ad`/`ad_to_roc`/`slash_date`/`parse_roc_date`/`roc_day` are absent. Nodes `stock-monthly-yearly-history`, `taiex-index-history`, and most OTC tools require ROC conversion. **Action:** port date helpers (Task A2) before D3/D5.

5. **P1 GAP — formatters missing (infeasible-as-written without porting).** P1 `formatters.py` lacks `format_multiple_records` (market-indices), `has_meaningful_data`/`filter_meaningful_fields`/`format_meaningful_fields_only` (company-esg), and `is_empty_or_na`/`printed`/`plain`/`truncate`/`create_simple_list_formatter` (broad). **Action:** port formatters (Task A3) before D2/D4.

*Observation (NOT a conflict):* endpoints like `/news/newsList`, `/news/eventList`, `/exchangeReport/MI_5MINS` resolve under the openapi v1 base — this matches the reference exactly (oracle). A live-network check was not performed (read-only task).

---

## 5. Coverage note

- **All 66 marketdata spec nodes are mapped** (one row each in §1). None were unmappable.
- Classification totals: **SOURCE-CLIENT 21**, **OTHER 4** (column-normalization, mops-legacy, market-snapshot, price-series), **FACTORY-LIST 4** (company-listing, dividend-schedule, market-foreign, trading-etf), **CUSTOM-TOOL 37**, **FACTORY-COMPANY 0** as a primary classification (the factory-company pattern is embedded inside company-basic-info/esg/financials, whose primary mined content is custom — see Conflict #1).
- **Spec coverage gap (not a map gap):** ~44 simple company tools present in the oracle reference files are covered by NO spec node (Conflict #1). They are therefore outside this map's 66 nodes; flagged for scope confirmation.
- Reference verification: every `sources[]` path/startLine/endLine resolves; named defs/classes match. No spec-vs-reference contradictions found.
