# Module maverick-mcp/maverick/research

<a id="bawan.research.config"></a>
### bawan.research.config — Normalize the SearXNG base URL

- type: requirement
- ears: unwanted
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.research.config.md
- citations:
- maverick-mcp/maverick/research/config.py:110-116 (static) sha256:301fef732528599d0b115ddecaaf7bf040d0582a610572f87b5443dab5f456c5

WHEN a SEARXNG_BASE_URL value is provided, THE SETTINGS VALIDATOR SHALL strip whitespace and trailing slashes and pass None through; IF the value does not start with http:// or https://, THEN raise ValueError.

Derives from maverick.research.config.normalize-searxng-base-url

<a id="bawan.research.research-root"></a>
### bawan.research.research-root — Lazily resolve extra-only research names

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.research.research-root.md
- citations:
- maverick-mcp/maverick/research/__init__.py:89-108 (static) sha256:8127fed94377706a2b17cf288a70c1c744cf5863106e327c4bccd0d22d84c6f7

WHEN an attribute is accessed on the research package, THE RESEARCH PACKAGE SHALL raise AttributeError for names outside the lazy-export table, raise an ImportError naming the '[research]' extra when the extra is not installed, and otherwise import the target module and return the requested name, so a missing extra surfaces one clear error instead of an opaque upstream import trace.

Derives from maverick.research.getattr

<a id="bawan.research.service"></a>
### bawan.research.service — Research Service

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.research.service.md
- citations:
- maverick-mcp/maverick/research/service.py:302-376 (static) sha256:9e707a21b820e81d04bd90fad5ac7ae8e656ae947e9b7a8f493a2668a0099dd9
- maverick-mcp/maverick/research/service.py:378-444 (static) sha256:c75ffbc7dc9fd8165297cf45218c3ed3e532e7ea5215a39ac6be9173ee1aeea2
- maverick-mcp/maverick/research/service.py:196-217 (static) sha256:06312031268e3fd1857b3ce8985eefad9d226ea574b88a4573725a795820c780
- maverick-mcp/maverick/research/service.py:224-300 (static) sha256:77b15ecd7805407e95eba9cca1d1e7a6601d858b05cc04fa437a627cb607cc9c

WHEN a company research request arrives for a symbol, THE RESEARCH SERVICE SHALL validate configuration, resolve persona and the company-specific depth/timeframe/max-sources settings, run the agent's research_company_comprehensive under the depth timeout with optional competitive analysis, and RETURN a CompanyResearchResult with the real report fields and symbol/competitive-analysis metadata; IF configuration is missing, the run times out, or the agent fails, THEN it SHALL RETURN the corresponding typed ResearchError rather than raise; WHEN a sentiment analysis request arrives for a topic, THE RESEARCH SERVICE SHALL validate configuration, resolve persona and the sentiment depth/timeframe/max-sources settings, run the agent's analyze_market_sentiment under the depth timeout, and RETURN a SentimentAnalysisResult with overall sentiment, top-3 insights, and opportunity-based themes; IF configuration is missing, the run times out, or the agent fails, THEN it SHALL RETURN the corresponding typed ResearchError rather than raise; WHEN a research request begins, THE RESEARCH SERVICE SHALL check the selected search backend and the LLM provider configuration and RETURN a typed ResearchError naming exactly what to set (search key or base URL, then LLM_PROVIDER/LLM_API_KEY/LLM_MODEL) or None when configured; IF LLM provider settings construction raises a pydantic ValueError (LLM_PROVIDER set without key/model/base URL), THEN the error is routed through the same typed configuration-error shape instead of escaping raw; WHEN a comprehensive research request arrives with a query, THE RESEARCH SERVICE SHALL validate configuration, resolve persona, depth, sources, and timeframe from arguments and settings, run the agent's research_topic under asyncio.wait_for with the depth timeout, and RETURN a ComprehensiveResearchResult built from the real ResearchReport fields (synthesis summary, top-5 insights, opportunity-based themes, computed timeout warning); IF configuration is missing, the run times out, or the agent fails, THEN it SHALL RETURN the corresponding typed ResearchError rather than raise.

Derives from maverick.research.service.analyze-company, maverick.research.service.analyze-sentiment, maverick.research.service.configuration-error, maverick.research.service.run-comprehensive

<a id="bawan.research.service-support"></a>
### bawan.research.service-support — Research Service Support

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.research.service-support.md
- citations:
- maverick-mcp/maverick/research/service_support.py:245-277 (static) sha256:7a38c864c926aec933ea198e8f3a0633abe06bd37d96cebc60f4d5a7918e68ee
- maverick-mcp/maverick/research/service_support.py:127-173 (static) sha256:2ddbecdfba02fc48a74162e77f743a2d1eb2b5797a9e00f0549d58fb4dd1179b
- maverick-mcp/maverick/research/service_support.py:201-228 (static) sha256:2c81276fd5b975dd0963c1fddaf822855bb37118d26239cbc46060af45cec8a3

WHEN a research report completes, THE RESEARCH SERVICE SHALL build ResearchMetadata recording persona, scope, timeframe, source counts, sequential_graph execution mode, and elapsed time, flagging timeout_warning when elapsed time reaches 80% of the depth budget, with optimization_features empty and parallel processing disabled to reflect the real architecture rather than legacy's claimed feature list; WHEN research configuration is checked, THE RESEARCH SERVICE SUPPORT SHALL return a (message, details) problem for the first missing prerequisite — the selected search backend (SEARXNG_BASE_URL for searxng, EXA_API_KEY otherwise) first, then the BYOK LLM (LLM_PROVIDER plus LLM_API_KEY and LLM_MODEL) — or None when both are configured; WHEN a research run exceeds its timeout, THE RESEARCH SERVICE SHALL produce a typed ResearchError with error_type "timeout" naming the elapsed budget and scope, carrying reduce_scope and narrow_query suggestions — deliberately dropping legacy's reduce_sources advice, since max_sources no longer affects execution time.

Derives from maverick.research.service-support.build-metadata, maverick.research.service-support.configuration-problem, maverick.research.service-support.timeout-error

<a id="bawan.research.tools"></a>
### bawan.research.tools — Research Tools

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.research.tools.md
- citations:
- maverick-mcp/maverick/research/tools.py:164-175 (static) sha256:f858973e68015d769defe3edbe606357147f16bff9aa32a21194369b7522ccab
- maverick-mcp/maverick/research/tools.py:107-130 (static) sha256:640fe533bb3541e130511a7e3fd9bf5fd3bebad1d72972c04dc5a53252aba05c
- maverick-mcp/maverick/research/tools.py:133-154 (static) sha256:df226fb820789d321016e3db38f08cc1c1e26d4ac52afd8368611f12cecfa831
- maverick-mcp/maverick/research/tools.py:75-104 (static) sha256:46103bdeaa9b1dfd5119b88542b8700e1e2b35313324f0a144033e1f1fec4caf

WHEN register is called, THE RESEARCH TOOLS MODULE SHALL register all three research_* tools with readOnlyHint and openWorldHint annotations, or — when the [research] extra (langgraph/exa-py) is not installed — register zero tools and log one warning telling the user to install the extra; it never raises either way, so a base install boots without a traceback; WHEN the research_analyze_company tool is invoked with a symbol and optional include_competitive_analysis and persona, THE RESEARCH TOOLS SHALL delegate to ResearchService.analyze_company and return the typed result envelope as JSON with status "success"; any failure returns {"status": "error", "error": ...}; WHEN the research_analyze_sentiment tool is invoked with a topic and optional timeframe and persona, THE RESEARCH TOOLS SHALL delegate to ResearchService.analyze_sentiment and return the typed result envelope as JSON with status "success"; any failure returns {"status": "error", "error": ...}; WHEN the research_run_comprehensive tool is invoked with a query and optional persona, research_scope, max_sources, and timeframe, THE RESEARCH TOOLS SHALL delegate to ResearchService.run_comprehensive and return the typed result envelope as JSON with status "success"; any failure — missing service or a raised exception — returns {"status": "error", "error": ...}.

Derives from maverick.research.tools.register, maverick.research.tools.research-analyze-company, maverick.research.tools.research-analyze-sentiment, maverick.research.tools.research-run-comprehensive
