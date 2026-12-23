# Module maverick-mcp/maverick/research/providers

<a id="bawan.research.provider-exa"></a>
### bawan.research.provider-exa — Exa Search Provider

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.research.provider-exa.md
- citations:
- maverick-mcp/maverick/research/providers/exa.py:303-321 (static) sha256:c55aa1279407afb050ccfa55f0cb4faf28f22400457caa249971f4063a8e0290
- maverick-mcp/maverick/research/providers/exa.py:255-301 (static) sha256:29ad927d6ad6e2c370be27448829b0bcc52d5ed88a99d0eeac847d2cd4197b99
- maverick-mcp/maverick/research/providers/exa.py:224-253 (static) sha256:2ed403525a2c94e345423ddfca0f4feb390fc26274f6e6b31165a6cc5b8bb7c0
- maverick-mcp/maverick/research/providers/exa.py:137-154 (static) sha256:9e0147b712fd004d488bb64f933c1c3fc017d8ec5e41efc777d2c1c680992fcb
- maverick-mcp/maverick/research/providers/exa.py:156-222 (static) sha256:8f619ab1755262fe9e3892599327f6e1765851aa33b3f8cbd5c0de39f39b791f
- maverick-mcp/maverick/research/providers/exa.py:129-135 (static) sha256:973dc0e1bc96e3566835b78473b83beb541b07ab58364484f5e5e4a0c6e1b25c

WHEN a query lacks financial context, THE EXA PROVIDER SHALL append financial analysis terms for company-like queries, stock performance terms for short uppercase tickers, and SEC filings terms for analysis/research queries; otherwise it returns the query unchanged; WHEN building Exa parameters, THE EXA PROVIDER SHALL set the query, result count, and 5000-char text contents, then apply per-strategy options: authoritative includes financial domains with a 2020 cutoff, comprehensive excludes social domains with neural type and a 2018 cutoff, hybrid excludes social domains with a 2019 cutoff, and auto excludes the first five social domains; the financial query enhancer is applied when it changes the query; WHEN an Exa response arrives, THE EXA PROVIDER SHALL convert each result to the standard dict shape - content truncated to 2000 chars and raw content to 5000, score defaulting to 0.7, financial relevance, domain, and authoritativeness - and sort by financial relevance then score; WHEN a financial search is requested, THE EXA PROVIDER SHALL delegate to the shared strategy runner with the requested strategy ('hybrid', 'authoritative', 'comprehensive', or 'auto'), defaulting to hybrid; WHEN a search strategy runs, THE EXA PROVIDER SHALL refuse with WebSearchError when unhealthy, compute the adaptive timeout, and execute the call (lazily importing exa_py and normalizing the response) under the platform circuit breaker named 'exa_search' with asyncio.wait_for; IF it times out, the circuit is open, or the call fails, THEN record the failure and raise WebSearchError, while success records a reset; WHEN a general web search is requested, THE EXA PROVIDER SHALL delegate to the shared strategy runner with the 'auto' strategy, honoring the adaptive timeout and optional timeout budget.

Derives from maverick.research.providers.exa.enhance-financial-query, maverick.research.providers.exa.get-search-params, maverick.research.providers.exa.normalize-response, maverick.research.providers.exa.search-financial, maverick.research.providers.exa.search-with-strategy, maverick.research.providers.exa.search

<a id="bawan.research.provider-searxng"></a>
### bawan.research.provider-searxng — SearXNG Search Provider

- type: requirement
- ears: unwanted
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.research.provider-searxng.md
- citations:
- maverick-mcp/maverick/research/providers/searxng.py:156-207 (static) sha256:49cee3236744b33299a89aa0036812a7d8cfd594e00c6cb228bca02d56007886
- maverick-mcp/maverick/research/providers/searxng.py:103-154 (static) sha256:18535492fe9adbcf32d1842d730d76d2ff860cceed6206a85e9b53af5e12baf7

WHEN a SearXNG response arrives, THE SEARXNG PROVIDER SHALL convert its JSON results into the shared provider result shape (snippets capped at 2000 chars, financial-relevance and authority scoring, default score 0.7), sorted by relevance then score; IF the instance answers 403 or non-JSON body, THEN it SHALL raise WebSearchError with instructions to enable the JSON format in settings.yml, and IF the status is any other 4xx/5xx, THEN raise WebSearchError with the HTTP status; WHEN a search is requested, THE SEARXNG PROVIDER SHALL refuse with WebSearchError while unhealthy, otherwise issue a resilient GET to /search through the shared rate limiter and circuit breaker under an adaptive timeout, record success or failure for the health gate, and RETURN at most num_results normalized results; timeouts, breaker-open, and HTTP errors are wrapped as WebSearchError.

Derives from maverick.research.providers.searxng.normalize-response, maverick.research.providers.searxng.search

<a id="bawan.research.providers-base"></a>
### bawan.research.providers-base — Research Providers Base

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.research.providers-base.md
- citations:
- maverick-mcp/maverick/research/providers/base.py:71-96 (static) sha256:5d965569ad86edb9d9ba3e91028e41bb51a9bde7a0ea329a23be67db7fdef59e
- maverick-mcp/maverick/research/providers/base.py:145-147 (static) sha256:902d479d64e99cf54239a43419a6fc6be9129d7c8b1909850267ba7a44622e59
- maverick-mcp/maverick/research/providers/base.py:98-123 (static) sha256:f7862c0b832ee6c446f65f7b6ab60052ac87f21ccc0b7212ffabc6dcdd6b4f9d
- maverick-mcp/maverick/research/providers/base.py:125-133 (static) sha256:361fdc059c708a7dd2f11e3a0956698b7c82103fe1b446275b7a4130c8fe4027
- maverick-mcp/maverick/research/providers/base.py:149-174 (static) sha256:56746ee5806e6d160a366c97f1f7e9fe723ba7e4bf172d8826d9eebe9f8d2fe7
- maverick-mcp/maverick/research/providers/base.py:139-143 (static) sha256:1ba7b1d6ecca1a3c38a7cfe28addc9c5eca4c686ef6ce6859421e5beeab1633b
- maverick-mcp/maverick/research/providers/base.py:176-192 (static) sha256:62cea8b3a6b84d14d9814a959d305b7f089d6f469eced40f0e76d5afae135323

WHEN a search timeout is calculated, THE SEARCH PROVIDER SHALL tier it by query length (30s for up to 3 words, 45s up to 8 words, 60s beyond) and, when a positive timeout budget is given, shrink it to 60% of the budget with a 30-second floor, never returning less than the 30-second minimum; THE WEB SEARCH PROVIDER SHALL expose an async get_content(url) returning extracted content for a URL; the base implementation raises NotImplementedError for subclasses to override; WHEN a search failure is recorded, THE SEARCH PROVIDER SHALL increment the failure count and disable the provider (with a warning) after the configured timeout-failure threshold consecutive timeouts or 6 non-timeout failures; WHEN a search succeeds, THE SEARCH PROVIDER SHALL log a recovery message if there were prior failures, then reset the failure count to zero and mark the provider healthy again; WHEN searching multiple providers, THE SEARCH PROVIDER SHALL run each query through self.search per provider (defaulting to ['exa']), log and skip failed queries, and return results aggregated per provider name; THE WEB SEARCH PROVIDER SHALL expose an async search(query, num_results=10, timeout_budget=None) returning a list of result dicts; the base implementation raises NotImplementedError for subclasses to override; WHEN a timeframe string is converted, THE SEARCH PROVIDER SHALL map '1d', '1w', and '1m' to the corresponding date before now formatted as YYYY-MM-DD, and return None for unsupported timeframes.

Derives from maverick.research.providers.base.calculate-timeout, maverick.research.providers.base.get-content, maverick.research.providers.base.record-failure, maverick.research.providers.base.record-success, maverick.research.providers.base.search-multiple-providers, maverick.research.providers.base.search, maverick.research.providers.base.timeframe-to-date

<a id="bawan.research.scoring"></a>
### bawan.research.scoring — Research Scoring

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.research.scoring.md
- citations:
- maverick-mcp/maverick/research/providers/scoring.py:103-154 (static) sha256:2dc2021b6ab8cadaa407aee7068e25074bc3bf5183d5d914798ab305fd2f054e
- maverick-mcp/maverick/research/providers/scoring.py:98-100 (static) sha256:27ea50ab00218300a42a9f77eb800384f58e8f777ef2749a090ec8080bdf7385

WHEN scoring a result's financial relevance, THE SCORING LAYER SHALL add a domain-tier bonus (0.4 top-tier, 0.3 high-quality, 0.2 other financial domains), capped keyword-density credit (0.05 per match, max 0.3), a 0.1 title bonus for financial terms, and a recency bonus (0.1 within 30 days, 0.05 within 90), clamped to 1.0; unparseable dates are ignored; WHEN checking a URL, THE SCORING LAYER SHALL report whether its domain is one of the authoritative financial sources (SEC/EDGAR, Federal Reserve, Treasury, Bloomberg, Reuters, WSJ, FT).

Derives from maverick.research.providers.scoring.financial-relevance, maverick.research.providers.scoring.is-authoritative-source
