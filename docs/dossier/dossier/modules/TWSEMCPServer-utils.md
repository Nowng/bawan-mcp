# Module TWSEMCPServer/utils

<a id="bawan.chips.institutional-utils"></a>
### bawan.chips.institutional-utils — Rank institutional-investor rows by side

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.institutional-utils.md
- citations:
- TWSEMCPServer/utils/institutional.py:24-33 (static) sha256:3d1ec795e944a629464a1337e753cc52fce6e6cdfbd641ec99ab1ac09bd75eae

WHEN institutional-investor rows are ranked, THE RANKING HELPER SHALL order them by largest net buy first, largest net sell first, or by absolute net value (dropping zeros), keeping only rows on the requested side so a buy ranking never shows sellers.

Derives from twsemcp.utils.institutional.rank

<a id="bawan.derivatives.taifex-client"></a>
### bawan.derivatives.taifex-client — TAIFEX Client

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.derivatives.taifex-client.md
- citations:
- TWSEMCPServer/utils/taifex.py:73-101 (static) sha256:effe68f3b69309a1b769d81a37d79c86609053006ee5d5cb088bc6e04e8540da
- TWSEMCPServer/utils/taifex.py:104-137 (static) sha256:18eebde2f05633eb4df9ca368a98464282697409ff2f55efba82c9b78ce1b5a7
- TWSEMCPServer/utils/taifex.py:47-70 (static) sha256:4388917d48cbc1812cc90caa8da68de2a85d9925e4cbb4824cc00b6dc96d3074
- TWSEMCPServer/utils/taifex.py:161-167 (static) sha256:1092dc9d1596831f6a1e69f11277863dc4cbad72331568bd43e2cff0f5647f5c

WHEN a TAIFEX download response body arrives, THE TAIFEX HELPER SHALL decode it as cp950 and return (header, data rows), returning None when the page is an HTML alert (rejected or out-of-range query, 'DateTime error') or holds no data rows, tolerating a one-column header/data length mismatch; WHEN TAIFEX data is requested for a period, THE TAIFEX HELPER SHALL run fetch for that range, or — with both dates empty — walk back from Taipei's today one day per request (up to LATEST_LOOKBACK_DAYS within LATEST_LOOKUP_BUDGET seconds) until a day has data, skipping days failing is_complete; it returns (data, period label, error or None); WHEN a download tool's start/end pair is checked, THE TAIFEX HELPER SHALL return the parsed dates when the start is not after the end and the span is within the tool's cap, otherwise RETURN the Chinese error message the tool should raise; WHEN stock-futures contracts for a stock code are requested, THE TAIFEX HELPER SHALL return the (contract, stock name) pairs from the SSFLists cache (six hours) whose StockCode matches, and RAISE ValueError when the list shape has changed.

Derives from twsemcp.utils.taifex.decode-and-parse-csv, twsemcp.utils.taifex.fetch-period, twsemcp.utils.taifex.parse-date-range, twsemcp.utils.taifex.stock-futures-contracts

<a id="bawan.marketdata.mops-client"></a>
### bawan.marketdata.mops-client — MOPS Client

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.mops-client.md
- citations:
- TWSEMCPServer/utils/mops.py:70-78 (static) sha256:caf055e5f986f1c1397c9478e8a3e46a725cd6f2ec61c78f3a8b6362c252f23b
- TWSEMCPServer/utils/mops.py:52-67 (static) sha256:739b411f690af89ca9996b1f70ce497e7b66b27440afef3f9605a6d5a482a03a
- TWSEMCPServer/utils/mops.py:187-191 (static) sha256:588470c4a05ee62a4d154a72c6a9b6a6c4f52976759ac5e7661e11881ab98589
- TWSEMCPServer/utils/mops.py:194-198 (static) sha256:a031d40ec72926082003e50a7394bf8fae6b3d65fdf8358b2b2d12f1f423358c

WHEN a legacy ajax page is queried, THE MOPS CLIENT SHALL POST the form to the mopsov site with MOPS_LEGACY_HIDDEN_FIELDS merged in — without them the old site answers with an empty shell page — and return the body decoded as UTF-8; WHEN a MOPS API query is posted, THE MOPS CLIENT SHALL return the result payload on code 200, None on code 406 (no matching data), and RAISE MopsQueryError on any other non-200 code so the tool reports the upstream message; a non-dict response raises ValueError; WHEN a MOPS HTML page is parsed for a table id, THE MOPS PARSER SHALL return that table's rows — header rows included — as lists of whitespace-normalized text cells; WHEN a legacy MOPS page without table ids is parsed, THE MOPS PARSER SHALL return every top-level table as its own list of text-cell rows.

Derives from twsemcp.utils.mops.mops-legacy-post, twsemcp.utils.mops.mops-post, twsemcp.utils.mops.parse-html-table, twsemcp.utils.mops.parse-html-tables

<a id="bawan.marketdata.sitca-client"></a>
### bawan.marketdata.sitca-client — SITCA Fund Holdings Client

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.sitca-client.md
- citations:
- TWSEMCPServer/utils/sitca.py:34-43 (static) sha256:7edf546a3b10d869d1b82e16e8939236451a500c8d1b032111b0799f4b9819ac
- TWSEMCPServer/utils/sitca.py:151-162 (static) sha256:b39a4d81675568a44fbe0c2829712111a1d2ca9629c64307085bfaaa85bb7210
- TWSEMCPServer/utils/sitca.py:97-103 (static) sha256:18214093deb7882aacd4ff5b3597a268909e61628b959100b298ed1b4d1c6916
- TWSEMCPServer/utils/sitca.py:112-141 (static) sha256:2e7aa0db94c7310f914bc2405ea5236c074bcdc6d46f21d340a7fa8952e81cca
- TWSEMCPServer/utils/sitca.py:46-62 (static) sha256:bc8be2dd4a8baa00e5619dd9aee1a2fcf1f7ad0eb1543df21343a8c69f27d31f

WHEN a SITCA ETF query page is read, THE SITCA CLIENT SHALL return the data months its ddlYM menu offers, and RAISE ValueError when the menu is missing because the page may have been redesigned; WHEN holdings for one SITCA class and period are requested, THE SITCA CLIENT SHALL first post the period select back (carrying the page's hidden __VIEWSTATE fields and __EVENTTARGET ddlQ_YM), then query by class code with BtnQuery, and return the parsed holdings — skipping the postback silently returns the wrong issuer's funds; WHEN a SITCA holdings page is read, THE SITCA CLIENT SHALL return its deduplicated YYYYMM periods newest first, and RAISE ValueError when the period menu is missing; WHEN a holdings result page is parsed, THE SITCA CLIENT SHALL return (header, {fund name: holding rows}) from the DTHeader table, assigning rows one cell short — the rowspan continuation of the fund name — to the fund above; WHEN a SITCA ETF result page is queried for a month, THE SITCA CLIENT SHALL return the grid's header row plus data rows (dropping the 合計 row), filtered by 證券代號 or 基金統編 when given, and return an empty list when the grid is missing or does not start with 序號.

Derives from twsemcp.utils.sitca.available-months, twsemcp.utils.sitca.holdings-by-class, twsemcp.utils.sitca.holdings-months, twsemcp.utils.sitca.parse-holdings, twsemcp.utils.sitca.query-rows

<a id="bawan.platform.api-client"></a>
### bawan.platform.api-client — Fetch and normalize upstream market data

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.api-client.md
- citations:
- TWSEMCPServer/utils/api_client.py:316-343 (static) sha256:f9e5b260d1b9d8cd4d0e39fe9823cf4cbc285d09359fbe076b182ece7975cd77
- TWSEMCPServer/utils/api_client.py:255-274 (static) sha256:d3c1b9570124012b413de865a1081a6d2d208d432edae6b9d67ab0102fc74509
- TWSEMCPServer/utils/api_client.py:214-226 (static) sha256:3899fef89b06727b34975a518ab2a756390de44a14d9b3c22a211d77297f3a6f
- TWSEMCPServer/utils/api_client.py:285-314 (static) sha256:db7f333edae22d4ee45d3ff61b065043bd79a65dd81393b7e13e80bf3278190c
- TWSEMCPServer/utils/api_client.py:276-283 (static) sha256:f61265b6cd53038fe6badce56a26b31102649a220eb195df981ba075f54f39b6

WHEN a caller fetches upstream data, THE BAWAN API CLIENT SHALL fetch and normalize a base_url-relative OpenAPI endpoint to a list of records, fetch parsed JSON from a complete URL (sending a POST with the JSON payload when json_body is given, since mops /mops/api/* only accepts JSON POSTs), fetch undecoded raw bytes (e.g. Big5 CSV downloads), return the first record whose 公司代號, Code, or 權證代號 matches a code (or None when the endpoint has no row for it), and return the trailing count records of a list endpoint (or the full list when no count is given) — serving identical requests from an in-memory cache per endpoint when cache_ttl is positive but never caching a caller-supplied stateful session, and propagating API failures rather than degrading to None or an empty list, so an outage is never reported as a confident false negative.

Derives from twsemcp.utils.api-client.fetch-bytes, twsemcp.utils.api-client.fetch-company-data, twsemcp.utils.api-client.fetch-data, twsemcp.utils.api-client.fetch-json, twsemcp.utils.api-client.fetch-latest-market-data

<a id="bawan.platform.circuit-breaker"></a>
### bawan.platform.circuit-breaker — Cool down a failing upstream site

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.circuit-breaker.md
- citations:
- TWSEMCPServer/utils/circuit_breaker.py:122-134 (static) sha256:ecdf4daeebb59f73be3b40e2620bd671683eec0c6fa670be15a65142bb5d7fd7
- TWSEMCPServer/utils/circuit_breaker.py:63-71 (static) sha256:3bc4626dd3c2a86cd45d0144851bffed8768692c152020039403cfd0a1838cf6
- TWSEMCPServer/utils/circuit_breaker.py:74-91 (static) sha256:4742877d4511ff682d21b4217afa4f21f8bd18708c40258f241f1916ac057eff
- TWSEMCPServer/utils/circuit_breaker.py:142-156 (static) sha256:e482263ebb5b1ef33eebd719e479c10bf4e329ddc85bfc6a287aa50cdd7ab10c
- TWSEMCPServer/utils/circuit_breaker.py:136-140 (static) sha256:4d8479d1ae0dff931186606d01cd1d9f48d2b18a9d3bb5cf9ed2944190deea67

WHEN a request is about to be sent to a site whose circuit is still open, THE BAWAN CIRCUIT BREAKER SHALL raise UpstreamUnavailable with the remaining cooldown and reason instead of sending the request, returning silently when the breaker is disabled or the site is not cooling down; WHEN a request fails, it SHALL classify the exception as a timeout, connection failure, or HTTP-status failure (returning None when the exception says nothing about the site's health) or classify the response — counting HTTP 403/429 and anti-scraping block pages and HTTP 5xx as failures, honouring Retry-After, and counting empty or HTML bodies as failures for JSON-expecting requests while leaving other 4xx uncounted — then count the failure and open the circuit when the site refused us, the failure is on a re-probe, or the consecutive-failure threshold is reached, cooling down for a doubled cooldown capped at max_cooldown (or longer when Retry-After asks); WHEN a request succeeds, it SHALL clear that site's failure state and close the circuit if it had been open, logging that the probe succeeded.

Derives from twsemcp.utils.circuit-breaker.check, twsemcp.utils.circuit-breaker.failure-of-exception, twsemcp.utils.circuit-breaker.failure-of-response, twsemcp.utils.circuit-breaker.failure, twsemcp.utils.circuit-breaker.success

<a id="bawan.platform.date-helper"></a>
### bawan.platform.date-helper — Return today in the Taipei timezone

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.date-helper.md
- citations:
- TWSEMCPServer/utils/date_helper.py:13-16 (static) sha256:0683632a006f4d44c8a8de64d1bd1ef1062ce98ddf4bcb3d6c1151d400074b69

WHEN the current date is requested, THE DATE HELPER SHALL return today's date at midnight in the Taipei timezone (UTC+8), regardless of the server's own timezone.

Derives from twsemcp.utils.date-helper.taipei-today

<a id="bawan.platform.deadline"></a>
### bawan.platform.deadline — Bound a block of upstream requests by a budget

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.deadline.md
- citations:
- TWSEMCPServer/utils/deadline.py:60-73 (static) sha256:f954b5af1222c20ff747181ac087d760ba1b19ee5c9f9b2bd713ce1954e27c18
- TWSEMCPServer/utils/deadline.py:43-57 (static) sha256:19c44c0742a31ebdb49586d7016ebf910cbff8a8410e8a6cb2e6d3feaa5f39b8

WHEN a block of upstream work runs inside a time budget, THE BAWAN TIME BUDGET SHALL cap the total time at the given seconds — a nested budget never extends the enclosing one — so requests inside can cut their timeouts or stop; it is usable as a decorator and restores the previous budget afterwards, and WHEN the timeout for the next upstream request is computed, it SHALL return that timeout shortened to what is left of the budget, or RAISE DeadlineExceeded when the budget is used up instead of sending, returning the timeout unchanged when there is no budget.

Derives from twsemcp.utils.deadline.request-timeout, twsemcp.utils.deadline.time-budget

<a id="bawan.platform.formatters"></a>
### bawan.platform.formatters — Format and cap list responses for display

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.formatters.md
- citations:
- TWSEMCPServer/utils/formatters.py:238-248 (static) sha256:dc70a5a4a573a944997f81b2502301b649862690f65929163dfdc40b815bdda2
- TWSEMCPServer/utils/formatters.py:123-171 (static) sha256:79c88dee4891033740d5f9606ff199f8144af26b6fd20242ed5ed5d37ce7ff06

WHEN a list of records is formatted for display, THE BAWAN FORMATTER SHALL say there is no matching data when the list is empty, report the offset out of range when it skips past the last record, and otherwise emit a header with the total count and displayed span, the page's rows rendered by the given (or default) formatter, and a hint pointing to the next offset; WHEN the row-oriented result list exceeds the display limit, it SHALL keep only the first limit rows and return a header note saying only the first rows are shown, the note being empty when nothing was dropped.

Derives from twsemcp.utils.formatters.cap-rows, twsemcp.utils.formatters.format-list-response

<a id="bawan.platform.http-transport"></a>
### bawan.platform.http-transport — Create pooled site sessions with TLS policy and bounded retries

- type: requirement
- ears: unwanted
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.http-transport.md
- citations:
- TWSEMCPServer/utils/http_transport.py:54-65 (static) sha256:7fd3855d2c72d675a86df9d597ab6c03ceacbf2c2a6855c89df8a5f112158a5c
- TWSEMCPServer/utils/http_transport.py:92-104 (static) sha256:2eea0bbb48ab5d3df90a73cc0efc58cff960a702b6a523ca69bd6445b5872665

WHEN a session for a site is created, THE BAWAN HTTP TRANSPORT SHALL mount a pooled adapter carrying the site's TLS policy — full verification, or the relaxed strict-X509 adapter for NON_STRICT_X509_SITES when verification is on — plus the shared retry rules, with verify=False using a plain adapter without the certifi context; IF the upstream answers with a Retry-After longer than MAX_RETRY_AFTER (ten seconds), THEN the retry SHALL stop retrying and hand the error back to the caller rather than hold the site's lock for minutes, while shorter waits retry as usual.

Derives from twsemcp.utils.http-transport.increment, twsemcp.utils.http-transport.new-site-session

<a id="bawan.platform.pagination"></a>
### bawan.platform.pagination — Reject out-of-range limit and offset

- type: requirement
- ears: unwanted
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.pagination.md
- citations:
- TWSEMCPServer/utils/pagination.py:32-37 (static) sha256:33855e6cd00de6ac879b11e6f4fb842ee34d0372f5b3484d195171e9db7879a6

IF the limit is below 1 or above max_limit, or the offset is negative, THEN THE PAGE SHALL raise InvalidArgument with a Chinese message stating the allowed range and the value received.

Derives from twsemcp.utils.pagination.post-init

<a id="bawan.technical.indicators"></a>
### bawan.technical.indicators — Technical Indicators

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.technical.indicators.md
- citations:
- TWSEMCPServer/utils/indicators.py:91-101 (static) sha256:ed4de381647e6863760da5e7af2774639ce8eaa7f12804504c9da24950166bef
- TWSEMCPServer/utils/indicators.py:26-37 (static) sha256:21cc484a42f5ca96323606059e6f5f6b362368174cd09a4460b833f47d8ffa4e
- TWSEMCPServer/utils/indicators.py:61-74 (static) sha256:0b891cd9d61c85f67fea8cd32edbae131ffec44d4183015b26cff9ee014fd4f2
- TWSEMCPServer/utils/indicators.py:77-88 (static) sha256:f860002788372cc516b87b0b985acea4377a1f0c57a6caa87ef58427a1a1f819
- TWSEMCPServer/utils/indicators.py:40-58 (static) sha256:f8aa07d9ec6f7f7a770012ea59aac694545b92b18d6ebebcf94a3cea243c72ed
- TWSEMCPServer/utils/indicators.py:15-23 (static) sha256:ae96df9ceb201d5f5e01cf8c999caf7c6bbdf845efb9d60c6c338a2adac5ffe6

WHEN Bollinger bands are requested, THE INDICATOR SHALL return (upper, middle, lower) around the n-day (20) SMA, width 2 population standard deviations of the window, emitting None until the window is full; WHEN an exponential moving average is requested, THE INDICATOR SHALL seed it with the SMA of the first n values, emit None before that, and combine each later value with smoothing factor 2/(n+1); WHEN a KD indicator is requested, THE INDICATOR SHALL compute RSV over n days (9), smooth K and D with (k-1)/k recursions (defaults 3 and 3), seed both at 50, and emit None before the window is full; WHEN MACD is requested, THE INDICATOR SHALL return (DIF, signal line, OSC histogram): DIF is the fast (12) EMA minus the slow (26) EMA, the signal is a 9-period EMA of DIF from its first defined value, and OSC is their difference; WHEN an RSI is requested, THE INDICATOR SHALL compute it over n closing prices (14 by default) with Wilder's smoothing, emit None until n changes exist, and return 100 when the average loss is zero; THE SMA SHALL return a rolling n-day simple moving average of the input series as a list of the same length, with None for the first n-1 positions where the window is not yet full.

Derives from twsemcp.utils.indicators.bollinger, twsemcp.utils.indicators.ema, twsemcp.utils.indicators.kd, twsemcp.utils.indicators.macd, twsemcp.utils.indicators.rsi, twsemcp.utils.indicators.sma
