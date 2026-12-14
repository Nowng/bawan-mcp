# P3c porting contract — screening（估值 + 動能雙 API）

Rulings R1–R10 live in `p3c-impl-map.md`. This file is the operative rules table for workers.

## §0 Fidelity rule

Every ported file: **non-import diff vs reference file EMPTY**, except adaptations explicitly
listed in §1–§4. Any other deviation = stop and report, do not improvise.

## §1 Import adaptations

### Momentum API (`maverick/screening/*` → `bawan/screening/*`)

| reference import | bawan import | applies to |
|---|---|---|
| `from maverick.screening.X import ...` | `from bawan.screening.X import ...` | all (mechanical) |
| `from maverick.platform.config import _env_int` | `from bawan.platform.config import _env_int` | config.py |
| `from maverick.platform.db import ensure_schema, read_only_session_scope, session_scope` | `from bawan.platform.db import ...` (all three verified: db.py:302/:398/:423) | data.py, service.py |
| `from maverick.platform.telemetry import get_logger` | `from bawan.platform.telemetry import get_logger` (telemetry.py:105) | tools.py |
| `from maverick.technical.indicators import atr, macd, rsi, sma` | `from bawan.technical.frame_indicators import atr, macd, rsi, sma` (frame_indicators.py:94/:68/:47/:25) | screens.py |
| `from maverick.market_data.data import list_symbols` | `from bawan.market_data.universe import list_symbols` (R4 seam) | service.py |
| `MarketDataService` (type/param) | `PriceHistorySource` from `bawan.technical.price_adapter` under TYPE_CHECKING; param name `market_data` kept | service.py (R5; P3a precedent bawan/backtest/service.py:79,90) |
| `from fastmcp import FastMCP` (runtime) | remove; `ToolRegistrar` under TYPE_CHECKING | tools.py |

### Value API (`TWSEMCPServer/tools/analytics/screening.py` → `bawan/screening/value_tools.py`)

| reference import | bawan import |
|---|---|
| `from utils import Page, TWSEAPIClient, format_list_response` | `from bawan.platform.api_client import TWSEAPIClient` / `from bawan.platform.pagination import Page` / `from bawan.platform.formatters import format_list_response` |
| `from toolkit import Offset, handle_api_errors, output_schema, structured_reply` | `from bawan.platform.params import Offset` / `from bawan.platform.decorators import handle_api_errors` / `from bawan.platform.structured import output_schema, structured_reply` |
| `from services.market_snapshot import LISTED, OTC, StockSnapshot, data_date_label, industry_members, industry_of, market_snapshot` | `from bawan.market_data.services.market_snapshot import ...` (all 7 verified present) |
| `from fastmcp import FastMCP` | remove; `ToolRegistrar` TYPE_CHECKING; `register_tools(mcp: "ToolRegistrar", client: Optional[TWSEAPIClient] = None)` with `client or TWSEAPIClient.get_instance()` inside |

### Seam module `bawan/market_data/universe.py` (R4)

Verbatim extraction from `maverick/market_data/data.py`: `METADATA = MetaData()` (:32),
`MD_STOCKS` Table (:34-44), `list_symbols` (:108-119). SQLAlchemy imports adjusted to only
what these need (`Table, Column, Integer, String, DateTime, MetaData, select` — worker prunes
to actual usage). Nothing else from data.py is ported.

## §2 Header rule

Every ported file starts (after docstring) with:

```python
# P3c port: verbatim from <reference path> (spec node <id>).
# Import adaptations per bawan/p3c-porting-contract.md §1; all other lines identical.
```

Reference paths: `maverick-mcp/maverick/screening/<f>.py`,
`TWSEMCPServer/tools/analytics/screening.py`, `maverick-mcp/maverick/market_data/data.py`
(universe.py — header notes "seam extraction, R4"). For `__init__.py` (not a port):
header `# P3c wiring: bawan convention per p3c-impl-map.md R8 (mirrors bawan/backtest/__init__.py).`

## §3 Numeric/cast boundaries

None expected: screening has no numba/vectorbt. `screens.py` rubrics are pure pandas over
`frame_indicators` outputs already gate-verified (P3b). No casts to port. If a test compares
floats, use the reference tolerance verbatim — do not loosen.

## §4 Wiring (Task D only)

- `bawan/screening/__init__.py`: NEW file, lazy-wiring pattern per impl-map R8
  (mirror `bawan/backtest/__init__.py:219-236`). `configure` before `register`;
  `ScreeningService(engine, market_data=PriceHistoryAdapter(client or TWSEAPIClient.get_instance()))`.
  Verify engine factory call against `bawan/platform/db.py` (`create_engine_from_settings` or
  equivalent) and maverick `server/assembly.py:63` positional signature.
- `pyproject.toml`: add the two import-linter contracts (impl-map R6).
- `bawan/platform/registry.py`: NO change (SOURCE_TAGS["bawan.screening"] exists at :59).
- Probe: register_all_tools over a real server build → tool count 143 → **151**; the 8 new
  names exactly `{get_stock_screener, get_industry_peers, screening_get_bullish,
  screening_get_bearish, screening_get_supply_demand, screening_get_all,
  screening_get_by_criteria, screening_run_screens}`.

## §5 Test policy

- Placement `tests/screening/` (impl-map R9 table); port maverick's 8 test files + conftest;
  TWSE `test_screening_unit.py` → `test_value_tools.py` (bawan offline pattern);
  TWSE `test_screening_api.py` NOT ported (live network; documented skip).
- Register tests wrap `ToolRegistrar(FastMCP("test"))` (P2d precedent).
- `test_layers.py` runs `lint-imports` subprocess — only green after Task D adds contracts;
  land it in Task D.
- Every wave's scoped tests must pass before commit; full gate before final commit.

## §6 Trace table (spec nodes → targets)

| spec node | target | wave |
|---|---|---|
| `bawan.screening.data` (data.py:88-258) | `bawan/screening/data.py` | A |
| `bawan.screening.screens` (screens.py:66-300) | `bawan/screening/screens.py` | A |
| `bawan.screening.service` (service.py:117-291) | `bawan/screening/service.py` | B |
| `bawan.screening.tools` (tools.py:54-169) | `bawan/screening/tools.py` | C |
| `bawan.screening.value-screener` (screening.py:123-253) | `bawan/screening/value_tools.py` | C |
| `bawan.screening.value-api` (design) | value API = get_stock_screener/get_industry_peers | C |
| `bawan.screening.momentum-api` (design) | momentum API = 6 screening_* tools | C |
