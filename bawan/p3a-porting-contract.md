# P3a backtest porting contract

Binding rules for every P3a task. Plan of record: `bawan/p3a-impl-map.md` (read it first).
Reference root: `/mnt/md0/raid0_home/sensei/works/stock/maverick-mcp/`.
Target root: `/mnt/md0/raid0_home/sensei/works/stock/bawan-mcp/`.

## §1 — Import adaptations (the ONLY permitted source edits)

Global, applies to every ported file:

1. `from maverick.backtesting` / `import maverick.backtesting` → `from bawan.backtest` /
   `import bawan.backtest`. Also `maverick.platform.<mod>` / `maverick.market_data.<mod>`
   module references → the equivalent `bawan.platform.<mod>` where that module EXISTS in
   bawan (verified: `bawan.platform.http`, `bawan.platform.llm` after the Task-A prerequisite
   port below, `bawan.platform.config`, `bawan.platform.registry`).
2. Runtime module-path STRINGS that are code references — `monkeypatch.setattr` / `mock.patch`
   targets, `importlib.import_module` arguments, subprocess module specs — follow rule 1's
   renames (e.g. `"maverick.platform.llm.get_llm"` → `"bawan.platform.llm.get_llm"` in
   `test_parser.py`; `"maverick.backtesting.tools._backtesting_extra_available"` →
   `"bawan.backtest.tools._backtesting_extra_available"`).
3. User-facing text stays VERBATIM (see §3): log messages, error strings, docstring prose,
   comments — including any `"maverick.backtesting"` / `"backtesting.tools: ..."` mention inside
   them. Docstrings that describe maverick's own layout keep the original text.
4. `tests/backtesting/...` references (conftest paths, `test_layers.py` subprocess command,
   `test_init.py` import probes) → `tests/backtest/...` / `bawan.backtest`.

File-specific:

| Reference file | Line(s) | Adaptation |
|---|---|---|
| `service.py` | :74 | `from maverick.market_data.service import MarketDataService` → move under `if TYPE_CHECKING:` as `from bawan.technical.price_adapter import PriceHistorySource`; `__init__` annotation `market_data: MarketDataService` → `market_data: "PriceHistorySource"` (param name `market_data` UNCHANGED). All method bodies verbatim. |
| `service.py` | `__init__` | needs `from __future__ import annotations` if not already present (maverick service.py may lack it — check; adding it is a §1 adaptation, note in header comment) |
| `tools.py` | :35 | `from fastmcp import FastMCP` → drop; add `if TYPE_CHECKING: from bawan.platform.registry import ToolRegistrar` and `from __future__ import annotations`; `def register(mcp: FastMCP)` → `def register(mcp: "ToolRegistrar")`. `_READ_ONLY_TOOLS`, `configure`, all 8 tool fns verbatim. |
| `tools_ml.py` | — | no fastmcp import; only `tools_support` imports → pure rename. Verbatim. |
| `tools_support.py` | — | pure rename; keep the TYPE_CHECKING `BacktestingService` import (→ `bawan.backtest.service`). Verbatim otherwise. |
| `__init__.py` | deferred | **NOT ported in Tasks A–E** (ruling B1, Task-A worker recon). Ship `bawan/backtest/` as a namespace package (no `__init__.py`) for A–E: imports still work, and registry discovery skips dirs without `__init__.py`, so the full gate stays green A–E. Task F ports the 210-line lazy root (rename only) and appends `register_tools` (§4). |
| `maverick/platform/llm.py` (179) | Task A prerequisite | → `bawan/platform/llm.py`. Same fidelity rules. Only internal dep is `from maverick.platform.config import _clean_env` → `bawan.platform.config` (exists, config.py:9); langchain imports are already lazy (TYPE_CHECKING + function-level `langchain_anthropic`/`langchain_openai` with helpful errors) → no new hard deps. Spec node for the §2 header: `bawan.p3.backtest-strategy` (it is the parser's LLM seam); record the prerequisite in the ledger. |
| `strategies/parser.py` | lazy llm import | `from maverick.platform.llm import get_llm` → `from bawan.platform.llm import get_llm` (function-level lazy import; the existing try/except ImportError → parse_simple degradation is verbatim). |
| tests `conftest.py` | :29, :37, :41 | **Justified deviation (B2):** drop `from maverick.market_data.config import reset_market_data_settings` and its two calls in the autouse fixture (before/after yield). bawan has NO `market_data` settings singleton and never will — the seam is `PriceHistorySource` (R4/R6). Everything else in conftest.py verbatim (incl. `reset_breakers` from `bawan.platform.http` — exists, http.py:151). Note the deletion in the §2 header comment. |
| tests `test_parser.py` | :120, :135, :234 | monkeypatch targets `"maverick.platform.llm.get_llm"` → `"bawan.platform.llm.get_llm"` (rule 2). Test bodies otherwise verbatim; the 3 `importorskip("langchain_core")` tests skip exactly as in a maverick base install. |
| `strategies/ml/feature_engineering.py` | :23 | `from maverick.technical import indicators` → `from bawan.technical import frame_indicators as indicators` (P2d R2: maverick's `technical.indicators` is the pandas module ported to bawan as `frame_indicators`; bawan's own `technical.indicators` is the TWSE list-based API — the ALIAS keeps every `indicators.*` call site verbatim. Docstring/comment mentions of `maverick.technical.indicators` stay verbatim per rule 3). Cross-domain import is LEGAL under the reference's own contracts (maverick pyproject "backtesting core never imports domains" forbids only market_data/screening/portfolio). |
| tests dir | — | Port `maverick-mcp/tests/backtesting/__init__.py` (EMPTY file) as `bawan-mcp/tests/backtest/__init__.py` in whichever task first needs relative imports (Task D needs it: `from .conftest import MockStrategy/SilentStrategy/_make_ohlcv`). Empty file, no §2 header. |
| tests `test_ml_ensemble.py` | :24 | `from maverick.backtesting.service_support import TemplateStrategy` → `from bawan.backtest.service_support import TemplateStrategy`. **Task-order dependency:** D cannot start until C has landed `service_support.py` (C→D serial; B→C can parallel only after B's engine lands since test_analysis.py imports `run_backtest`). |
| tests | all | `from maverick.backtesting...` → `from bawan.backtest...`; `maverick.server`/`maverick.platform` references inside tests → `bawan.platform.registry` where the reference constructs a tool registrar (match how `test_tools.py`/`test_tools_availability.py` do it — mirror the reference's own FastMCP usage: if the reference test builds `FastMCP("test")` and passes it directly, KEEP that; FastMCP itself satisfies the registrar protocol. Only port-level type annotations change, not test wiring). |

Anything else that differs between reference and port must be justified in the header comment
(but see the ruff ruling in the impl map: ruff is advisory, not a gate; verbatim-reference
violations are tolerated and ledger-noted).
AND appended to the ledger row. No silent edits.

## §2 — Header rule

Every ported file keeps the reference module docstring verbatim, then adds immediately below:

```python
# P3a port: verbatim from maverick-mcp/maverick/backtesting/<relpath> (spec node <id>).
# Import adaptations per bawan/p3a-porting-contract.md §1; all other lines identical.
```

(spec node ids: `bawan.p3.backtest-engine`, `bawan.p3.backtest-tools`, `bawan.p3.backtest-strategy`,
`bawan.p3.backtest-service`, `bawan.p3.backtest-optimization`, `bawan.p3.backtest-analysis` —
pick the closest; `bawan.p3.backtest-strategy` for strategies/*, engine for engine/signals.)

## §3 — Fidelity

- Non-import diff vs reference must be EMPTY except §1 adaptations and the §2 header.
- Log strings, error messages, warnings keep reference text verbatim — including
  `"backtesting.tools: configure(service) was not called"` and the
  `"[backtesting]' extra is not installed"` warning. Tests pin these strings.
- The `astype(np.float32)` / `astype(bool)` casts before `vbt.Portfolio.from_signals`
  (engine.py:326-328, :412, :429-430; `astype(int)` vote sums in signals.py:389, :391) are a
  compatibility boundary (impl-map R1) — never strip.
- Type annotation modernization beyond §1 is forbidden (no `X | None` rewrites, no reordering).
- Line-length: ruff line-length=100. If a verbatim line exceeds 100 chars ONLY because of the
  rename (longer module path), wrap per ruff and note it; otherwise reference lines already fit.

## §4 — Wiring (Task F only)

Task F first ports `bawan/backtest/__init__.py` (210-line lazy root, rename only), then appends:

```python
def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """Registry discovery entry point (bawan convention; maverick wires this in
    server/assembly.py:82-86 — guard, configure, register)."""
    from bawan.backtest.tools_support import backtesting_extra_available
    from bawan.backtest import tools

    if backtesting_extra_available():
        from bawan.platform.api_client import TWSEAPIClient
        from bawan.technical.price_adapter import PriceHistoryAdapter
        from bawan.backtest.service import BacktestingService

        tools.configure(
            BacktestingService(
                market_data=PriceHistoryAdapter(client or TWSEAPIClient.get_instance()),
            )
        )
    tools.register(registrar)  # never raises: warns + registers zero tools when extra missing
```

`ToolRegistrar`/`TWSEAPIClient` type names resolve via the reference `__init__.py`'s existing
TYPE_CHECKING block (add `ToolRegistrar` from `bawan.platform.registry` there if absent).
This mirrors `bawan/technical/__init__.py:18-26` (client defaults to
`TWSEAPIClient.get_instance()`, api_client.py:73).

Task F also:
- appends the three import-linter contracts (impl-map R6) to `bawan-mcp/pyproject.toml`
  `[tool.importlinter.contracts]`;
- updates any server-level test pinning tool count 110 → 122 (grep tests for `110`);
- runs the FULL gate: `uv run pytest tests/unit tests/contract tests/backtest -q` +
  `uv run lint-imports` — all green.
- Ruff ruling (Task A, orchestrator): `uv run ruff check bawan tests` is NOT a repo gate — the
  tree carries ~1308 pre-existing violations (bawan `[tool.ruff]` sets line-length/target only,
  no lint select; ruff 0.17.1 expanded defaults flag UP045/UP006/UP035/I001/PIE790… across
  sources/, chips/, platform/). Per task: run `uv run ruff check <ported files>` as ADVISORY;
  fix only violations INTRODUCED by the port; violations inherited from verbatim reference lines
  are tolerated (fidelity §3 outranks lint) and noted in the task report/ledger.
  Task A precedent: 3× PIE790 `pass`-after-docstring kept verbatim at
  bawan/backtest/strategies/base.py:39,45,51.

## §5 — Test policy

- Port each reference test file verbatim under the §1 rename into `bawan-mcp/tests/backtest/`
  (same filenames). `conftest.py` ports with Task A (shared fixtures).
- `pytest.mark.timeout(300)` in `test_analysis.py`: keep; `pytest-timeout>=2.4.0` is added to
  the dev extra in Task A (impl-map R9).
- No pytest-xdist, no `--timeout` CLI flag (bawan addopts unchanged: `-m "not integration"`).
- async tests rely on `asyncio_mode = "auto"` (already set in bawan pyproject).
- Tasks A–E gate: `uv run pytest tests/backtest -q -k "<own files>"` (or run the whole
  tests/backtest dir — earlier waves' tests must still pass) + `uv run lint-imports`.
  The full gate (`tests/unit tests/contract tests/backtest`) is also green A–E — the
  namespace package is invisible to discovery — so running it as a regression sanity check is
  allowed, just not required until Task F (see impl-map "Task waves" gating policy).
- `test_layers.py` runs `uv run lint-imports` in a subprocess and asserts rc==0 — it lands in
  Task F together with the contracts, so it passes there.

## §6 — Trace (reference → target, task wave)

Sources `maverick/backtesting/*` → `bawan/backtest/*` (all R2 rename):

| Reference (LOC) | Target | Task |
|---|---|---|
| `__init__.py` (210) | `bawan/backtest/__init__.py` (+§4) | F only (B1: deferred; namespace package A–E) |
| `maverick/platform/llm.py` (179) | `bawan/platform/llm.py` | A (prerequisite) |
| `types.py` (451) | `bawan/backtest/types.py` | A |
| `config.py` (52) | `bawan/backtest/config.py` | A |
| `strategies/__init__.py` (1) | `bawan/backtest/strategies/__init__.py` | A |
| `strategies/base.py` (77) | `bawan/backtest/strategies/base.py` | A |
| `strategies/parser.py` (336) | `bawan/backtest/strategies/parser.py` | A |
| `strategies/templates.py` (362) | `bawan/backtest/strategies/templates.py` | A |
| `engine.py` (484) | `bawan/backtest/engine.py` | B |
| `strategies/signals.py` (399) | `bawan/backtest/strategies/signals.py` | B |
| `analysis.py` (471) | `bawan/backtest/analysis.py` | C |
| `optimization.py` (155) | `bawan/backtest/optimization.py` | C |
| `service_support.py` (207) | `bawan/backtest/service_support.py` | C |
| `service_walk_forward.py` (126) | `bawan/backtest/service_walk_forward.py` | C |
| `strategies/ml/__init__.py` (44) | `bawan/backtest/strategies/ml/__init__.py` | D |
| `strategies/ml/adaptive.py` (276) | `bawan/backtest/strategies/ml/adaptive.py` | D |
| `strategies/ml/ensemble.py` (422) | `bawan/backtest/strategies/ml/ensemble.py` | D |
| `strategies/ml/ensemble_voting.py` (129) | `bawan/backtest/strategies/ml/ensemble_voting.py` | D |
| `strategies/ml/feature_engineering.py` (422) | `bawan/backtest/strategies/ml/feature_engineering.py` | D |
| `strategies/ml/hybrid_adaptive.py` (89) | `bawan/backtest/strategies/ml/hybrid_adaptive.py` | D |
| `strategies/ml/ml_predictor.py` (232) | `bawan/backtest/strategies/ml/ml_predictor.py` | D |
| `strategies/ml/online_features.py` (163) | `bawan/backtest/strategies/ml/online_features.py` | D |
| `strategies/ml/online_learning.py` (362) | `bawan/backtest/strategies/ml/online_learning.py` | D |
| `strategies/ml/regime_aware.py` (354) | `bawan/backtest/strategies/ml/regime_aware.py` | D |
| `strategies/ml/regime_detector.py` (462) | `bawan/backtest/strategies/ml/regime_detector.py` | D |
| `strategies/ml/regime_features.py` (178) | `bawan/backtest/strategies/ml/regime_features.py` | D |
| `service.py` (408) | `bawan/backtest/service.py` | E |
| `service_ml.py` (425) | `bawan/backtest/service_ml.py` | E |
| `tools.py` (302) | `bawan/backtest/tools.py` | F |
| `tools_support.py` (96) | `bawan/backtest/tools_support.py` | F |
| `tools_ml.py` (134) | `bawan/backtest/tools_ml.py` | F |

Tests `maverick-mcp/tests/backtesting/*` → `bawan-mcp/tests/backtest/*` (same names):

| Reference (LOC) | Task |
|---|---|
| `conftest.py` (122) | A |
| `test_types.py` (573) | A |
| `test_config.py` (54) | A |
| `test_parser.py` (239) | A |
| `test_templates.py` (243) | B (B4: imports `engine.run_backtest` + `signals.generate_signals`; GOLDEN_RUNS pins numeric results → Wave-B material) |
| `test_engine.py` (416) | B |
| `test_analysis.py` (273) | C |
| `test_optimization.py` (104) | C |
| `test_ml_adaptive.py` (169) | D |
| `test_ml_ensemble.py` (277) | D |
| `test_ml_feature_engineering.py` (246) | D |
| `test_ml_regime_aware.py` (297) | D |
| `test_service.py` (736) | E |
| `test_tools.py` (872) | F |
| `test_tools_support.py` (120) | F |
| `test_tools_availability.py` (36) | F |
| `test_init.py` (286) | F |
| `test_layers.py` (12) | F |
| `__init__.py` (0) | — (not ported; bawan tests dirs carry no `__init__.py`) |

Not ported: maverick backtesting prompts/evals (impl-map R7); `maverick/server/assembly.py`
backtesting block (replaced by §4 wiring).