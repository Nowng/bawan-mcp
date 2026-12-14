# P3c impl-map — 選股篩選（screening）：估值 + 動能雙 API

Companion to `p3c-porting-contract.md` (§1 import tables, §2 header rule, §4 wiring, §5 tests).
Reference sources:

- **Value API** ← `TWSEMCPServer/tools/analytics/screening.py` (253L, 2 tools) — spec node `bawan.screening.value-screener`
- **Momentum API** ← `maverick-mcp/maverick/screening/` package (8 files) — spec nodes `bawan.screening.{data,screens,service,tools,momentum-api}`
- Design decision: `bawan/2026-12-12-bawan-spec-design.md:36,83,115` — 選股兩套並行，**拆兩支獨立 API**（估值／動能）。Server 143 → **151 tools**.

## Rulings

### R1 — Two independent APIs, reference tool names kept verbatim

The spec-design ideal names (`bw_screen_value_*` / `bw_screen_momentum_*`) are contract-doc
labels; the fidelity rule keeps **reference tool names**: value API = `get_stock_screener`,
`get_industry_peers` (TWSE); momentum API = `screening_get_bullish/bearish/supply_demand/all/
by_criteria` + `screening_run_screens` (6 tools). The two-API decision is honored by the module
split (R2) and separate registration, not by renaming.

### R2 — Module layout

| bawan target | reference source | note |
|---|---|---|
| `bawan/screening/types.py` | `maverick/screening/types.py` | verbatim |
| `bawan/screening/config.py` | `maverick/screening/config.py` | verbatim + §1 |
| `bawan/screening/data.py` | `maverick/screening/data.py` | verbatim + §1 (own `METADATA`/`SCR_RESULTS` preserved) |
| `bawan/screening/screens.py` | `maverick/screening/screens.py` | verbatim + §1 (indicators→frame_indicators, P3b precedent) |
| `bawan/screening/service.py` | `maverick/screening/service.py` | verbatim + §1 (two seams, R5) |
| `bawan/screening/tools.py` | `maverick/screening/tools.py` | momentum tools, R7 |
| `bawan/screening/value_tools.py` | `TWSEMCPServer/tools/analytics/screening.py` | **renamed** (avoids `screening/screening.py`); `price_tools.py` precedent |
| `bawan/screening/__init__.py` | — (NOT a port) | lazy wiring, R8; maverick's eager 31L `__init__` is replaced per bawan convention |
| `bawan/market_data/universe.py` | `maverick/market_data/data.py:32-44,108-119` | seam extraction: `METADATA`/`MD_STOCKS` + `list_symbols` only (R4) |

No `bawan/screening/__init__.py` until the wiring task lands — Tasks A–C ship as a namespace
package (P3a B1 precedent; registry discovery skips dirs without `__init__.py`).

### R3 — Value API import adaptation (P2d precedent)

`TWSEMCPServer/tools/analytics/screening.py` imports verified against bawan:

- `utils` → split: `TWSEAPIClient`→`bawan.platform.api_client`; `Page`→`bawan.platform.pagination`; `format_list_response`→`bawan.platform.formatters`
- `toolkit` → split: `Offset`→`bawan.platform.params`; `handle_api_errors`→`bawan.platform.decorators`; `output_schema`+`structured_reply`→`bawan.platform.structured`
- `services.market_snapshot` → `bawan.market_data.services.market_snapshot` (all 7 imported names verified: `LISTED, OTC, StockSnapshot, data_date_label, industry_members, industry_of, market_snapshot`)
- FastMCP → `ToolRegistrar` under TYPE_CHECKING; `register_tools(mcp: "ToolRegistrar", client: Optional[TWSEAPIClient] = None)`, `client or TWSEAPIClient.get_instance()` inside (P2d chips pattern).
- `@mcp.tool(output_schema=..., name=...)` kwargs form: `ToolRegistrar.tool` forwards kwargs to FastMCP — verified P2d; worker re-checks `handle_api_errors`/`output_schema` decorator stacking on the registrar path.

### R4 — `list_symbols` seam: `bawan/market_data/universe.py`

Only consumer of `list_symbols` outside market_data is `screening/service.py:109`
(`_default_universe`). bawan has no `MarketDataService` cache DB (`md_stocks` never created).
Ruling: extract `MD_STOCKS` Table + `list_symbols` **verbatim** from `maverick/market_data/
data.py:32-44,108-119` into `bawan/market_data/universe.py` with a seam header (§2). The full
270L data.py (dialect inserts, `PRICE_COLUMNS`, `HistoryState`) is NOT ported — no consumer.
Behavior in bawan matches maverick-on-fresh-db exactly: `_default_universe` against a missing
table raises inside the tool's `except Exception` → honest error payload. `ScreeningService.
__init__` already accepts `universe_fn: Callable[[], list[str]] | None` for wiring-time
injection — zero code change either way.

### R5 — Momentum service seams (P3a precedent)

`maverick/screening/service.py`:
- `from maverick.market_data.data import list_symbols` → `from bawan.market_data.universe import list_symbols` (R4)
- `MarketDataService` → `PriceHistorySource` from `bawan.technical.price_adapter` under TYPE_CHECKING; param name `market_data` kept (annotation swapped) — identical ruling to `bawan/backtest/service.py:79,90`. The only usage is `service.py:200` `await self._market_data.get_price_history(...)`; `PriceHistorySource.get_price_history(self, symbol, start, end) -> pd.DataFrame` (price_adapter.py:49) matches.

### R6 — import-linter contracts (mirror P3a/P3b)

Add to `pyproject.toml [tool.importlinter]`:
- `"Bawan screening layers are forward-only"` (layers): tools > service > data|screens > config > types
- `"Bawan screening core never imports other domains"` (forbidden): sources `bawan.screening.{types,config,data,screens}` forbidden `bawan.{market_data.s,technical,backtest,portfolio}` **except** `screens` legitimately reads `bawan.technical.frame_indicators` — so the forbidden contract covers `{types,config,data}` only (screens excluded, documented).
`tests/screening/test_layers.py` ports maverick's 12L runner (subprocess `lint-imports`, asserts "0 broken").

### R7 — Momentum tools (R7 = standing registrar rule)

`maverick/screening/tools.py`: `configure(service)`/`register(mcp)` module pattern kept;
`mcp: "ToolRegistrar"` under TYPE_CHECKING; `mcp.tool(name=fn.__name__, annotations=...)`
kwargs forward unchanged. All 6 fns verbatim incl. error strings (`_require_service` raise,
`_EMPTY_UNIVERSE_ERROR`) and `_results_payload`.

### R8 — Wiring (Task D)

Mirror `bawan/backtest/__init__.py:219-236` (`register_tools(registrar, client=None)` with
lazy imports inside; configure-then-register). For screening:

```python
def register_tools(registrar, client=None):
    from bawan.platform.db import create_engine_from_settings  # verify exact factory name
    from bawan.platform.api_client import TWSEAPIClient
    from bawan.technical.price_adapter import PriceHistoryAdapter
    from bawan.screening.service import ScreeningService
    from bawan.screening import tools
    from bawan.screening import value_tools
    adapter = PriceHistoryAdapter(client or TWSEAPIClient.get_instance())
    tools.configure(ScreeningService(engine=..., market_data=adapter))
    tools.register(registrar)
    value_tools.register_tools(registrar, client=client)
```

`engine`: the same engine source `create_engine_from_settings` exposes (db.py) — Task D worker
verifies the exact call signature against maverick `server/assembly.py:63` (`ScreeningService(engine, market_data)`).
Registry: `SOURCE_TAGS["bawan.screening"]` already exists (`registry.py:59`, `{"twse","tpex"}`) — no registry change.

### R9 — Tests placement

`tests/screening/` (mirrors `tests/backtest/`, `tests/portfolio/`); full-suite gate (`pytest -q`, testpaths=["tests"], `addopts="-m 'not integration'"`, asyncio auto).

| bawan test | reference | adaptation |
|---|---|---|
| `tests/screening/test_types.py` | `maverick tests/screening/test_types.py` (106L) | §1 renames only |
| `tests/screening/test_config.py` | same (57L) | §1 renames only |
| `tests/screening/test_data.py` | same (413L) | §1 renames only |
| `tests/screening/test_screens.py` | same (314L) | §1 renames (indicators→frame_indicators) |
| `tests/screening/conftest.py` | same (26L) | §1 renames; keep fixtures verbatim |
| `tests/screening/test_service.py` | same (493L) | §1 + R5 seam stubs (FakeMarketDataService→PriceHistorySource-compatible) |
| `tests/screening/test_tools.py` | same (385L) | §1 + `ToolRegistrar(FastMCP("test"))` in register test (P2d precedent) |
| `tests/screening/test_layers.py` | same (12L) | verbatim (runs lint-imports) |
| `tests/screening/test_value_tools.py` | `TWSEMCPServer/tests/unit/test_screening_unit.py` (134L) | bawan offline fake-client pattern (see `tests/unit/test_market_snapshot.py`); `register_module_tools` helper→bawan equivalent or ToolRegistrar; offline marks kept |
| `tests/screening/__init__.py` | `maverick tests/screening/__init__.py` (0L) | touch empty file |
| **NOT ported** | `TWSEMCPServer/tests/contract/test_screening_api.py` (43L) | LIVE-network test (`fetch_or_skip`) — bawan suite is offline-only; TWSE market_snapshot live behavior covered by `tests/unit/test_market_snapshot.py`. Documented skip. |

### R10 — Golden pins

No golden-run pins in screening (maverick tests are behavior-level). `test_data.py` asserts
SQLAlchemy round-trips on sqlite — portable as-is. If `test_service.py` has any float
assertions on computed scores, they run through the same `frame_indicators` numerics already
gate-verified in P3b; expect green, investigate any drift before "fixing" anything.

## Wave plan (4 commits)

| Wave | Content | Gate |
|---|---|---|
| **A** | `types,config,data,screens` + `market_data/universe.py` + tests (types/config/data/screens + conftest) | scoped tests + ruff |
| **B** | `service.py` + `tests/screening/test_service.py` | scoped tests |
| **C** | `tools.py` + `value_tools.py` + `test_tools.py` + `test_value_tools.py` | scoped tests |
| **D** | `__init__.py` wiring + import-linter contracts + `test_layers.py` + probe 143→151 + full gate | full suite + lint-imports + server probe |

Fidelity rule (contract §2/§3): non-import diff vs reference EMPTY except documented §1–§3
adaptations. Header on every ported file.
