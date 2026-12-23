# P2d Porting Contract — technical (技術分析) domain

Companion: `bawan/p2d-impl-map.md` (plan of record; rulings R1–R9 live there — this contract is
binding for the port itself). Every worker reads BOTH before writing code. Reference wins on any
conflict.

Reference roots: `/mnt/md0/raid0_home/sensei/works/stock/maverick-mcp` (maverick side, 5 nodes) and
`/mnt/md0/raid0_home/sensei/works/stock/TWSEMCPServer` (TWSE side, 2 nodes).
Target root: `/mnt/md0/raid0_home/sensei/works/stock/bawan-mcp`.
Gate baseline: `cd bawan-mcp && uv run pytest tests/unit tests/contract` → **1141 passed, 0 failed**
(P2c close, commit 3960a89 + Task C 45e0135).

**Fidelity rule: the non-import diff of each ported module vs its reference file is EMPTY except the
adaptations listed in §1–§3.** A port whose diff shows unlisted changes is a contract violation —
stop and report, never "fix" the reference.

## 1. Import adaptations (exact, per reference file)

### maverick side (`maverick-mcp/maverick/technical/`)

| Reference file:line | Reference import | bawan target import |
|---|---|---|
| `types.py:3,5` | `from typing import Any, Literal` / `from pydantic import BaseModel` | **unchanged** — file ports 100% verbatim, zero adaptations |
| `config.py:3` | `from functools import lru_cache` | unchanged |
| `config.py:5` | `from pydantic import BaseModel, Field` | unchanged |
| `config.py:7` | `from maverick.platform.config import _env_float, _env_int` | `from ..platform.config import _env_float, _env_int` (new helper file, R4: port `_clean_env`, `_env_int`, `_env_float` verbatim from `maverick-mcp/maverick/platform/config.py:11-42`; do NOT port `_clean_bool`/`_env_str`/DB/redis/CI helpers) |
| `indicators.py:19,20` | `import numpy as np` / `import pandas as pd` | unchanged (pandas dep = R1) |
| `analysis.py:36,38` | `import math` / `import pandas as pd` | unchanged |
| `analysis.py:40` | `from maverick.technical.config import TechnicalSettings` | `from .config import TechnicalSettings` |
| `analysis.py:41` | `from maverick.technical.types import (...)` | `from .types import (` — name list unchanged |
| `service.py:33-37` | `asyncio`, `datetime.date/timedelta`, `typing.Any`, `pandas` | unchanged |
| `service.py:39` | `from maverick.market_data.service import MarketDataService` | **replace**: under `if TYPE_CHECKING:` → `from .price_adapter import PriceHistorySource` (R5/R6); constructor parameter **keeps name `market_data`**, annotation becomes `"PriceHistorySource"`, attribute stays `self.market_data` — method bodies byte-verbatim |
| `service.py:40` | `from maverick.technical import indicators` | `from . import frame_indicators as indicators` — **alias keeps every `indicators.*` call site byte-verbatim** (R2 collision rename) |
| `service.py:41` | `from maverick.technical.analysis import (...)` | `from .analysis import (` — name list unchanged |
| `service.py:51` | `from maverick.technical.config import TechnicalSettings, get_technical_settings` | `from .config import TechnicalSettings, get_technical_settings` |
| `service.py:52` | `from maverick.technical.types import (...)` | `from .types import (` — name list unchanged |
| `tools.py:3` | `from typing import Any` | unchanged |
| `tools.py:5` | `from fastmcp import FastMCP` | **remove**; add `if TYPE_CHECKING: from ..platform.registry import ToolRegistrar` and annotate `register(mcp: "ToolRegistrar")` — registration call ports **verbatim** (R7: `ToolRegistrar.tool` forwards `name=`/`annotations=` kwargs exactly like `FastMCP.tool`) |
| `tools.py:7` | `from maverick.technical.service import TechnicalService` | `from .service import TechnicalService` |

### TWSE side

| Reference file:line | Reference import | bawan target import |
|---|---|---|
| `TWSEMCPServer/utils/indicators.py:9,10` | `from math import sqrt` / `from typing import ...` | **unchanged** — file ports 100% verbatim, zero adaptations (target name `bawan/technical/indicators.py`, R2) |
| `TWSEMCPServer/tools/analytics/price_tools.py:8-11` | `dataclasses`, `datetime.date`, `typing`, `pydantic.Field` | unchanged |
| `price_tools.py:12` | `from fastmcp import FastMCP` | **remove**; `if TYPE_CHECKING: from ..platform.registry import ToolRegistrar` (annotation-only swap, R7) |
| `price_tools.py:13` | `from fastmcp.exceptions import ToolError` | unchanged |
| `price_tools.py:14` | `from fastmcp.tools import ToolResult` | unchanged (same source as `bawan/platform/structured.py:11`) |
| `price_tools.py:17` | `from utils import TWSEAPIClient` | `from ..platform.api_client import TWSEAPIClient` |
| `price_tools.py:18` | `from toolkit import handle_api_errors, output_schema, structured_reply` | `from ..platform.decorators import handle_api_errors` + `from ..platform.structured import output_schema, structured_reply` |
| `price_tools.py:19` | `from utils.date_helper import taipei_today` | `from ..platform.date_helper import taipei_today` |
| `price_tools.py:20` | `from utils.indicators import bollinger, kd, macd, rsi, sma` | `from .indicators import bollinger, kd, macd, rsi, sma` (port of TWSE utils/indicators.py, Task A) |
| `price_tools.py:21` | `from services.price_series import adjust_bars, fetch_daily_bars, fetch_exright_events, months_back` | `from ..market_data.services.price_series import adjust_bars, fetch_daily_bars, fetch_exright_events, months_back` (already ported in P2a) |

## 2. Module map + docstring header rule

Each ported module starts with a phase-note blockquote (only addition allowed to a verbatim port):

```python
# P2d port: verbatim from <reference path> (spec node <node-id>).
# Import adaptations per bawan/p2d-porting-contract.md §1; all other lines identical.
```

| Reference | Target | Task |
|---|---|---|
| `maverick-mcp/maverick/platform/config.py` (helpers only, R4) | `bawan-mcp/bawan/platform/config.py` (new) | A |
| `maverick-mcp/maverick/technical/types.py` (74L) | `bawan-mcp/bawan/technical/types.py` | A |
| `maverick-mcp/maverick/technical/config.py` (54L) | `bawan-mcp/bawan/technical/config.py` | A |
| `TWSEMCPServer/utils/indicators.py` (101L) | `bawan-mcp/bawan/technical/indicators.py` | A |
| `maverick-mcp/maverick/technical/indicators.py` (198L) | `bawan-mcp/bawan/technical/frame_indicators.py` (R2) | A |
| `maverick-mcp/maverick/technical/analysis.py` (454L) | `bawan-mcp/bawan/technical/analysis.py` | B |
| `maverick-mcp/maverick/technical/service.py` (364L) | `bawan-mcp/bawan/technical/service.py` | B |
| — (new glue, R5) | `bawan-mcp/bawan/technical/price_adapter.py` | B |
| `TWSEMCPServer/tools/analytics/price_tools.py` (252L, scoped 110-251) | `bawan-mcp/bawan/technical/price_tools.py` | C |
| `maverick-mcp/maverick/technical/tools.py` (125L) | `bawan-mcp/bawan/technical/ta_tools.py` (R2) | C |
| — (new glue) | `bawan-mcp/bawan/technical/__init__.py` (staged A → final C, R9) | A/C |

## 3. New glue — `price_adapter.py` (R5, spec-free by design; no node cites it)

```python
class PriceHistorySource(Protocol):
    async def get_price_history(self, symbol: str, start: date, end: date) -> pd.DataFrame: ...

class PriceHistoryAdapter:
    def __init__(self, client: "TWSEAPIClient") -> None: ...
    async def get_price_history(self, symbol: str, start: date, end: date) -> pd.DataFrame: ...
```

Semantics (binding): `months_back` span from `(end - start).days`; `fetch_daily_bars(client, code,
months)` per month + `fetch_exright_events` + `adjust_bars` (all via `asyncio.to_thread` — the
price_series functions are sync HTTP); bars filtered to `[start, end]`; frame columns
`Open/High/Low/Close/Volume` with `DatetimeIndex` from bar dates, one row per trading day; empty
frame when no bars. Market (TWSE/OTC) detected from `fetch_daily_bars` return. TW-only 4-digit
symbols; document the yfinance→TWSE adjusted-price equivalence caveat (impl-map Risks #2) in the
module docstring. P3a may replace the adapter with the real `MarketDataService` behind the same
Protocol — that is the point of the Protocol.

## 4. Wiring (`bawan/technical/__init__.py`)

**Task A (staged, R9)** — docstring + a real but empty `register_tools` so
`discover_tool_modules` (registry.py:181-200) and `build_server` keep working while tool modules
don't exist yet:

```python
def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """Register the technical tool group's MCP tools (tool modules land in P2d Task C)."""
    return None
```

**Task C (final)** — chips pattern (`bawan/chips/__init__.py`) + service construction before
registration (ta_tools uses module-global `_service`; `configure()` MUST run before `register()`):

```python
def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """Register the technical tool group's MCP tools."""
    from ..platform.api_client import TWSEAPIClient
    from . import price_tools, ta_tools
    from .price_adapter import PriceHistoryAdapter
    from .service import TechnicalService

    if client is None:
        client = TWSEAPIClient.get_instance()   # api_client.py:120
    ta_tools.configure(TechnicalService(PriceHistoryAdapter(client)))
    price_tools.register_tools(registrar, client)
    ta_tools.register(registrar)
```

`SOURCE_TAGS["bawan.technical"] = frozenset({"twse"})` in `bawan/platform/registry.py` — **Task A**
(registry reads it at registration time; entry must exist before Task C wires tools). Before Task C
wiring, grep tests for pinned tool counts (P2c probe: 104; P2d target: **110** = +6).

## 5. Test adaptation policy (R8)

Golden fixtures: copy `maverick-mcp/tests/technical/fixtures/indicator_goldens.json` →
`bawan-mcp/tests/fixtures/indicator_goldens.json` (bawan-mcp has no `tests/fixtures/` yet — create).
Resolve from tests: `Path(__file__).resolve().parent.parent / "fixtures" / "indicator_goldens.json"`
(pattern: reference `tests/technical/test_indicators.py:29`). Golden shape: frames `random_walk` +
`constant`, each `{input, tail: 200, expected: {sma_10, sma_50, ema_21, rsi_14, atr_14,
macd_12_26_9, bbands_20_2.0, stoch_14_3_3, adx_14}}` — recorded pandas-ta output; assert NaN
positions + tail window (pattern `test_indicators.py:42-60`). If goldens mismatch on the installed
pandas stack (R1), re-record via `maverick-mcp/scripts/record_indicator_fixtures.py` and note versions
in the ledger.

| Reference test (maverick-mcp/tests/technical/) | bawan target | Task |
|---|---|---|
| `test_types.py` (296L) | `tests/unit/test_technical_types.py` | A |
| `test_config.py` (75L) | `tests/unit/test_technical_config.py` | A |
| `test_indicators.py` (280L) | `tests/contract/test_technical_frame_indicators.py` | A |
| — (new: hardcoded vectors for TWSE list-based module) | `tests/unit/test_technical_indicators_list.py` | A |
| `test_analysis.py` (736L) | `tests/contract/test_technical_analysis.py` | B |
| `test_service.py` (366L) | `tests/contract/test_technical_service.py` | B |
| — (new: adapter unit tests, fake client monkeypatching `fetch_daily_bars`/`fetch_exright_events`) | `tests/contract/test_technical_adapter.py` | B |
| `test_layers.py` (12L) | `tests/contract/test_technical_layers.py` (analysis imports config+types ONLY) | B |
| `test_tools.py` (345L) | `tests/contract/test_technical_tools.py` | C |
| `test_init.py` (129L) | `tests/contract/test_technical_init.py` (adapted: bawan registrar + PriceHistorySource fake) | C |

Adaptation scope (allowed test diffs, nothing else): import repointing `maverick.technical.*` →
`bawan.technical.*` (`indicators` → `frame_indicators` where the reference imported the pandas
module), `MarketDataService` fake → `PriceHistorySource` fake (same DataFrame contract), golden
`FIXTURE_PATH` repointing, and pytest-fixture plumbing. Test bodies/assertions stay semantically
identical — they are the fidelity net.

Conftest: reference `tests/technical/conftest.py` (27L) resets `reset_breakers()`,
`reset_technical_settings()`, `reset_market_data_settings()` per test. bawan has no market_data
settings (P3a); create `tests/unit/conftest.py` + `tests/contract/conftest.py` if absent, each with
an autouse fixture calling `reset_technical_settings()` (and the circuit-breaker reset from
`bawan/platform/circuit_breaker.py` if it exposes one — check at implementation time). Autouse is
harmless to non-technical tests (cache resets only).

All tests offline (no live API); `offline` marker discipline per pyproject addopts
(`-m "not integration"`); ruff clean (`line-length = 100`, py312).

## 6. Spec-node trace table (7 nodes, all `confirmed`)

Store: `.wagui/stores/bawan` (root `/mnt/md0/raid0_home/sensei/works/stock/.wagui/stores/bawan`).

| Node id | Reference src | bawan target |
|---|---|---|
| `bawan.technical.config` | `maverick-mcp/maverick/technical/config.py:47-54` | `bawan/technical/config.py` |
| `bawan.technical.indicators` | `TWSEMCPServer/utils/indicators.py:15-101` | `bawan/technical/indicators.py` |
| `bawan.technical.indicators-ext` | `maverick-mcp/maverick/technical/indicators.py:23-198` | `bawan/technical/frame_indicators.py` |
| `bawan.technical.analysis` | `maverick-mcp/maverick/technical/analysis.py:76-454` | `bawan/technical/analysis.py` |
| `bawan.technical.service` | `maverick-mcp/maverick/technical/service.py:202-364` | `bawan/technical/service.py` |
| `bawan.technical.price-tools` | `TWSEMCPServer/tools/analytics/price_tools.py:110-251` | `bawan/technical/price_tools.py` |
| `bawan.technical.tool-surface` | `maverick-mcp/maverick/technical/tools.py:14-125` | `bawan/technical/ta_tools.py` |

`types.py` has no dedicated node — it is traced under `analysis`/`service`/`tool-surface` (the
models are those nodes' behavior carriers); `price_adapter.py` and the wiring are contract glue
(§3/§4), documented as such in the ledger, not spec-cited.

## 7. Worker discipline (binding for every dispatch)

1. **Forbidden tool calls: `compress`, `decompress`, `search_context`.** (P2c watchdog lesson.)
2. **Incremental writes**: write each module to disk immediately after porting it; never hold two
   files in context unwritten.
3. **Emit output continuously** — the 5-min no-output watchdog SIGTERMs silent runs even after the
   on-disk work is done. Print progress between steps.
4. Gate commands (exact): quick `cd bawan-mcp && uv run pytest tests/unit tests/contract -k
technical -q`; full `cd bawan-mcp && uv run pytest tests/unit tests/contract -q`. Full gate must
stay green (≥1141 baseline, 0 failed) before the task commit.
5. Task A first run includes `pandas` in `pyproject.toml` + `uv sync`; record
   `uv run python -c "import pandas, numpy; print(pandas.__version__, numpy.__version__)"` in the
   report.
6. Report format: files written · tests added (count/names) · quick-gate result · full-gate tail ·
   pandas/numpy versions (Task A) · every deviation from this contract with reason · anything left
   on disk uncommitted.
