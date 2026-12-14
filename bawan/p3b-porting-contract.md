# P3b Porting Contract — Portfolio Domain (Wave A–D)

Companion to `bawan/p3b-impl-map.md` (R1–R9 rulings). Reference repo: `/mnt/md0/raid0_home/sensei/works/stock/maverick-mcp`.
Spec nodes (all `confirmed` in the wagui store): `bawan.portfolio.{types-free set: analysis, config, data, journal, ledger, risk, service, service-journal, service-risk, service-watchlist, tools, tools-journal, watchlist}`.

**Fidelity rule (P2d/P3a standard):** every ported file is verbatim from its reference file. The non-import diff vs reference must be **EMPTY** except for the adaptations listed in §1, §2, §3. No behavior edits, no docstring edits, no signature changes. Per-file fidelity diffs go in the worker's report.

---

## §0 Wave plan (from impl-map)

| Wave | Content | New tools | Server total |
|---|---|---|---|
| A | platform prereqs: `telemetry.py`, `db.py`, config cluster, pyproject deps + platform tests | 0 | 122 |
| B | portfolio core: types/config/ledger/watchlist/journal/analysis/risk/data + core tests | 0 | 122 |
| C | services: service/service_journal/service_risk/service_watchlist + `bawan/market_data/types.py` + `market_adapter.py` + service tests | 0 | 122 |
| D | tools.py/tools_journal.py/`__init__.py` + registrar `resource()` + layer contracts + tool tests | +21 (13 read-only loop + 8 individual; see D1) | **143** |

Gate after every wave: `uv run pytest tests/ -q` green, `uv run lint-imports` green, `uv run ruff check .` + `uv run ruff format --check .` clean. Commit after every wave.

---

## §1 Import adaptation tables (per wave)

### Task A — platform prerequisites

1. `maverick-mcp/maverick/platform/telemetry.py` (119L) → `bawan/platform/telemetry.py`
   - `from maverick.platform.config import TelemetrySettings` → `from bawan.platform.config import TelemetrySettings`. Everything else verbatim.
2. `maverick-mcp/maverick/platform/db.py` (460L) → `bawan/platform/db.py`
   - `:43` `from maverick.platform.config import DatabaseSettings` → `bawan.platform.config`.
   - `:44` `from maverick.platform.telemetry import ...` → `bawan.platform.telemetry`.
   - Everything else verbatim (including `create_engine_from_settings`, `ensure_schema`, `session_scope`, `read_only_session_scope` names/signatures).
3. `maverick-mcp/maverick/platform/config.py` `:8-161` → **append** to `bawan/platform/config.py` (currently 27L).
   - Port: `_TRUTHY` (:8), `_clean_bool` (:20-24), `_env_str` (:27-29), `_is_ci` (:44-45), `_resolve_database_url` (:48-58), `_resolve_pool_max_overflow` (:60-66), `DatabaseSettings` (:75-90), `RedisSettings` (:93-110), `CacheSettings` (:112-123), `HttpSettings` (:125-136), `TelemetrySettings` (:138-142), `PlatformSettings` (:145-151), `get_platform_settings` (:154-156), `reset_platform_settings` (:159-161).
   - **Skip** `_clean_env`/`_env_int`/`_env_float` definitions — already present verbatim in bawan (identical to maverick).
   - Add only the module-level imports the appended block needs (`os`, `functools.lru_cache` or whatever the reference uses — match the reference header, minus duplicate helpers).
   - **Deviation D1 (record in ledger):** `_resolve_database_url` default SQLite filename `maverick.db` → `bawan.db`.
4. `bawan-mcp/pyproject.toml` dependencies += `sqlalchemy[asyncio]>=2.0.50`, `aiosqlite>=0.22.1`.
   - **Deviation D2 (record in ledger; amended per orchestrator ruling R2):** `psycopg2-binary` is DEV-ONLY (dev extra) so the verbatim postgres-dialect tests in `tests/unit/test_db.py` pass; runtime deps stay driver-free — postgres drivers load by URL scheme when configured; `asyncpg` absent (R2).
5. Tests → `tests/unit/`:
   - `maverick-mcp/tests/platform/test_db.py` → `tests/unit/test_db.py`
   - `maverick-mcp/tests/platform/test_telemetry.py` → `tests/unit/test_telemetry.py`
   - Renames only per this table (`maverick.` → `bawan.`). Assertions verbatim.
   - Do NOT port `test_config.py`/`test_cache.py`/`test_http*.py`/`test_llm*.py`/`test_serde.py` (out of P3b scope).

### Task B — portfolio core

All intra-package renames `from maverick.portfolio.X import` → `from bawan.portfolio.X import`; cross-domain per rows below.

| Reference file | → Target | Adaptations |
|---|---|---|
| `maverick/portfolio/types.py` (266L) | `bawan/portfolio/types.py` | none |
| `maverick/portfolio/config.py` (74L) | `bawan/portfolio/config.py` | `:7` `from maverick.platform.config import _clean_env, _env_float, _env_int` → `bawan.platform.config` |
| `maverick/portfolio/ledger.py` (318L) | `bawan/portfolio/ledger.py` | intra-package only |
| `maverick/portfolio/watchlist.py` (233L) | `bawan/portfolio/watchlist.py` | intra-package only |
| `maverick/portfolio/journal.py` (317L) | `bawan/portfolio/journal.py` | intra-package only (sqlalchemy `pg_insert`/`sqlite_insert` are external — unchanged) |
| `maverick/portfolio/data.py` (253L) | `bawan/portfolio/data.py` | intra-package only |
| `maverick/portfolio/analysis.py` (431L) | `bawan/portfolio/analysis.py` | `:40` `from maverick.market_data.service import MarketDataService` → **R3 seam**: `TYPE_CHECKING` import `PortfolioMarketDataSource` from `bawan.portfolio.market_adapter` + quoted annotations. `:44-45` `from maverick.technical.indicators import atr as compute_atr` / `rsi as compute_rsi` → `from bawan.technical.frame_indicators import atr as compute_atr, rsi as compute_rsi` (signatures verified identical: `atr(high, low, close, period=14)` frame_indicators:94, `rsi(close, period=14)` :47 — NOT the TWSE `bawan.technical.indicators` variants). |
| `maverick/portfolio/risk.py` (444L) | `bawan/portfolio/risk.py` | intra-package only |

**Forward-reference rule:** `bawan/portfolio/market_adapter.py` is created in **Task C**. Task B's `analysis.py` TYPE_CHECKING import points at it anyway — TYPE_CHECKING imports never resolve at runtime, so gates stay green. **Do NOT "fix" the missing module**; do NOT move market_adapter into Task B.

Tests → `tests/portfolio/` (+ empty `tests/portfolio/__init__.py`, port `tests/__init__.py` pattern from tests/backtest):
`test_types.py`, `test_config.py`, `test_ledger.py`, `test_watchlist.py`, `test_watchlist_missing_id.py`, `test_journal.py`, `test_analysis.py`, `test_risk.py`, `test_risk_validation.py`, `test_data.py` — renames only; assertions verbatim.

`maverick-mcp/tests/portfolio/conftest.py` → `tests/portfolio/conftest.py`:
- **Deviation D3 (record in ledger):** drop `reset_breakers` and `reset_market_data_settings` imports + their fixture calls (no bawan equivalents — same class as P3a B2). Keep `reset_portfolio_settings` and the verbatim postgres fixture (skips cleanly without `initdb`).
- Test files importing `maverick.market_data.types` (`Quote`/`Fundamentals`) → `bawan.market_data.types` (Task C adds them; Task B core tests must not need them — if a core test does, move that test to the Task C set, never edit its body beyond the rename).

### Task C — services + market-data seam

| Reference file | → Target | Adaptations |
|---|---|---|
| `maverick/market_data/types.py` `:26-32, :69-99` | **NEW** `bawan/market_data/types.py` | Port exactly 5 pydantic classes: `Quote` (:26-32), `CompanyInfo` (:69-75), `MarketNumbers` (:77-83), `TradingStats` (:85-91), `Fundamentals` (:93-99). Verbatim; no other models from that file. |
| `maverick/portfolio/service.py` (467L) | `bawan/portfolio/service.py` | `:31` `MarketDataService` import → **R3**: TYPE_CHECKING `PortfolioMarketDataSource` from `bawan.portfolio.market_adapter` + quoted annotations. `:32-34` `maverick.platform.db`/`maverick.platform.telemetry` → `bawan.platform.*`. Intra-package renames. |
| `maverick/portfolio/service_journal.py` (339L) | `bawan/portfolio/service_journal.py` | `:39-40` platform renames only. |
| `maverick/portfolio/service_risk.py` (146L) | `bawan/portfolio/service_risk.py` | `:14` MarketDataService → TYPE_CHECKING protocol (R3). `:15` telemetry rename. `"SPY"` at `:104` stays **verbatim** (see Deviation D5). |
| `maverick/portfolio/service_watchlist.py` (210L) | `bawan/portfolio/service_watchlist.py` | `:19` → TYPE_CHECKING protocol (R3). `:20` db rename. telemetry rename. |
| **NEW glue** | `bawan/portfolio/market_adapter.py` | Per §1C — this is an adaptation file, NOT a verbatim port. Header per §2B. |

Tests → `tests/portfolio/`: `test_service.py`, `test_service_journal.py`, `test_service_concurrency.py` — renames only. `StubMarketData` (`test_service.py:69-130`) stays **verbatim** (structural Protocol match; if its annotation names `MarketDataService`, swap the annotation to `PortfolioMarketDataSource` — documented). Tests importing `maverick.market_data.types` → `bawan.market_data.types`.

Deferred from Task A (ruling R1): `maverick-mcp/tests/platform/test_db_memory.py` → `tests/unit/test_db_memory.py` (deferred from A — runtime imports `bawan.portfolio.{service,data}`; lands with those modules). Renames only; assertions verbatim.

### Task D — tool layer + wiring

| Reference file | → Target | Adaptations |
|---|---|---|
| `maverick/portfolio/tools.py` (446L) | `bawan/portfolio/tools.py` | P2d R7 pattern: drop FastMCP runtime import; `TYPE_CHECKING` import `ToolRegistrar` from `bawan.platform.registry`; `def register(registrar: "ToolRegistrar")`; `configure(service, journal_service=None)` unchanged; `mcp.tool(...)`/`mcp.resource(...)` call sites unchanged (ToolRegistrar forwards tools; `resource()` passthrough added per R4, §4). Intra-package + `bawan.platform.*` renames. |
| `maverick/portfolio/tools_journal.py` (206L) | `bawan/portfolio/tools_journal.py` | Same R7 pattern. |
| `maverick/portfolio/__init__.py` (45L) | `bawan/portfolio/__init__.py` | R5: eager re-export surface renames only; **append** `register_tools` per §4. |
| `bawan/platform/registry.py` | (edit) | R4: add `resource()` passthrough to `ToolRegistrar`. Minimal diff. |
| `bawan-mcp/pyproject.toml` | (edit) | R6: append the two contracts verbatim per §4. |

Tests → `tests/portfolio/`: `test_tools.py` (register via `ToolRegistrar(FastMCP("test"))`; Client/`list_tools` plumbing as in P3a `tests/backtest/test_tools.py`), `test_layers.py` (generic layer-contract walker — port verbatim if path-agnostic).

---

## §1C Seam — `bawan/portfolio/market_adapter.py` (NEW glue, R3)

The reference consumes exactly **3 MarketDataService methods**, **5 fields**:

| Call site (reference) | Method | Fields consumed |
|---|---|---|
| `service.py:250`, `service_watchlist.py:121` | `get_quote(ticker)` | `quote.price` only |
| `analysis.py:102`, `analysis.py:340`, `service_risk.py:104` | `get_price_history(ticker, start, end)` | frame: positional (`tail`/`iloc`), ascending most-recent-last, columns `Open/High/Low/Close/Volume` |
| `service_risk.py:35` | `get_fundamentals(ticker)` | `fundamentals.company.sector` only |

Module contents:

```python
class PortfolioMarketDataSource(Protocol):
    async def get_quote(self, symbol: str) -> Quote: ...
    async def get_price_history(self, symbol: str, start: date, end: date | None) -> pd.DataFrame: ...
    async def get_fundamentals(self, symbol: str) -> Fundamentals: ...

class PortfolioMarketData:
    """TWSE-backed seam: implements PortfolioMarketDataSource over TWSEAPIClient."""
    def __init__(self, client: "TWSEAPIClient") -> None: ...
```

Implementation rulings:
- `get_quote`: primary = `bawan.sources.mis.stock_info.realtime_quotes(client, [symbol])` (fields `z`=price, `y`=prev_close, `v`=volume 張→×1000 shares); fallback = latest `Bar.close` from `bawan.market_data.services.price_series.fetch_daily_bars` (change=0.0); both fail → raise (reference services catch and drop the symbol — `service.py:251-257` semantics preserved by the verbatim service port).
- `get_price_history`: mirror the pipeline of `bawan/technical/price_adapter.py` `PriceHistoryAdapter.get_price_history` (months_back window → `asyncio.to_thread(fetch_daily_bars)` → `fetch_exright_events` → `adjust_bars` → filter `start <= day <= end` → DataFrame with columns `Open/High/Low/Close/Volume`, `DatetimeIndex(bar.day)`, ascending). Resolve `end=None` → `date_helper.taipei_today()`; `start=None` → end − 365 days. **Implement the frame builder inline** (same shape as `price_adapter._frame_from_bars`) — no private cross-domain import.
- `get_fundamentals`: `Fundamentals(symbol=symbol, company=CompanyInfo(sector=industry_of(client, symbol)), rest None)` using `bawan.market_data.services.market_snapshot.industry_of` (`market_snapshot.py:128-136`).
  - **Deviation D4 (record in ledger):** bawan `industry_of` returns a **two-digit 產業別 code** where maverick persisted GICS free-text names. Code-as-sector flows through `risk.py` unchanged (its NULL→"Unknown" bucketing is string-agnostic).
- **Deviation D5 (record in ledger, NO code edit):** `service_risk.py:104` fetches `"SPY"` verbatim. `fetch_daily_bars` cannot resolve `SPY` → empty frame → the verbatim service code falls back to `risk_regime_default_fallback` (`"bull"`). Regime detection degrades gracefully on TWSE data; document, don't patch.
- Ticker note: reference `_normalize_ticker` (`service.py:96-105`, alnum ≤10) passes 4-digit TWSE codes unchanged — no edit.

---

## §2 Header rules

**§2A verbatim-ported files** — first line(s) of the module docstring (P3a docstring style, e.g. `bawan/backtest/engine.py`):

```python
"""...

Ports `maverick/portfolio/<file>.py` verbatim (spec node `bawan.portfolio.<node>`).
Import adaptations per `bawan/p3b-porting-contract.md` §1; all other lines identical.
"""
```

For files with **no dedicated spec node** (platform `db.py`/`telemetry.py`/config cluster, `market_data/types.py`), cite: `(P3b R1/R3 prerequisite — no dedicated spec node; motivated by bawan.portfolio.service / bawan.platform.server-assembly)`.

**§2B new glue** (`market_adapter.py`) — docstring stating glue status:

```python
"""TWSE-backed market-data seam for the portfolio domain (P3b R3 glue, contract §1C).

This is glue code, not a verbatim port: no spec node cites it (contract §1C/§6).
"""
```

## §3 Fidelity verification (every wave, in the worker report)

1. Per ported file: diff ported-vs-reference with the §1/§2 adaptations excluded; diff must be empty.
2. `uv run pytest tests/ -q` — full green (baseline after P3a: 1628 passed; Task A adds platform tests).
3. `uv run lint-imports` — all contracts green (Task D adds 2).
4. `uv run ruff check .` and `uv run ruff format --check .` — clean.
5. Report: file list with line counts, deviations applied (D1–D5 + any new, each one line), gate output tail, probe results.

## §4 Wiring (Task D)

`bawan/portfolio/__init__.py` appended entry (mirrors `maverick/server/assembly.py:53-77`; verify exact ctor signatures against the reference before writing):

```python
def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """P3b discovery entry — mirrors maverick assembly.py:53-77."""
    from bawan.platform.api_client import TWSEAPIClient
    from bawan.platform.config import get_platform_settings
    from bawan.platform.db import create_engine_from_settings
    from bawan.portfolio.market_adapter import PortfolioMarketData
    from bawan.portfolio.service import PortfolioService
    from bawan.portfolio.service_journal import JournalService
    from . import tools as portfolio_tools

    if client is None:
        client = TWSEAPIClient.get_instance()
    settings = get_platform_settings()
    engine = create_engine_from_settings(settings.database)
    market_data = PortfolioMarketData(client)
    portfolio = PortfolioService(engine, market_data)
    journal = JournalService(engine)
    portfolio_tools.configure(portfolio, journal_service=journal)
    portfolio_tools.register(registrar)
```

Do **not** invent `ensure_schema` calls — reference assembly has none (domain services own their schemas).

`ToolRegistrar` addition (R4) — in `bawan/platform/registry.py`:

```python
def resource(self, *args, **kwargs):  # R4 passthrough, mirrors FastMCP.resource
    return self._mcp.resource(*args, **kwargs)
```

(match the class's actual internal attribute name; keep the diff minimal).

`pyproject.toml` contracts (R6) — mirror of `maverick-mcp/pyproject.toml:225-236` with `bawan.portfolio.*`:

```toml
[[tool.importlinter.contracts]]
name = "Bawan portfolio layers are forward-only"
type = "layers"
layers = [
    "bawan.portfolio.tools : bawan.portfolio.tools_journal",
    "bawan.portfolio.service : bawan.portfolio.service_risk : bawan.portfolio.service_watchlist : bawan.portfolio.service_journal",
    "bawan.portfolio.analysis | bawan.portfolio.risk",
    "bawan.portfolio.data | bawan.portfolio.ledger | bawan.portfolio.watchlist | bawan.portfolio.journal",
    "bawan.portfolio.config",
    "bawan.portfolio.types",
]

[[tool.importlinter.contracts]]
name = "Bawan portfolio core never imports other domains"
type = "forbidden"
source_modules = [
    "bawan.portfolio.types",
    "bawan.portfolio.config",
    "bawan.portfolio.ledger",
    "bawan.portfolio.data",
    "bawan.portfolio.watchlist",
    "bawan.portfolio.journal",
]
forbidden_modules = [
    "bawan.market_data",
    "bawan.technical",
    "bawan.backtest",
    "bawan.chips",
    "bawan.derivatives",
]
```

`market_adapter` is deliberately **unlisted** in the layers contract (mirrors the reference; unlisted modules are unconstrained). `SOURCE_TAGS["bawan.portfolio"] = {"twse", "tpex"}` already exists (`registry.py:61`, R7) — zero registry tag edits.

**Probe (end of Task D):** `uv run python` — `register_all_tools(build_server())` → `len(await mcp.list_tools()) == 143` (122 + 21) and resource `portfolio://my-holdings` registered.

- **Ruling D1 (probe count):** the original "135 (122+13)" was an orchestrator miscount — 13 is the `_READ_ONLY_TOOLS` loop subset only. The reference `maverick/portfolio/tools.py:417` docstring reads "Register all twenty-one portfolio tools"; 13 loop + 8 individual = 21; the reference test `test_register_attaches_twenty_one_tools` passes. **143 stands.**
- **Ruling D6 (test-state isolation, deviation from verbatim):** the verbatim `test_tools.py` wires REAL services into module globals (`tools._service`, `tools_journal._journal_service`) with no autouse reset; the reference's own `tools.configure(None)` reset sits inside one early test. Maverick masks the leak via directory ordering (`tests/platform/` runs before `tests/portfolio/`); bawan's Task A mapping put the db test in `tests/unit/` (sorts AFTER `tests/portfolio/`), unmasks it: leaked engines keep `bawan/platform/db.py` `_schema_created` WeakKeyDictionary entries alive → `tests/unit/test_db.py::test_ensure_schema_memoization_does_not_leak_engines` `assert 2 == 1` fails. **Fix:** add an autouse fixture in `tests/portfolio/test_tools.py` (or `tests/portfolio/conftest.py` if it already has one from Task B's D3 — append there) that resets both module globals (`tools.configure(None)`, `tools_journal.configure(None)` if the signature allows, else direct attribute reset) after each test — teardown only, mirrors the reference's own reset mechanism, assertion bodies stay verbatim. Documented as deviation **D6** in the ledger.

## §5 Test policy

- Tests are **verbatim ports** with §1 renames only. Assertion bodies untouched.
- Stubs/fakes (`StubMarketData`, `FakeService`, …) port verbatim; their structure (not inheritance) satisfies the seam Protocol.
- `asyncio_mode = "auto"` already configured — async tests need no markers.
- Postgres-dependent fixtures skip cleanly without `initdb` (verbatim behavior).
- New files must not weaken coverage: if a reference test is skipped for a documented bawan absence (D3), note it in the report.

## §6 Trace table

| Spec node | Reference source | Target (bawan) | Wave |
|---|---|---|---|
| `bawan.portfolio.config` | `maverick/portfolio/config.py` | `bawan/portfolio/config.py` | B |
| `bawan.portfolio.ledger` | `maverick/portfolio/ledger.py` | `bawan/portfolio/ledger.py` | B |
| `bawan.portfolio.watchlist` | `maverick/portfolio/watchlist.py` | `bawan/portfolio/watchlist.py` | B |
| `bawan.portfolio.journal` | `maverick/portfolio/journal.py` | `bawan/portfolio/journal.py` | B |
| `bawan.portfolio.analysis` | `maverick/portfolio/analysis.py` | `bawan/portfolio/analysis.py` | B |
| `bawan.portfolio.risk` | `maverick/portfolio/risk.py` | `bawan/portfolio/risk.py` | B |
| `bawan.portfolio.data` | `maverick/portfolio/data.py` | `bawan/portfolio/data.py` | B |
| `bawan.portfolio.service` | `maverick/portfolio/service.py` | `bawan/portfolio/service.py` | C |
| `bawan.portfolio.service-journal` | `maverick/portfolio/service_journal.py` | `bawan/portfolio/service_journal.py` | C |
| `bawan.portfolio.service-risk` | `maverick/portfolio/service_risk.py` | `bawan/portfolio/service_risk.py` | C |
| `bawan.portfolio.service-watchlist` | `maverick/portfolio/service_watchlist.py` | `bawan/portfolio/service_watchlist.py` | C |
| `bawan.portfolio.tools` | `maverick/portfolio/tools.py` | `bawan/portfolio/tools.py` | D |
| `bawan.portfolio.tools-journal` | `maverick/portfolio/tools_journal.py` | `bawan/portfolio/tools_journal.py` | D |
| — (no node) | `maverick/platform/telemetry.py`, `db.py`, `config.py:8-161` | `bawan/platform/{telemetry,db}.py`, config append | A |
| — (no node) | `maverick/market_data/types.py:26-32,69-99` | `bawan/market_data/types.py` | C |
| — (no node, R3 glue) | — | `bawan/portfolio/market_adapter.py` | C |
| — (no node) | `maverick/portfolio/types.py`, `__init__.py` | `bawan/portfolio/{types,__init__}.py` | B / D |
