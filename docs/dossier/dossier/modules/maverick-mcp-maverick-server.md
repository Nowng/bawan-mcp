# Module maverick-mcp/maverick/server

<a id="bawan.platform.server-app"></a>
### bawan.platform.server-app — Entry point: parse, load env, build, and run server

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.server-app.md
- citations:
- maverick-mcp/maverick/server/app.py:18-41 (static) sha256:1af2f2d04203b392c16dbf1dbb12db086fb968b9472c9cd2c740515e8bfcabc5
- maverick-mcp/maverick/server/app.py:69-93 (static) sha256:a6320d5c77e70fb432268f740db90a99d7313be0b27615627357f38317f4e532
- maverick-mcp/maverick/server/app.py:44-66 (static) sha256:0a1e7cb538ab15d44991bd634648109c478d45b6fd9d49a235f8ca98f8d69901

WHEN the process starts, THE BAWAN CLI SHALL parse args — --transport restricted to stdio (default, for Claude Desktop) or http, plus --host (default 127.0.0.1) and --port (default 8003, the legacy server's own default since PlatformSettings has no server-port field) applying only to the http transport — load a .env file anchored at the current working directory (find_dotenv(usecwd=True)) into the process environment without overriding real environment variables (an explicitly set DATABASE_URL still wins, and a missing .env is a silent no-op), set up logging, and build the assembled server; IF the build fails (invalid settings, bad DATABASE_URL), THEN it SHALL log the error, print a one-line startup-failure message to stderr, and exit non-zero (SystemExit(1)) instead of a raw traceback, then run the server on stdio or on streamable HTTP at the given host and port.

Derives from maverick.server.app.load-env-file, maverick.server.app.main, maverick.server.app.parse-args

<a id="bawan.platform.server-assembly"></a>
### bawan.platform.server-assembly — Assemble all domain services onto one FastMCP server

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.server-assembly.md
- citations:
- maverick-mcp/maverick/server/assembly.py:28-96 (static) sha256:537463709926eee2c4438d63bf28befc53032e6d10024505857e900302dae276

WHEN the application boots, THE BAWAN MCP SERVER SHALL build a single FastMCP instance by resolving the shared platform settings, engine, and cache, then constructing MarketDataService first and injecting it into the screening, portfolio, and technical services, wiring JournalService into the portfolio tools, and configuring and registering every domain's tools and prompts; Backtesting and Research services are constructed and registered only when their optional extras are installed, so a base install never raises during assembly.

Derives from maverick.server.assembly.build-server

<a id="bawan.prompts.workflow-prompts"></a>
### bawan.prompts.workflow-prompts — Workflow Prompts

- type: requirement
- ears: event
- status: confirmed
- nature: presentation
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.prompts.workflow-prompts.md
- citations:
- maverick-mcp/maverick/server/prompts.py:10-33 (static) sha256:9683a2d7ec0c2b044f3443f818f64dcb43714d52064d3350ea16afaeedc40104
- maverick-mcp/maverick/server/prompts.py:88-94 (static) sha256:612ac9845bf5fc6bb0676c7ec41007080695178e8037512ef6cfc93ee57e4d00
- maverick-mcp/maverick/server/prompts.py:36-57 (static) sha256:2f847370df376101c9129dc03a186d373f2edb115d2b126d10bac40474c9f868
- maverick-mcp/maverick/server/prompts.py:60-85 (static) sha256:64e3bad63d56792a6fa0c5240c8e9ade79c454b62da56fa94310b1a1996de7de

WHEN an analyst requests the single-ticker analysis workflow, THE PROMPT GENERATOR SHALL return a markdown workflow covering data retrieval, indicator computation, support and resistance identification, and an outlook, optionally embedding the caller-supplied notes into the prompt text; WHEN the server is being assembled, THE PROMPT REGISTRY SHALL register the analysis and portfolio-review workflow prompts on the server and add the backtest workflow prompt only when the backtest-prompt flag is enabled; WHEN a portfolio review is requested, THE PROMPT GENERATOR SHALL return a markdown workflow covering per-holding analysis, allocation and risk checks, and rebalancing suggestions, optionally incorporating the caller-supplied notes into the prompt text; WHEN a backtest workflow is requested, THE PROMPT GENERATOR SHALL return a markdown workflow covering strategy selection, data range, run configuration, and performance review, optionally incorporating the caller-supplied strategy, symbol, and date-range hints into the prompt text.

Derives from maverick.server.prompts.analyze-stock, maverick.server.prompts.register, maverick.server.prompts.review-portfolio, maverick.server.prompts.run-backtest-workflow
