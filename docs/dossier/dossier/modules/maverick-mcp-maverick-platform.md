# Module maverick-mcp/maverick/platform

<a id="bawan.platform.config"></a>
### bawan.platform.config — Platform Configuration

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.config.md
- citations:
- maverick-mcp/maverick/platform/config.py:154-156 (static) sha256:391b1cac0edfcb065b5c00144e32a37d23718d4fbe458eb4d67dccdbd4f519d7
- maverick-mcp/maverick/platform/config.py:48-57 (static) sha256:0aea832be9f32abd4396f38368b3b3868302e6f5e043ae24271da4b540e9c7af
- maverick-mcp/maverick/platform/config.py:60-67 (static) sha256:a5186675baf1ad7501ed79fdc0b6c1e4665aed52a28a563da69531bec37d0cb0
- maverick-mcp/maverick/platform/config.py:70-72 (static) sha256:aee00e8effd9a1f81d9c12bee559fa7e0b017d6392ccb97c5557996d3d074a8e

WHEN a component requests platform settings, THE PLATFORM CONFIG SHALL return the process-wide cached settings singleton, building it from the environment on first access; WHEN database settings are resolved, THE PLATFORM CONFIG SHALL use in-memory SQLite in CI environments, otherwise the DATABASE_URL or POSTGRES_URL environment variable, and finally a file-based SQLite database as the last resort; WHEN pool settings are resolved, THE PLATFORM CONFIG SHALL take DB_POOL_MAX_OVERFLOW, falling back to DB_MAX_OVERFLOW, and otherwise default to 10; WHEN Redis settings are resolved, THE PLATFORM CONFIG SHALL wrap the REDIS_PASSWORD environment variable in a SecretStr, or return None when it is unset.

Derives from maverick.platform.config.get-platform-settings, maverick.platform.config.resolve-database-url, maverick.platform.config.resolve-pool-max-overflow, maverick.platform.config.resolve-redis-password

<a id="bawan.platform.db"></a>
### bawan.platform.db — Database Layer

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.db.md
- citations:
- maverick-mcp/maverick/platform/db.py:448-460 (static) sha256:70f4a752853e976153de0a80c7a6c22113a72d843685b0739512d1da4379d9ae
- maverick-mcp/maverick/platform/db.py:250-293 (static) sha256:3f0262ea89c00810a384c0b93329b0ca2ba8e0249479665e5d4870acfa40d570
- maverick-mcp/maverick/platform/db.py:205-247 (static) sha256:06ff633adcc47c10fc4d53a680f16288c72614857c04f2446c3d7a198e939dcc
- maverick-mcp/maverick/platform/db.py:193-202 (static) sha256:57da3aac8b3e36c06ec1002ab0d3785998e66c8d55a2979b9de95e790cdd8398
- maverick-mcp/maverick/platform/db.py:308-404 (static) sha256:789c139d39a43bb60291731a6479ee539eeeee306ca56a99641baa04633f85b1
- maverick-mcp/maverick/platform/db.py:433-444 (static) sha256:b8bb325a01e397c764ffe7540249c519be4de705a4faf852f7981d1f6630fc19
- maverick-mcp/maverick/platform/db.py:408-429 (static) sha256:84152bcd6de1a175c29a93862599cabef0a8d21fa859171024b8260d09777781

WHEN an async session scope runs, THE DATABASE LAYER SHALL commit on success, roll back and re-raise on exception, and always close the async session; WHEN an async engine is built from database settings, THE DATABASE LAYER SHALL first rewrite the URL to the async driver (sqlite+aiosqlite or postgresql+asyncpg) and then mirror the sync engine policy: async serialized StaticPool for memory SQLite, NullPool for file SQLite with check_same_thread disabled, foreign-key enforcement, and a tuned pool or NullPool for Postgres; WHEN a sync engine is built from database settings, THE DATABASE LAYER SHALL use a serialized StaticPool for memory SQLite and NullPool for file SQLite with check_same_thread disabled, enable SQLite foreign keys, and otherwise create a QueuePool tuned from the settings for Postgres (adding connect and statement timeouts) or a NullPool when pooling is disabled; WHEN a SQLite connection is opened on an engine built by this module, THE DATABASE LAYER SHALL execute PRAGMA foreign_keys=ON on that connection; the listener is registered per-engine, never at the Engine class level, so engines built elsewhere are unaffected; WHEN schema creation is requested for an engine and metadata, THE DATABASE LAYER SHALL lazily create missing tables and add missing plain nullable columns exactly once per (engine, table set), skipping non-nullable or constrained columns with a warning and isolating each ALTER so a migration race cannot block startup, and RETURN True if any DDL was executed or False when the schema was already known present; WHEN a read-only session scope runs, THE DATABASE LAYER SHALL never commit, roll back and re-raise on exception, and always close the session; WHEN a session scope runs, THE DATABASE LAYER SHALL commit on success, roll back and re-raise on exception, and always close the session; when sqlite_immediate is requested on SQLite it SHALL reserve the writer with BEGIN IMMEDIATE before any reads.

Derives from maverick.platform.db.async-session-scope, maverick.platform.db.create-async-engine-from-settings, maverick.platform.db.create-engine-from-settings, maverick.platform.db.enable-sqlite-foreign-keys, maverick.platform.db.ensure-schema, maverick.platform.db.read-only-session-scope, maverick.platform.db.session-scope

<a id="bawan.platform.http-resilience"></a>
### bawan.platform.http-resilience — Rate-limit, retry, and circuit-break outbound calls

- type: requirement
- ears: state
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.http-resilience.md
- citations:
- maverick-mcp/maverick/platform/http.py:156-170 (static) sha256:df18947004fe4dba94b55d55b01c016580514ec7763c6af8451e5bcd4198430b
- maverick-mcp/maverick/platform/http.py:82-126 (static) sha256:b3cb4a0d35a8fc478d014fa1fe3e49b0174beaf4f86fe30871e4806917dc7c5b
- maverick-mcp/maverick/platform/http.py:230-268 (static) sha256:519882a5c2f0a9fcb8b79ddad1b0c68658e025682d194bc07fc4c27eec968be2
- maverick-mcp/maverick/platform/http.py:173-206 (static) sha256:2277f2351e90bf67efbf8bd163e0ff48bb94a42732a1d431e9de0aee56c36b2f

WHEN an outbound call is made, THE BAWAN RESILIENCE LAYER SHALL resolve settings (parameter or platform-wide), wait for the shared per-name token-bucket rate limiter — which refills tokens by elapsed time, consumes one when available, and otherwise sleeps exactly the deficit's worth of time and re-checks — then run a retry helper inside the per-name circuit breaker: the retry helper retries on retryable statuses (default 429, 500, 502, 503, 504) and transport errors with exponential backoff (backoff_base * 2**attempt), returning the last retryable response when retries are exhausted but re-raising transport errors; while the breaker state machine governs the admitted call, it fails fast with CircuitOpenError while open and inside the recovery window, admits exactly one probe once the window elapses, counts consecutive failures and opens at the configured threshold, closes on probe success, reopens with a fresh window on probe failure or probe cancellation, and ignores results whose generation predates a newer open or reset, so a persistently failing dependency stops taking traffic with CircuitOpenError while exhausted retryable statuses raise inside the breaker and other statuses pass through to provider handling.

Derives from maverick.platform.http.acquire, maverick.platform.http.call, maverick.platform.http.request-resilient, maverick.platform.http.request-with-retry

<a id="bawan.platform.llm"></a>
### bawan.platform.llm — LLM Settings

- type: requirement
- ears: ubiquitous
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.llm.md
- citations:
- maverick-mcp/maverick/platform/llm.py:105-107 (static) sha256:36fec56af81abf700bf51c44f2a5b5f8d1df65ce5937cc0c9637416a8d4358d6
- maverick-mcp/maverick/platform/llm.py:115-179 (static) sha256:a6b7e88b70a4d3749fd435db21dec5c70e51e96ce70a33a7861f8bd2f2e23d0a
- maverick-mcp/maverick/platform/llm.py:79-101 (static) sha256:d0dcd7e5366ff86f6fb8752eb9727e45abeadcfa6cbcea6d1178f5df14934696

THE LLM SETTINGS ACCESSOR SHALL return the process-wide cached LLMSettings singleton, building it from the environment on first use only; WHEN a chat model is requested, THE LLM FACTORY SHALL raise a ValueError naming the valid providers when none is configured, lazily import the provider package so the platform stays importable without langchain (raising a clear ImportError naming the research extra when missing), build ChatAnthropic for the anthropic provider and ChatOpenAI for openai, openai_compatible, and openrouter, and forward an explicitly configured temperature through extra_body so SDK validation cannot drop it while omitting it entirely when unset so the provider default applies; THE LLM SETTINGS SHALL fail construction whenever a provider is configured without LLM_API_KEY or LLM_MODEL, SHALL require LLM_BASE_URL for the openai_compatible provider, and SHALL default the OpenRouter provider's base URL to the canonical OpenRouter endpoint.

Derives from maverick.platform.llm.get-llm-settings, maverick.platform.llm.get-llm, maverick.platform.llm.validate-configured-provider

<a id="bawan.platform.serde"></a>
### bawan.platform.serde — Serialization Cascade

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.serde.md
- citations:
- maverick-mcp/maverick/platform/serde.py:227-262 (static) sha256:df26581a0fbfa003eccdf339681ca11271416b2408769d154ea612f24c8d0b15
- maverick-mcp/maverick/platform/serde.py:156-211 (static) sha256:d51c92e18db1be298c7af3f5f2d3fd528e417c30d9d52d23e01c254a646ea56e

WHEN a payload is deserialized, THE SERIALIZATION CASCADE SHALL first decompress payloads sniffed as zlib (falling through when the body is not valid zlib), then try msgpack, then JSON, raising ValueError when none of the three formats parse, and reconstruct tagged DataFrame envelopes — including dicts of DataFrames — back into DataFrames; WHEN a value is serialized, THE SERIALIZATION CASCADE SHALL pack DataFrames and dicts containing DataFrames as msgpack+zlib at compression level 1 with index, column, and dtype round-tripping and timezone normalization, degrading a DataFrame to the JSON envelope instead of raising when msgpack packing fails, pack plain msgpack-safe values with plain msgpack, and fall back to JSON with a default handler for datetime, date, Timestamp, Series, and set.

Derives from maverick.platform.serde.deserialize, maverick.platform.serde.serialize

<a id="bawan.platform.telemetry"></a>
### bawan.platform.telemetry — Telemetry & Logging

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.telemetry.md
- citations:
- maverick-mcp/maverick/platform/telemetry.py:48-76 (static) sha256:1fd2bdc04f273c8024c1d4429f626fb62c3e56bef8e0fdbea8de8ea0f6152dc9
- maverick-mcp/maverick/platform/telemetry.py:79-102 (static) sha256:e2ab44dc7aa402afc421bec22c26514fc5968fa0e5f694a706017f72975e3191

WHEN a log record is formatted, THE STRUCTURED FORMATTER SHALL render a single-line JSON object with timestamp, level, logger, message, module, function, and line, attach the current request id when set, mask values of sensitive fields (password, api_key, token, secret, authorization) with the mask string, include exception type, message, and traceback when exc_info is present, and serialize non-JSON-native values with str(); WHEN logging is configured, THE TELEMETRY SETUP SHALL configure the root "bawan" logger with a single handler on stderr (or the provided stream) by default so stdout stays clean for the stdio MCP transport, apply the JSON formatter when json_logs is enabled, remove any pre-existing handlers so repeated calls replace rather than stack, set the configured log level, and disable propagation.

Derives from maverick.platform.telemetry.format, maverick.platform.telemetry.setup-logging
