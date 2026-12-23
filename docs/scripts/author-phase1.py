#!/usr/bin/env python3
"""Author the phase-① (bawan.platform.*) EARS bodies for the bawan spec store.

Emits bawan/authored/phase1-authored.json: { id: {title, body_ears} }.
Granularity A (feature level): each feature = ONE merged node; the old-store
EARS behavior is folded in faithfully. body_ears is pure EARS; the merge step
appends the `Derives from <old-id>` provenance line from the skeleton's
_derives_from. Design-decision nodes (new) carry no derives-from.

Fidelity rules applied:
  - behavior verbatim-faithful to the cited old code (no weakening, no invented
    behavior); subject re-cast to "THE BAWAN <COMPONENT>" where the old subject
    was a project-specific server name (TWSE MCP SERVER / MAVERICK MCP SERVER).
  - project-specific literal strings that would differ in bawan (e.g. the
    "maverick-mcp: failed to start" banner) are described generically rather
    than copied, so the spec stays faithful to the BEHAVIOR, not the literal.
  - multi-node features merge every constituent behavior into one EARS sentence.
"""
import json, os

A = {}

def add(nid, title, ears):
    A[nid] = {"title": title, "body_ears": ears}

# 1. server-health (1 old: twsemcp.server.health)
add("bawan.platform.server-health",
    "Serve a dependency-free health endpoint",
    """WHEN an HTTP GET request reaches the /health endpoint, THE BAWAN SERVER SHALL respond with plain text "ok" without calling any upstream data source, so container health checks stay green even when an upstream source is down.""")

# 2. tool-decorators (2 old: handle-api-errors [event], wrapper [unwanted])
add("bawan.platform.tool-decorators",
    "Report tool failures as localized MCP ToolError",
    """WHEN applied to a tool function, THE BAWAN TOOL-ERROR DECORATOR SHALL keep the tool a plain sync function that FastMCP runs in a worker thread and make it report failures as an MCP ToolError carrying the localized query-failed message instead of a success-looking string or FastMCP's generic English text; IF the tool raises, THEN the decorator SHALL let a ToolError pass through unchanged, convert an InvalidArgument into a ToolError with its own message, and for any other exception log it (including the code argument when use_code_param is set) and raise a ToolError with the localized query-failed message.""")

# 3. tool-factory (4 old: create-company-tool, create-list-tool, render, tool-fn)
add("bawan.platform.tool-factory",
    "Register company and list tools from specs",
    """WHEN given a company or list tool spec, THE BAWAN TOOL FACTORY SHALL register the matching MCP tool and return the registered function — a company lookup that fetches a company's row from the endpoint by stock code and returns either the 查無公司代號 message carrying the spec's empty_data_type or the row's properties formatted multiline, or a list tool whose signature is its schema (a name parameter only when the spec filters on a field) — wrapping both with code-aware API-error handling; WHEN rendering fetched rows, it SHALL return the 查無 message when there are no rows, otherwise optionally normalize every row, substring-filter on the spec's filter field when a name filter is given, and format the result with the spec's label, formatter, limit, and offset.""")

# 4. tool-params (1 old: calendar-date [unwanted])
add("bawan.platform.tool-params",
    "Require date arguments to name real days",
    """IF a date argument matches the eight-digit pattern but does not name an existing Gregorian calendar day, THEN THE BAWAN CALENDAR-DATE VALIDATOR SHALL reject it with 日期不存在, since the pattern alone admits impossible values like 20261301; empty values (TradingDate's default) pass through unchanged.""")

# 5. response-limit (1 old: response-limit [unwanted])
add("bawan.platform.response-limit",
    "Cap tool reply size with truncation notice",
    """IF a serialized reply of a limited text tool (all tools by default) exceeds max_size bytes, THEN THE RESPONSE-LIMIT MIDDLEWARE SHALL keep the leading text cut at a UTF-8 boundary and append the localized truncation notice, while error replies are raised rather than truncated.""")

# 6. structured-output (1 old: structured-reply)
add("bawan.platform.structured-output",
    "Return text plus structured content",
    """WHEN a tool has a structured result, THE STRUCTURED-REPLY BUILDER SHALL return a ToolResult that keeps the human-readable text as its content and carries the result's JSON serialization as structuredContent.""")

# 7. tool-validation (1 old: on-call-tool [unwanted])
add("bawan.platform.tool-validation",
    "Re-word argument validation errors in Chinese",
    """IF a tool call fails argument validation and the underlying cause is a pydantic ValidationError, THEN THE VALIDATION MIDDLEWARE SHALL raise a ToolError joining every error's Chinese description with "；"; any other exception — including a ValidationError whose cause is not pydantic — propagates unchanged.""")

# 8. tool-registry (4 old: enabled-sources, register-all-tools, register, source-tags)
add("bawan.platform.tool-registry",
    "Resolve sources and register every tool module",
    """WHEN the server registers its tools, THE BAWAN TOOL REGISTRY SHALL resolve the served sources from the include list (empty meaning every source) minus exclude — raising a ValueError if a name is unknown or the result is empty — discover every tool module and register each through a ToolRegistrar carrying the module's source tags (the SOURCE_TAGS entry of the longest matching module prefix, or a LookupError saying which sources its tools read if absent) and the shared registry, failing fast if a module cannot be imported, lacks register_tools, or raises while registering, and returning the record of every tool's tags and structured tools; the registrar defaults output_schema to None for str-returning tools so text is not sent twice, adds read-only annotations, applies the module's source tags, and forwards to FastMCP with any keyword the tool passes itself winning.""")

# 9. api-client (5 old: fetch-bytes, fetch-company-data, fetch-data, fetch-json, fetch-latest-market-data)
add("bawan.platform.api-client",
    "Fetch and normalize upstream market data",
    """WHEN a caller fetches upstream data, THE BAWAN API CLIENT SHALL fetch and normalize a base_url-relative OpenAPI endpoint to a list of records, fetch parsed JSON from a complete URL (sending a POST with the JSON payload when json_body is given, since mops /mops/api/* only accepts JSON POSTs), fetch undecoded raw bytes (e.g. Big5 CSV downloads), return the first record whose 公司代號, Code, or 權證代號 matches a code (or None when the endpoint has no row for it), and return the trailing count records of a list endpoint (or the full list when no count is given) — serving identical requests from an in-memory cache per endpoint when cache_ttl is positive but never caching a caller-supplied stateful session, and propagating API failures rather than degrading to None or an empty list, so an outage is never reported as a confident false negative.""")

# 10. circuit-breaker (5 old: check, failure-of-exception, failure-of-response, failure, success)
add("bawan.platform.circuit-breaker",
    "Cool down a failing upstream site",
    """WHEN a request is about to be sent to a site whose circuit is still open, THE BAWAN CIRCUIT BREAKER SHALL raise UpstreamUnavailable with the remaining cooldown and reason instead of sending the request, returning silently when the breaker is disabled or the site is not cooling down; WHEN a request fails, it SHALL classify the exception as a timeout, connection failure, or HTTP-status failure (returning None when the exception says nothing about the site's health) or classify the response — counting HTTP 403/429 and anti-scraping block pages and HTTP 5xx as failures, honouring Retry-After, and counting empty or HTML bodies as failures for JSON-expecting requests while leaving other 4xx uncounted — then count the failure and open the circuit when the site refused us, the failure is on a re-probe, or the consecutive-failure threshold is reached, cooling down for a doubled cooldown capped at max_cooldown (or longer when Retry-After asks); WHEN a request succeeds, it SHALL clear that site's failure state and close the circuit if it had been open, logging that the probe succeeded.""")

# 11. date-helper (1 old: taipei-today)
add("bawan.platform.date-helper",
    "Return today in the Taipei timezone",
    """WHEN the current date is requested, THE DATE HELPER SHALL return today's date at midnight in the Taipei timezone (UTC+8), regardless of the server's own timezone.""")

# 12. deadline (2 old: request-timeout, time-budget)
add("bawan.platform.deadline",
    "Bound a block of upstream requests by a budget",
    """WHEN a block of upstream work runs inside a time budget, THE BAWAN TIME BUDGET SHALL cap the total time at the given seconds — a nested budget never extends the enclosing one — so requests inside can cut their timeouts or stop; it is usable as a decorator and restores the previous budget afterwards, and WHEN the timeout for the next upstream request is computed, it SHALL return that timeout shortened to what is left of the budget, or RAISE DeadlineExceeded when the budget is used up instead of sending, returning the timeout unchanged when there is no budget.""")

# 13. formatters (2 old: cap-rows, format-list-response)
add("bawan.platform.formatters",
    "Format and cap list responses for display",
    """WHEN a list of records is formatted for display, THE BAWAN FORMATTER SHALL say there is no matching data when the list is empty, report the offset out of range when it skips past the last record, and otherwise emit a header with the total count and displayed span, the page's rows rendered by the given (or default) formatter, and a hint pointing to the next offset; WHEN the row-oriented result list exceeds the display limit, it SHALL keep only the first limit rows and return a header note saying only the first rows are shown, the note being empty when nothing was dropped.""")

# 14. http-transport (2 old: increment [unwanted], new-site-session)
add("bawan.platform.http-transport",
    "Create pooled site sessions with TLS policy and bounded retries",
    """WHEN a session for a site is created, THE BAWAN HTTP TRANSPORT SHALL mount a pooled adapter carrying the site's TLS policy — full verification, or the relaxed strict-X509 adapter for NON_STRICT_X509_SITES when verification is on — plus the shared retry rules, with verify=False using a plain adapter without the certifi context; IF the upstream answers with a Retry-After longer than MAX_RETRY_AFTER (ten seconds), THEN the retry SHALL stop retrying and hand the error back to the caller rather than hold the site's lock for minutes, while shorter waits retry as usual.""")

# 15. pagination (1 old: post-init [unwanted])
add("bawan.platform.pagination",
    "Reject out-of-range limit and offset",
    """IF the limit is below 1 or above max_limit, or the offset is negative, THEN THE PAGE SHALL raise InvalidArgument with a Chinese message stating the allowed range and the value received.""")

# 16. http-resilience (4 old: acquire, call, request-resilient, request-with-retry)
add("bawan.platform.http-resilience",
    "Rate-limit, retry, and circuit-break outbound calls",
    """WHEN an outbound call is made, THE BAWAN RESILIENCE LAYER SHALL resolve settings (parameter or platform-wide), wait for the shared per-name token-bucket rate limiter — which refills tokens by elapsed time, consumes one when available, and otherwise sleeps exactly the deficit's worth of time and re-checks — then run a retry helper inside the per-name circuit breaker: the retry helper retries on retryable statuses (default 429, 500, 502, 503, 504) and transport errors with exponential backoff (backoff_base * 2**attempt), returning the last retryable response when retries are exhausted but re-raising transport errors; while the breaker state machine governs the admitted call, it fails fast with CircuitOpenError while open and inside the recovery window, admits exactly one probe once the window elapses, counts consecutive failures and opens at the configured threshold, closes on probe success, reopens with a fresh window on probe failure or probe cancellation, and ignores results whose generation predates a newer open or reset, so a persistently failing dependency stops taking traffic with CircuitOpenError while exhausted retryable statuses raise inside the breaker and other statuses pass through to provider handling.""")

# 17. server-app (3 old: load-env-file, main, parse-args)
add("bawan.platform.server-app",
    "Entry point: parse, load env, build, and run server",
    """WHEN the process starts, THE BAWAN CLI SHALL parse args — --transport restricted to stdio (default, for Claude Desktop) or http, plus --host (default 127.0.0.1) and --port (default 8003, the legacy server's own default since PlatformSettings has no server-port field) applying only to the http transport — load a .env file anchored at the current working directory (find_dotenv(usecwd=True)) into the process environment without overriding real environment variables (an explicitly set DATABASE_URL still wins, and a missing .env is a silent no-op), set up logging, and build the assembled server; IF the build fails (invalid settings, bad DATABASE_URL), THEN it SHALL log the error, print a one-line startup-failure message to stderr, and exit non-zero (SystemExit(1)) instead of a raw traceback, then run the server on stdio or on streamable HTTP at the given host and port.""")

# 18. server-assembly (1 old: build-server)
add("bawan.platform.server-assembly",
    "Assemble all domain services onto one FastMCP server",
    """WHEN the application boots, THE BAWAN MCP SERVER SHALL build a single FastMCP instance by resolving the shared platform settings, engine, and cache, then constructing MarketDataService first and injecting it into the screening, portfolio, and technical services, wiring JournalService into the portfolio tools, and configuring and registering every domain's tools and prompts; Backtesting and Research services are constructed and registered only when their optional extras are installed, so a base install never raises during assembly.""")

# 19. symbol-namespace (NEW design-decision; cites design doc §5.3)
add("bawan.platform.symbol-namespace",
    "Model cross-cutting concerns as design decisions",
    """THE BAUAN PLATFORM SHALL model its cross-cutting concerns — the symbol namespace, module architecture, the data adapter layer, the screening API contracts, and the evals interface — as design-decision nodes in design/ rather than as per-domain requirements, because they define the system's "HOW" rather than its observable behavior.""")

# 20. module-architecture (NEW design-decision; cites design doc §5.2)
add("bawan.platform.module-architecture",
    "Namespace spec ids by target-architecture domain",
    """THE BAUAN SPEC SHALL give every node an id of the form bawan.<domain>.<feature>[.<aspect>], where <domain> is one of the target-architecture prefixes (platform, marketdata, derivatives, chips, technical, screening, backtest, portfolio, research, prompts, evals) rather than a legacy code path, so the module tree mirrors bawan's intended architecture.""")

out = os.path.join(os.path.dirname(__file__), "..", "authored", "phase1-authored.json")
out = os.path.normpath(out)
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", encoding="utf-8") as f:
    json.dump(A, f, ensure_ascii=False, indent=2)
print(f"wrote {len(A)} authored bodies -> {out}")
