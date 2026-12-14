# P3a backtest implementation map

Purpose: port `maverick-mcp/maverick/backtesting/` (8039 LOC, 17 modules + 12 ML strategy
modules) plus `maverick-mcp/tests/backtesting/` (5075 LOC, 19 files) into `bawan-mcp` as the
`bawan.backtest` domain, wiring 12 new MCP tools (8 in `tools.py` + 4 in `tools_ml.py`; server
total 110 → 122 with the `[backtesting]` extra installed). Spec nodes: `bawan.p3.*` (see
reverse report). Companion
rules doc: `bawan/p3a-porting-contract.md` — that file is binding; this map is the plan of
record.

Reference tree: `/mnt/md0/raid0_home/sensei/works/stock/maverick-mcp/`
Target tree: `/mnt/md0/raid0_home/sensei/works/stock/bawan-mcp/`

## Rulings

### R1 — dependencies and availability (spike result: green, with a hard rule)

`bawan-mcp/pyproject.toml` already carries (uncommitted, lands with Task A):

```toml
backtesting = ["vectorbt>=1.1.0", "scikit-learn>=1.9.0"]
```

`uv sync --extra backtesting --extra dev` resolved on the current venv (Python 3.13.14):
vectorbt 1.2.2, scikit-learn 1.10.0, numba 0.68.1, scipy 1.18.1, pandas 3.1.2, numpy 2.5.5.
Record these in the ledger row (same policy as P2d recorded pandas 3.1.2/numpy 2.5.5).

Spike findings (keep these in mind when reading the ported code):

- Feeding naive `float64` `pd.Series` to `vbt.Portfolio.from_signals` fails under numba:
  `numba.core.errors.TypingError: non-precise type array(pyobject, 1d, C)` at
  `vectorbt/portfolio/nb.py:1937` in `no_adjust_tp_func_nb`.
- The maverick pattern works as-is: `close.astype(np.float32)`,
  `entries.astype(bool)`, `exits.astype(bool)` before `from_signals`
  (`engine.py:325` and `engine.py:427`). The casts are the compatibility boundary against
  pandas 3.x/numba 0.68 — **never strip, reorder, or "simplify" them** in the port.
- `vbt.MA.run(<float64 Series>, n)` works fine (no cast needed; signals.py ports verbatim).

The availability contract is ported verbatim (`tools_support.backtesting_extra_available()`
= `importlib.util.find_spec("vectorbt") is not None`; `tools.py` registers zero tools + logs a
warning when the extra is missing). No runtime code may import `vectorbt`/`sklearn` at module
scope except through the backtest core modules, which are only imported by tools after the
probe passes.

### R2 — module rename

`maverick.backtesting` → `bawan.backtest` everywhere (source imports and tests). No other
package renames. `strategies/ml/*` keeps its own subpackage shape.

### R3 — FastMCP → ToolRegistrar (R7 binding from P2d, applied again)

`tools.py`/`tools_ml.py`/`tools_support.py` type their `mcp` parameter as the string
annotation `"ToolRegistrar"` under `if TYPE_CHECKING:`, with `from __future__ import
annotations`; the `from fastmcp import FastMCP` import is dropped. Registration calls keep the
maverick shape `mcp.tool(name=fn.__name__, annotations=READ_ONLY_ANNOTATIONS)(fn)` — proven
compatible with `bawan/platform/registry.py:143` (`ToolRegistrar.tool` forwards name/kwargs to
FastMCP; tool-passed kwargs win). P2d precedent: `bawan/technical/ta_tools.py:125-128`.

### R4 — data seam

maverick `service.py:74` does `from maverick.market_data.service import MarketDataService`.
bawan replacement:

```python
if TYPE_CHECKING:
    from bawan.technical.price_adapter import PriceHistorySource
```

with `service.py`'s `__init__` parameter renamed in annotation only:
`def __init__(self, market_data: "PriceHistorySource", settings: ... = None)`.
`PriceHistorySource` (`bawan/technical/price_adapter.py:42`) declares
`async def get_price_history(self, symbol: str, start: date, end: date) -> pd.DataFrame` —
the same shape `MarketDataService` provides. `PriceHistoryAdapter` (`price_adapter.py:54`)
builds capitalized columns `Open/High/Low/Close/Volume`; engine `_validate_frame` accepts
`"Close"`, and `service._fetch_frame` lowercases via `frame.rename(columns=str.lower)` —
compatible by construction. No other module may import `bawan.technical` (core-domain
isolation, R6); only `service.py` (TYPE_CHECKING) and the Task-F wiring do.

### R5 — package `__init__.py` (lazy engine-root)

maverick `backtesting/__init__.py` (210 lines) mixes eager imports of the light modules
(`analysis`, `config`, `optimization`, `strategies.*`, `tools`, `tools_support`, `types` —
:39–:70) with a lazy `__getattr__` over the heavy ones. **Ruling B1 (Task-A recon): the file
is NOT ported until Task F.** Tasks A–E ship `bawan/backtest/` as a namespace package (no
`__init__.py`): `import bawan.backtest.types` works inside the regular `bawan` package
(verified empirically), and `discover_tool_modules` only scans dirs WITH `__init__.py`, so
the package is invisible to the registry and the full gate stays green through A–E. Task F
ports the lazy root (rename only) and appends `register_tools(registrar, client=None)` (contract §4).

### R6 — layer contracts (import-linter)

Mirror maverick's three backtesting contracts into `bawan-mcp/pyproject.toml`
(`[tool.importlinter.contracts]`), adapted to bawan module names:

1. `Bawan backtest layers are forward-only` — layers:
   `bawan.backtest.tools : bawan.backtest.tools_ml : bawan.backtest.tools_support >
   bawan.backtest.service : bawan.backtest.service_ml :
   bawan.backtest.service_walk_forward : bawan.backtest.service_support >
   bawan.backtest.engine | bawan.backtest.optimization | bawan.backtest.analysis |
   bawan.backtest.strategies > bawan.backtest.config > bawan.backtest.types`
   (mirrors maverick pyproject:250-257).
2. `Bawan backtest core never imports other domains` — independent modules:
   `bawan.backtest.{engine,optimization,analysis,config,types}` and
   `bawan.backtest.strategies[.*]`; forbidden: `bawan.market_data`, `bawan.screening`,
   `bawan.portfolio` ONLY — exact mirror of maverick's "The backtesting core never imports
   domains" contract (maverick pyproject, forbidden_modules = market_data/screening/portfolio).
   NOT extended to technical/chips/derivatives/research: the reference legitimately allows
   core→technical (`strategies/ml/feature_engineering.py:23` imports the pandas indicators;
   in bawan this maps to `bawan.technical.frame_indicators` per contract §1).
3. `Bawan backtest service and tools never import other domains` — independent modules:
   `bawan.backtest.{service,service_ml,service_walk_forward,service_support,tools,tools_ml,
   tools_support}`; forbidden: same list as contract 2. NOTE: `service.py`'s TYPE_CHECKING
   import of `bawan.technical.price_adapter` is NOT flagged because `bawan.technical` is not
   in the forbidden set — same policy as the reference (a service-layer seam into another
   domain stays legal). If `uv run lint-imports` flags anything at Task F, the fix is a
   documented §1/ledger deviation, NOT a widened forbidden list.

`test_layers.py` (ported to `tests/backtest/`) runs `uv run lint-imports` in a subprocess and
asserts returncode 0 + "0 broken" — keep verbatim under the R2 rename.

### R7 — prompts and evals excluded

maverick's backtesting prompts/evals are NOT ported (P3d covers prompts; evals out of
scope). Task F wires only tools.

### R8 — registry: zero edits

`bawan.platform.registry` is discovery-based (`discover_tool_modules()` scans
`bawan/<domain>/` dirs with `__init__.py`, skipping infrastructure packages);
`SOURCE_TAGS["bawan.backtest"] = frozenset({"twse","tpex"})` already exists
(`registry.py:60`). The package's `register_tools` (R5) is the only integration surface.
Registration order note: sorted discovery puts `bawan.backtest` before `bawan.chips`
(alphabetical) — tool-order changes are cosmetic; server tests that pin the full 122-tool
list must be updated in Task F.

### R9 — test infrastructure

- Tests land in `bawan-mcp/tests/backtest/` (new directory; `__init__.py` not needed —
  pytest rootdir handles it the same way `tests/contract` does).
- Full-gate command becomes `uv run pytest tests/unit tests/contract tests/backtest -q`.
- Add `pytest-timeout>=2.4.0` to the dev extra so `test_analysis.py`'s
  `pytest.mark.timeout(300)` marker keeps working verbatim (bawan's pytest has no
  `--timeout` CLI flag; the marker is inert-but-harmless without the plugin — the plugin
  keeps the port faithful).
- pytest-asyncio is already configured `asyncio_mode = "auto"` in bawan — maverick's async
  tests port unchanged.
- maverick's pytest-xdist is NOT added (bawan gate is single-process; numba JIT warm-up is
  acceptable).

## Task waves

Dependency facts (from the reference import graph): core modules (`types`, `config`) and
`strategies/{base,parser,templates}` are pure; `analysis`→types only; `engine`/`signals`→
vectorbt; `service_support`→engine+signals+templates+base+types (no ML);
`service_walk_forward`→engine+optimization+service_support; `service_ml`→service_support+
service_walk_forward+ml/*; `service`→analysis+engine+optimization+service_ml+service_support+
templates+types+price seam; `tools`→parser+tools_ml+tools_support; `tools_support`→nothing
runtime (probe only).

Gating policy: **Tasks A–E run scoped tests + lint-imports**
(`uv run pytest tests/backtest -q` for their own files, plus `uv run lint-imports`). With the
namespace-package ruling (B1) the full gate is also green A–E — running it is allowed as a
sanity check. Task F lands the `__init__.py` port + wiring + contract tests + full gate.

| Wave | Task | Modules (LOC) | Tests | Notes |
|------|------|---------------|-------|-------|
| A | foundation | `types.py` (451), `config.py` (52), `strategies/__init__.py` (1), `strategies/base.py` (77), `strategies/parser.py` (336), `strategies/templates.py` (362); `bawan/platform/llm.py` (179, prerequisite); NO `bawan/backtest/__init__.py` (B1) | `conftest.py` (122, B2 deviation), `test_types.py` (573), `test_config.py` (54), `test_parser.py` (239) | pure-python; also commits the pyproject `backtesting` extra + dev `pytest-timeout` |
| B | vectorbt core | `engine.py` (484), `strategies/signals.py` (399) | `test_engine.py` (416), `test_templates.py` (243, B4) | astype-cast boundary (R1); needs `uv sync --extra backtesting --extra dev` first |
| C | analysis + service support | `analysis.py` (471), `optimization.py` (155), `service_support.py` (207), `service_walk_forward.py` (126) | `test_analysis.py` (273), `test_optimization.py` (104) | timeout marker kept (R9) |
| D | ML cluster | `strategies/ml/` 12 files (2900) | `test_ml_adaptive.py` (169), `test_ml_ensemble.py` (277), `test_ml_feature_engineering.py` (246), `test_ml_regime_aware.py` (297) | sklearn import boundary: only under `strategies/ml/*` |
| E | service | `service.py` (408), `service_ml.py` (425) | `test_service.py` (736) | R4 seam lands here |
| F | tools + wiring | `tools.py` (302), `tools_support.py` (96), `tools_ml.py` (134); `__init__.py` += `register_tools`; pyproject import-linter contracts (R6) | `test_tools.py` (872), `test_tools_support.py` (120), `test_tools_availability.py` (36), `test_init.py` (286), `test_layers.py` (12) | full gate green; server probe 110→122; availability probe test both ways (extra present → 12 tools registered; `tools._backtesting_extra_available` monkeypatched False → 0) |

Waves A→B→(C ∥ D)→E→F. C and D are independent (C never imports ml; D never imports C).

## Trace

Per-module reference→target rows live in `bawan/p3a-porting-contract.md` §6. Ledger rows for
P3a Tasks A–F are appended to `bawan/2026-12-14-bawan-p3-ledger.md` (new ledger; mirror the
row style of `bawan/2026-12-12-bawan-p2-ledger.md`).