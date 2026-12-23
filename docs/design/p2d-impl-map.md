# P2d Implementation Map — technical (技術分析) domain

Date: 2026-12-13 · Status: plan of record for Task A/B/C dispatch
Predecessors: `bawan/p2c-impl-map.md` (shape template), `bawan/p2c-porting-contract.md`,
`../../../docs/design/2026-12-13-bawan-p2b-derivatives-plan.md`
Inputs: store `.wagui/stores/bawan` (223 nodes; 7 technical nodes, all `confirmed`),
`bawan/p2-node-map.md:340-360`, design `../../../docs/design/2026-12-12-bawan-spec-design.md` §114 (技術分析 = twsemcp＋maverick（D）),
roadmap `../../../docs/design/2026-12-12-bawan-implementation-design.md:80-91` (P2d technical(7) — NEXT after P2c).
Companion contract: `bawan/p2d-porting-contract.md` (binding; every worker reads it first).

**P2d is the first phase spanning BOTH reference repos**: 5 nodes cite `maverick-mcp/maverick/technical/*`
(pandas-native layer) + 2 nodes cite `TWSEMCPServer/` (pure-python list-based layer). The spec design
merges them into one bawan domain: 指標（含 ADX/ATR）＋解讀分析.

## Scope

Port the **technical** domain: 7 confirmed spec nodes (`bawan.technical.*`), reference ≈ 1,693 scoped
lines = 7 maverick/TWSE modules + glue. Baseline gate: `cd bawan-mcp && uv run pytest tests/unit tests/contract`
→ **1141 passed** (P2c close).

Node inventory (7, all `confirmed` / `event` / origin `explicit` / confidence 0.85):

| Node | Reference src | Target file | Disposition |
|---|---|---|---|
| `bawan.technical.types` (supporting, no node — cited under analysis/service/tool-surface) | `maverick-mcp/maverick/technical/types.py` (74L) | `bawan/technical/types.py` | **port verbatim** (Task A) |
| `bawan.technical.config` | `maverick-mcp/maverick/technical/config.py:47-54` | `bawan/technical/config.py` (+ new `bawan/platform/config.py` helpers, R4) | **port** (Task A) |
| `bawan.technical.indicators` | `TWSEMCPServer/utils/indicators.py:15-101` | `bawan/technical/indicators.py` (R2 rename) | **port verbatim** (Task A) |
| `bawan.technical.indicators-ext` | `maverick-mcp/maverick/technical/indicators.py:23-198` | `bawan/technical/frame_indicators.py` (R2 rename) | **port verbatim** (Task A) |
| `bawan.technical.analysis` | `maverick-mcp/maverick/technical/analysis.py:76-454` | `bawan/technical/analysis.py` | **port verbatim** (Task B) |
| `bawan.technical.service` | `maverick-mcp/maverick/technical/service.py:202-364` | `bawan/technical/service.py` (+ new `price_adapter.py`, R5/R6) | **port + adapter** (Task B) |
| `bawan.technical.price-tools` | `TWSEMCPServer/tools/analytics/price_tools.py:110-251` | `bawan/technical/price_tools.py` | **port** (Task C) |
| `bawan.technical.tool-surface` | `maverick-mcp/maverick/technical/tools.py:14-125` | `bawan/technical/ta_tools.py` (R2 rename) | **port + registrar adapt** (Task C) |

6 MCP tool functions total: TWSE side `get_adjusted_price_history`, `get_technical_indicators`
(price_tools); maverick side `technical_get_rsi_analysis`, `technical_get_macd_analysis`,
`technical_get_support_resistance`, `technical_get_full_technical_analysis` (ta_tools).
Expected server tool count after P2c: 104 → **110**.

## Rulings (orchestrator, this plan — recorded in ledger at commit)

- **R1 pandas dependency (USER-VISIBLE — flagged at plan review)**: add `pandas>=2.3` to
  `bawan-mcp/pyproject.toml` dependencies (numpy comes transitively; system python has pandas 2.3.3 /
  numpy 2.3.5). Rationale: `frame_indicators` (198L), `analysis` (454L) and `service` (364L) are
  pandas-native; the project principle is faithful port (fidelity = non-import diff EMPTY), and a
  pure-python reimplementation would be a rewrite with no spec basis and high numeric-drift risk.
  Golden fixtures (`indicator_goldens.json`) were recorded under maverick's pandas stack — the
  installed pandas/numpy versions get recorded in the ledger; if goldens mismatch, re-record with
  `maverick-mcp/scripts/record_indicator_fixtures.py` and note it.
- **R2 renames (collision avoidance, documented in each module docstring)**:
  - `TWSEMCPServer/utils/indicators.py` → `bawan/technical/indicators.py` (list-based; keeps reference basename).
  - `maverick-mcp/maverick/technical/indicators.py` → `bawan/technical/frame_indicators.py` (pandas-based;
    reference basename would collide).
  - `maverick-mcp/maverick/technical/tools.py` → `bawan/technical/ta_tools.py` (domain-root `tools.py`
    is ambiguous; TWSE side already claims `price_tools.py`).
- **R3 flat layout**: `bawan/technical/` = `__init__.py` + 8 modules (types, config, indicators,
  frame_indicators, analysis, service, price_adapter, price_tools, ta_tools — 9 files + init). No
  subdirs; registry discovers top-level packages only; basenames unique within domain.
- **R4 `bawan/platform/config.py` (new, minimal)**: port `_clean_env`, `_env_int`, `_env_float`
  verbatim from `maverick-mcp/maverick/platform/config.py:1-42` (the three helpers `technical/config.py`
  imports). Nothing else from maverick platform config (no DB/CI/redis helpers — out of scope).
- **R5 `PriceHistorySource` Protocol + `PriceHistoryAdapter` (new glue — the ONE architectural
  addition; no spec node cites it, documented as adaptation)**: maverick `TechnicalService` consumes
  `market_data.get_price_history(symbol, start, end) -> pd.DataFrame` (adjusted bars, DatetimeIndex,
  Close/High/Low/Volume). bawan's full `MarketDataService` is P3a scope (roadmap: 資料適配層
  service.fetch-frame 接點). `bawan/technical/price_adapter.py` provides
  `class PriceHistorySource(Protocol)` with `async def get_price_history(self, symbol: str, start: date,
  end: date) -> pd.DataFrame`, and `class PriceHistoryAdapter` implementing it over
  `bawan.market_data.services.price_series` (`fetch_daily_bars` → `fetch_exright_events` →
  `adjust_bars`; adjusted Close/High/Low/Open/Volume; DatetimeIndex from bar dates; month span via
  `months_back(span_months, end)`; sync HTTP wrapped in `asyncio.to_thread`; bars filtered to
  [start, end]). TW-only symbols (4-digit TWSE/OTC codes); market detected from `fetch_daily_bars`
  return. Known equivalence risk (documented, not blocking): maverick reference uses yfinance
  auto-adjusted US-style bars; bawan adapter uses TWSE 還原權息 — same semantics (backward-adjusted),
  different data source, per domain design.
- **R6 service annotation adaptation**: reference `service.py` imports `MarketDataService` for typing
  only; bawan `service.py` annotates the constructor parameter `market_data: "PriceHistorySource"`
  (TYPE_CHECKING import from `.price_adapter`) and **keeps the parameter/attribute name
  `self.market_data`** so every method body stays byte-verbatim. All logic
  (`_MIN_HISTORY_CALENDAR_DAYS=400`, `_prepare_frame`, `_require`,
  `_levels`, `_run`, `_prepared_frame`, 8 getters, `FullTechnicalAnalysis` assembly) ports verbatim.
- **R7 tool-surface port (revised after registry recon)**: `ToolRegistrar.tool(name_or_fn=None,
  **kwargs)` (registry.py:145) forwards kwargs to FastMCP exactly like `FastMCP.tool`, so BOTH
  reference registration shapes port **verbatim**: `price_tools`' decorator kwargs and
  `ta_tools.register`'s `mcp.tool(name=fn.__name__, annotations=_READ_ONLY_ANNOTATIONS)(fn)`.
  Only the type annotation changes (`FastMCP` → `ToolRegistrar` under TYPE_CHECKING). Module-global
  `_service` + `configure(service)` + `_require_service()` + `_READ_ONLY_ANNOTATIONS` stay verbatim.
  Note: registry defaults `tags=SOURCE_TAGS[module_path]`, so the `bawan.technical` entry must exist
  before any technical tool registers (Task A, R9).
- **R8 test adaptation policy**: adapted ports of `maverick-mcp/tests/technical/*` (2,266 lines:
  test_analysis 736, test_service 366, test_tools 345, test_types 296, test_indicators 280,
  test_init 129, test_config 75, conftest 27, test_layers 12) with imports repointed to
  `bawan.technical.*` and the MarketDataService fake replaced by a `PriceHistorySource` fake.
  Golden fixtures copied to `bawan-mcp/tests/fixtures/indicator_goldens.json` (shape: frames
  `random_walk`/`constant`, each `{input, tail: 200, expected: {sma_10, sma_50, ema_21, rsi_14,
  atr_14, macd_12_26_9, bbands_20_2.0, stoch_14_3_3, adx_14}}`; assert NaN positions + tail window,
  pattern `maverick-mcp/tests/technical/test_indicators.py:42-60`). TWSE list-based `indicators.py`
  gets hardcoded expected vectors recorded once from the reference module (comment cites
  `TWSEMCPServer/utils/indicators.py` lines). All tests offline (no live API); `offline` marker
  discipline per pyproject.
- **R9 staged package creation**: Task A creates `bawan/technical/__init__.py` with a real
  `register_tools(registrar, client=None)` that registers NOTHING yet (docstring: tool modules land
  in Task C) — `discover_tool_modules` (registry.py:181-200) fail-fasts on domains without
  `register_tools`, and Task A must not break `build_server`-level tests. Task C completes the
  wiring (adapter + service construction + `configure` + both tool registrations) and the
  `SOURCE_TAGS["bawan.technical"]` entry lands in Task A (harmless pre-wiring).
  Before Task C wiring: grep tests for pinned tool counts (P2c probe measured 104).

## Tasks (sequential — import chain A → B → C)

### Task A — foundation + pure indicator layer (worker 1)

Files: `bawan-mcp/pyproject.toml` (R1), `bawan-mcp/bawan/platform/config.py` (new, R4),
`bawan-mcp/bawan/technical/{__init__,types,config,indicators,frame_indicators}.py` (R2/R3/R9),
`bawan-mcp/bawan/platform/registry.py` (SOURCE_TAGS entry `frozenset({"twse"})`),
`bawan-mcp/tests/fixtures/indicator_goldens.json` (copy), tests (R8):
`tests/unit/test_technical_types.py`, `tests/unit/test_technical_config.py`,
`tests/unit/test_technical_indicators_list.py`, `tests/contract/test_technical_frame_indicators.py`.
Steps: pyproject + `uv sync` first (record pandas/numpy versions) → port platform/config helpers →
types → config → indicators (list) → frame_indicators (pandas) → golden copy → tests → gate.
Gate: `uv run pytest tests/unit tests/contract -k technical` green; full gate ≥ 1141 passed, 0 failed.
Commit: `P2d Task A: technical foundation — types/config/indicators (list+pandas) + pandas dep (R1/R2/R4)`.

### Task B — analysis + service + adapter (worker 2, after A)

Files: `bawan-mcp/bawan/technical/{analysis,service,price_adapter}.py` (R5/R6),
tests (R8): `tests/contract/test_technical_analysis.py`, `tests/contract/test_technical_service.py`,
`tests/contract/test_technical_adapter.py`, `tests/contract/test_technical_layers.py`
(maverick test_layers.py: analysis imports config+types ONLY — lint-imports port).
Gate: `-k technical` green; full gate green. Commit:
`P2d Task B: technical analysis + service + price adapter (R5/R6)`.

### Task C — tool surface + wiring + close (inline orchestrator, after B)

Files: `bawan-mcp/bawan/technical/{price_tools,ta_tools,__init__}.py` (R7/R9), wiring probe,
ledger rows (A/B/C), verification-report addendum (`../../../docs/design/2026-12-12-bawan-p2a-verification-report.md`
is P2a's; P2d addendum goes in a new `../../../docs/design/2026-12-13-bawan-p2d-verification-report.md` per phase
convention — check P2c's report location at dispatch).
Steps: port price_tools → port ta_tools (registrar adapt) → complete `__init__.py` wiring
(construct `PriceHistoryAdapter(client or TWSEAPIClient.get_instance())` → `TechnicalService(adapter)`
→ `ta_tools.configure(service)` → register both tool modules) → probe `build_server()` (expect 110
tools; the 6 technical names present; tags `{"twse"}`) → full gate → per-module non-import diff vs
BOTH references (verdicts recorded) → ledger → report → final user report.
Commit: `P2d Task C: technical tool surface + wiring (R7/R9) — P2d complete 7/7 nodes`.

## Gate discipline (roadmap :100-106)

Green iff: full suite passes AND every behavior traces to a confirmed spec node AND fidelity diffs are
EMPTY except contract-listed adaptations. Otherwise phase reports **blocked** with reasons — never
silent scope cuts. Worker briefs must forbid compress/decompress/search_context tool calls and require
incremental file writes (P2c watchdog lesson: delegates die on 5-min no-output; keep emitting output).

## Risks

1. **pandas version drift vs goldens** — goldens recorded under maverick's stack; mitigation R1
   (record versions; re-record via `record_indicator_fixtures.py` if needed, note in ledger).
2. **Adapter adjusted-price equivalence** (R5 note) — documented, not blocking; P3a may replace the
   adapter with the real MarketDataService behind the same Protocol.
3. **400-day window = ~20 monthly API calls per service invocation** — no caching in P2d (P3a owns
   caching); acceptable for phase scope, noted in report.
4. **Module-global `_service` in ta_tools** — unconfigured tools raise RuntimeError; wiring must
   `configure()` BEFORE `register()`; probe verifies.
5. **Task A staged `__init__`** (R9) — if any test asserts exact tool count, Task A/C must update it
   (grep before wiring).
