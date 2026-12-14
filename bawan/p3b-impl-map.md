# P3b portfolio implementation map

Port of `maverick-mcp/maverick/portfolio/` (15 files, 4195L) + `tests/portfolio/`
(16 files, 7422L) into `bawan-mcp`, plus the platform prerequisites portfolio hard-depends
on. Server tool target: 122 → ~135 (portfolio registers 13 tools + 1 resource
`portfolio://my-holdings`). Spec store nodes: `bawan.p3.portfolio-*` (see contract §6).

Reference wiring (maverick-mcp/maverick/server/assembly.py:55-77):
`engine = create_engine_from_settings(settings.database)`;
`PortfolioService(engine, market_data)`; `JournalService(engine)` (standalone sibling,
shared engine, own schema); `portfolio_tools.configure(portfolio, journal_service=journal)`;
`portfolio_tools.register(mcp)` — unconditional, no availability gate.

## Rulings

### R1 — platform.db + platform.telemetry pulled forward from P3d
Portfolio's service layer imports `ensure_schema, read_only_session_scope, session_scope`
from `platform.db` (service.py:32, service_journal.py:39, service_watchlist.py:20) and
`get_logger` from `platform.telemetry` (5 modules). maverick registers portfolio tools
unconditionally, so these are hard prerequisites — Task A ports them ahead of the domain:
- `bawan/platform/telemetry.py` ← maverick 119L (stdlib-only + `TelemetrySettings`).
- `bawan/platform/db.py` ← maverick 460L (sqlalchemy engine/pool/session plumbing;
  imports only `config.DatabaseSettings` + `telemetry.get_logger` — clean).
P3d then shrinks to cache + prompts (+ whatever the config cluster already covers).

### R2 — dependencies: sqlalchemy + aiosqlite as core deps
Add to bawan core dependencies: `sqlalchemy[asyncio]>=2.0.50`, `aiosqlite>=0.22.1`
(maverick core pins). Do NOT add `psycopg2-binary`/`asyncpg`: postgres drivers load by
URL scheme at runtime; without them a postgres URL simply fails to resolve — documented
deviation (bawan's supported store is SQLite; `db.py` itself imports no driver).

### R3 — market-data seam (yfinance is unportable)
maverick's `MarketDataService` is yfinance-backed (service.py:377 `self._yf.info`);
portfolio consumes exactly three methods:
1. `await market_data.get_quote(ticker)` → `Quote` (service.py:250)
2. `await market_data.get_price_history(ticker, start, None)` → `pd.DataFrame`
   (analysis.py:102, :340; consumes columns Close/High/Low/Volume, tail/iloc order)
3. `await market_data.get_fundamentals(ticker)` → `Fundamentals` (service_risk.py:35)

Seam (same pattern as P3a's PriceHistorySource, impl-map R4): define
`PortfolioMarketDataSource` Protocol + a TWSE-backed adapter over bawan's market_data
realtime/company/history services, in `bawan/portfolio/market_adapter.py`
(P3a precedent: the adapter lives domain-side, `bawan/technical/price_adapter.py`).
Field-level mapping: see p3b-porting-contract.md §1C (filled from the recon researcher
report; adapter fills consumed fields from TWSE sources, documented fallbacks where
bawan has no source). `Quote`/`Fundamentals` pydantic models port from
maverick-mcp/maverick/market_data/types.py:26/:93 into `bawan/market_data/types.py`.
Service modules keep the parameter name `market_data` with a quoted Protocol annotation
under TYPE_CHECKING (P3a Task E precedent).

### R4 — ToolRegistrar gains a `resource()` passthrough
portfolio/tools.py:446 calls `mcp.resource("portfolio://my-holdings")(...)`. bawan's
`ToolRegistrar` (registry.py:122ff) only wraps `.tool()`. Add:
```python
def resource(self, uri: str) -> Any:
    return self._mcp.resource(uri)
```
No defaults injected (resources carry no annotations/tags); the module's tags still
govern tool hiding via `show_only_sources`. Documented platform deviation, Task D.

### R5 — package `__init__.py`: eager re-exports + appended register_tools
maverick's portfolio `__init__.py` (45L) is EAGER re-export surface (no lazy engine-root
like backtesting — portfolio has no heavy extra). Port it rename-only, then append the
bawan discovery entry `register_tools(registrar, client=None)` mirroring assembly.py:55-77
(engine from `get_platform_settings().database` + R3 adapter + PortfolioService +
JournalService + configure + register). registry.py discovery calls
`module.register_tools(ToolRegistrar(...), client)` positionally — signature must match.
sqlalchemy becomes a core dep (R2), so eager imports are safe.

### R6 — layer contracts (import-linter): portfolio layers contract
Add one layers contract mirroring maverick's portfolio contract (test_layers.py:12
asserts its existence — check its exact layering when porting):
`tools/tools_journal` > `service/service_journal/service_watchlist/service_risk` >
`analysis/risk/ledger/data/watchlist/journal` > `config` > `types`, with
`bawan.portfolio.market_adapter` above `types` (it imports market_data types).
Forbidden-contract: portfolio core (types/config/ledger/data/watchlist/journal) must
never import `bawan.market_data` or other domains — only the seam adapter and services
touch market_data. Do NOT list nonexistent modules (P3a Task F lesson: import-linter
refuses to load contracts referencing modules that don't exist; screening still absent).

### R7 — registry: zero edits
`SOURCE_TAGS["bawan.portfolio"] = frozenset({"twse", "tpex"})` already present
(registry.py:61). `discover_tool_modules` picks up `bawan/portfolio/` once its
`__init__.py` exists (Task D). No other registry change except R4's `resource()`.

### R8 — test placement
Domain tests → new `tests/portfolio/` (mirrors `tests/backtest/` precedent), including
the reference `conftest.py` (85L) and empty `__init__.py`. Platform tests →
`tests/unit/test_db.py` + `tests/unit/test_telemetry.py` (bawan's tests/unit is flat).
Tool-count probes updated only if a test pins 122 (grep first; P3a found none).

### R9 — prompts and evals excluded
maverick's server/prompts.py mentions portfolio but prompts land in P3d; evals out of
scope for all P3.

## Task waves

- **A (platform prerequisites)**: telemetry.py, db.py, config cluster append
  (`_clean_bool`, `_resolve_database_url`, `_resolve_pool_max_overflow`,
  `DatabaseSettings`, `RedisSettings`, `CacheSettings`, `HttpSettings`,
  `TelemetrySettings`, `PlatformSettings`, `get_platform_settings` from maverick
  platform/config.py:20-158), pyproject deps (R2), tests/unit test_db.py +
  test_telemetry.py. No portfolio files. Gate: full green + contracts kept.
- **B (portfolio core, no market data)**: types, config, ledger, watchlist, journal,
  analysis, risk, data + tests (test_types, test_config, test_ledger, test_watchlist,
  test_watchlist_missing_id, test_journal, test_analysis, test_risk,
  test_risk_validation, test_data) + conftest.py + tests/portfolio/__init__.py.
- **C (services + seam)**: service, service_journal, service_watchlist, service_risk +
  `bawan/market_data/types.py` (Quote/Fundamentals) + `bawan/portfolio/market_adapter.py`
  + tests (test_service, test_service_journal, test_service_concurrency).
- **D (tools + wiring, FINAL)**: tools, tools_journal, `__init__.py` (R5), ToolRegistrar
  `.resource()` (R4), layers contract (R6), test_tools, test_layers; probe
  122 → 135 tools (+1 resource).

## Trace

See p3b-porting-contract.md §6 (reference → target, task wave).