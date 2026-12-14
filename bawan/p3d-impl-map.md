# P3d impl-map — storage（serde + cache）＋ prompts（9 模板 + registry + 3 workflow）

Companion to `p3d-porting-contract.md` (§1 import tables, §2 header rule, §4 wiring, §5 tests).
Reference sources:

- **serde** ← `maverick-mcp/maverick/platform/serde.py` (262L) — spec node `bawan.platform.serde`
- **cache** ← `maverick-mcp/maverick/platform/cache.py` (481L) — spec node `bawan.platform.cache`
  (node also cites `TWSEMCPServer/sources/caching.py:14-29` — already ported as
  `bawan/sources/caching.py` in an earlier phase; nothing to do there)
- **prompt registry** ← `TWSEMCPServer/prompts/__init__.py` (:1-70, 7 API symbols) — spec node
  `bawan.prompts.registry`
- **9 prompt templates** ← `TWSEMCPServer/prompts/*.py` (71–163L each) — spec nodes
  `bawan.prompts.{dividend-strategy, foreign-investment-analysis, fundamental-healthcheck,
  hotspot-monitoring, institutional-flow, investment-screening, pre-trade-risk-scan,
  stock-trend-analysis, taifex-derivatives}`
- **3 workflow prompts** ← `maverick-mcp/maverick/server/prompts.py` (94L) — spec node
  `bawan.prompts.workflow-prompts`
- Design roadmap: `bawan/2026-12-12-bawan-implementation-design.md:90` — P3d = storage＋prompts.

`bawan/platform/db.py` is ALREADY ported (P3b) — P3d does not touch it.

## Rulings

### R1 — The 13 unregistered tool references: P2 coverage gap, NOT a P3d porting task

Probe (2026-12-14, `build_server()` → `list_tools()`): bawan registers **151 tools**; the TWSE
prompt templates reference **80 `get_*` names**; **13 are not registered**:
`get_company_eps_statistics, get_company_governance_info, get_company_profile,
get_company_profitability_analysis, get_company_quarterly_audit_variance,
get_company_quarterly_earnings_forecast_achievement, get_daily_day_trading_targets,
get_financial_program_abnormal_recommendations, get_margin_loan_restrictions_announcement,
get_market_disposal_stocks, get_otc_institutional, get_securities_trading_changes,
get_suspended_day_trading_announcement`.

These tools DO exist in the TWSE reference (defined via spec tables / plain defs under
`TWSEMCPServer/tools/{company,trading,otc,history}/`), so they are a **P2 porting coverage gap**,
not a naming drift. Per-module missing counts: healthcheck 6, dividend 1, foreign 1,
institutional_flow 1, screening 1, hotspot 1, pre_trade_risk_scan 7, taifex **0**, stock_trend 1.

Ruling: P3d does NOT port the 13 tools (scope discipline — they need TWSE source adapters and
belong to a follow-up P2 gap task, recorded in the ledger). Instead the **server wiring** is
gap-tolerant (R4): every template prompt still registers; its tags are derived from the
resolvable references only; unresolvable names are logged as warnings. The registry module
itself (`prompt_tags` fail-fast `LookupError`) ports **verbatim** — the tolerance lives only in
bawan's own `server.py` wiring, which is not a verbatim-port target (bawan assembly code).
When the 13 tools land later, tags complete automatically (wiring re-derives per build).

### R2 — Module layout

| bawan target | reference source | note |
|---|---|---|
| `bawan/platform/serde.py` | `maverick/platform/serde.py` | verbatim + §1 (msgpack dep, R3) |
| `bawan/platform/cache.py` | `maverick/platform/cache.py` | verbatim + §1 (redis lazy import stays lazy) |
| `bawan/prompts/__init__.py` | `TWSEMCPServer/prompts/__init__.py` | verbatim EXCEPT discovery prefix `prompts.` → `bawan.prompts.` (R2a) |
| `bawan/prompts/<name>.py` ×9 | `TWSEMCPServer/prompts/<name>.py` | verbatim — pure text templates, zero imports |
| `bawan/platform/prompts.py` | `maverick/server/prompts.py` | verbatim + §1; NOT in the prompts package (R2b) |
| `bawan/platform/server.py` | — (NOT a port) | wiring task only (R4); bawan's own P1 skeleton assembly |

### R2a — Registry discovery prefix

`discover_prompt_modules()` hardcodes `f"prompts.{info.name}"`. bawan adaptation:
`f"bawan.prompts.{info.name}"`. Everything else in the registry (TOOL_REFERENCE regex, prompt_of,
prompt_tags, register_all_prompts, `__all__`) stays byte-identical.

### R2b — Workflow prompts live in `bawan/platform/prompts.py`, not `bawan/prompts/`

`discover_prompt_modules()` iterates every non-pkg module under `prompts/` and `prompt_of()`
requires exactly ONE public function. `maverick/server/prompts.py` has three public prompt
functions + `register()` — putting it in the package would break discovery. It goes to
`bawan/platform/prompts.py` (bawan has no `server/` package; `platform/` holds the assembly).
It registers via plain `mcp.prompt(name=...)(fn)` — **untagged**, exactly like the maverick
reference; `show_only_sources` leaves untagged components alone, so behavior matches.

### R3 — Dependencies

Add to `bawan-mcp/pyproject.toml` core `dependencies` (mirroring maverick pins,
`maverick-mcp/pyproject.toml:27-28`):

- `msgpack>=1.2.1` — hard requirement: serde.py imports msgpack at module level.
- `redis[hiredis]>=8.0.1` — cache.py imports `redis.asyncio` LAZILY (`cache.py:328` inside
  `_build_redis_client`); maverick carries it as a core dep, bawan follows (RedisTier is part of
  the ported cache contract).

Add `"redis: marks tests that require Redis access"` to the `[tool.pytest.ini_options] markers`
list (bawan currently declares only `offline`). `test_cache_redis_expiry.py` uses a fake redis
object (no live server needed) — keep its marker declaration honest.

### R4 — Server wiring (Task B only), in `build_server()`

After `registered = register_all_tools(mcp)` (currently the return value is discarded):

1. **Template prompts** — gap-tolerant loop over `bawan.prompts` primitives:
   `discover_prompt_modules()` → `importlib.import_module` → `prompt_tags(inspect.getsource(m),
   registered.tags)` inside `try/except LookupError`; on LookupError re-extract names with
   `TOOL_REFERENCE.findall`, keep the resolvable ones, union their tags from `registered.tags`,
   and `logger.warning` the missing names (one line, names sorted). If zero references resolve,
   register untagged. Then `mcp.prompt(prompt_of(module), tags=set(tags))`.
2. **Workflow prompts** — `from bawan.platform.prompts import register as register_workflow_prompts;
   register_workflow_prompts(mcp)` (registers analyze_stock + review_portfolio always,
   run_backtest_workflow only when `backtesting_extra_available()` — verified `True` in this dev
   env, `bawan/backtest/tools_support.py:44-46`).

Order: tools → template prompts → workflow prompts. Probe after Task B: `list_tools()` count
stays **151**; `list_prompts()` returns **12** names (9 templates + 3 workflows).

### R5 — import-linter: no new contracts

Existing 8 contracts (technical/backtest×3/portfolio×2/screening×2) do not cover
`bawan.platform` or `bawan.prompts`. `bawan/platform/prompts.py` → `bawan.backtest.tools_support`
is allowed (no contract forbids it; `bawan.platform.server` already imports backtest-domain
registration). Templates import nothing. `lint-imports` must stay "0 broken" — no additions.

### R6 — Test placement and adaptations (`tests/unit/`)

| bawan test | reference | adaptation |
|---|---|---|
| `tests/unit/test_serde.py` | `maverick-mcp/tests/platform/test_serde.py` (80L) | imports → `bawan.platform.serde` |
| `tests/unit/test_cache.py` | `maverick-mcp/tests/platform/test_cache.py` (206L) | imports → `bawan.platform.cache` / `bawan.platform.config` (CacheSettings, RedisSettings, reset_platform_settings all verified present: config.py:116/:101/:159) |
| `tests/unit/test_cache_redis_expiry.py` | `maverick-mcp/tests/platform/test_cache_redis_expiry.py` (89L) | imports → bawan; keeps `@pytest.mark.redis` (fake redis object, no live server) |
| `tests/unit/test_prompt_registration_unit.py` | `TWSEMCPServer/tests/unit/test_prompt_registration_unit.py` (82L) | `import bawan.prompts as prompts`; live-server fixture → `build_server()` + `await mcp.list_prompts()`; name-set assertion: the 9 template names ⊆ registered (server also exposes the 3 workflow prompts); `discover_prompt_modules()` count == 9 (workflows are outside the package); description/arguments-from-function tests port verbatim; tag assertions keep TWSE expected values — worker verifies against bawan SOURCE_TAGS and documents any delta in the report (do NOT silently edit expected tags) |
| `tests/unit/test_prompt_tool_references_unit.py` | `TWSEMCPServer/tests/unit/test_prompt_tool_references_unit.py` (64L) | `_CapturingMCP` does not exist in bawan → use a plain `FastMCP("test")` + `register_all_tools(mcp)` and take registered names from the returned `RegisteredTools.tags` keys; the "every named tool is registered" test gains an explicit `KNOWN_GAP` constant = the 13 names from R1, asserting `missing ⊆ KNOWN_GAP` (documented deviation; test fails loudly if the gap list goes stale in EITHER direction) |
| `tests/unit/test_platform_prompts.py` | `maverick-mcp/tests/server/test_prompts.py` (54L) | module → `bawan.platform.prompts`; tests port verbatim (monkeypatch `_backtesting_extra_available` pattern kept) |

## Tasks

- **Task A (storage)**: `bawan/platform/serde.py`, `bawan/platform/cache.py`, pyproject deps +
  redis marker, `tests/unit/test_serde.py`, `test_cache.py`, `test_cache_redis_expiry.py`.
  Gate: scoped pytest (3 files) → full gate → `lint-imports` 0 broken → ruff scoped to new files
  (fix introduced, tolerate inherited). Commit.
- **Task B (prompts)**: `bawan/prompts/` (registry + 9 templates), `bawan/platform/prompts.py`,
  `server.py` wiring (R4), 3 test files (R6), probe per R4. Gate: scoped pytest → full gate →
  `lint-imports` → ruff scoped. Commit.
- Sequential: A lands before B (B's wiring imports nothing from A, but one worktree — no
  parallel writers).

Follow-up (ledger, NOT this phase): port the 13 missing TWSE tools (P2 gap, R1).