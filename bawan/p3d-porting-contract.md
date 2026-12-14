# P3d porting contract — storage（serde + cache）＋ prompts（registry + 9 模板 + 3 workflow）

Rulings R1–R6 live in `p3d-impl-map.md`. This file is the operative rules table for workers.

## §0 Fidelity rule

Every ported file: **non-import diff vs reference file EMPTY**, except adaptations explicitly
listed in §1–§4. Any other deviation = stop and report, do not improvise.

## §1 Import adaptations

### Storage (`maverick/platform/{serde,cache}.py` → `bawan/platform/{serde,cache}.py`)

| reference import | bawan import | applies to |
|---|---|---|
| `from maverick.platform.config import CacheSettings, RedisSettings, get_platform_settings` | `from bawan.platform.config import ...` (verified: CacheSettings config.py:116, RedisSettings :101, get_platform_settings :154) | cache.py |
| `from maverick.platform.serde import ...` | `from bawan.platform.serde import ...` | cache.py |
| `from maverick.platform.telemetry import get_logger` | `from bawan.platform.telemetry import get_logger` (telemetry.py:105) | cache.py |
| `import redis.asyncio as redis_asyncio` (lazy, cache.py:328 inside `_build_redis_client`) | unchanged — stays lazy | cache.py |

No other adaptation. `serde.py` has zero maverick imports (standalone; io/json/zlib/datetime/
msgpack/pandas only) — byte-verbatim.

### Prompt registry (`TWSEMCPServer/prompts/__init__.py` → `bawan/prompts/__init__.py`)

| reference | bawan | applies to |
|---|---|---|
| `return [f"prompts.{info.name}" ...]` (discover_prompt_modules) | `return [f"bawan.prompts.{info.name}" ...]` — **only** change (impl-map R2a) | registry |

Everything else (TOOL_REFERENCE, prompt_of, prompt_tags, register_all_prompts, `__all__`) byte-
identical, including the `LookupError` fail-fast. The gap tolerance for bawan lives ONLY in
server wiring (§4), not here.

### Prompt templates (`TWSEMCPServer/prompts/<name>.py` → `bawan/prompts/<name>.py`)

Pure-text modules, zero imports. **Byte-verbatim**, all 9 files, names unchanged:
`dividend_investment_strategy_prompt.py, foreign_investment_analysis_prompt.py,
company_fundamental_healthcheck_prompt.py, market_hotspot_monitoring_prompt.py,
institutional_flow_prompt.py, investment_screening_prompt.py, pre_trade_risk_scan_prompt.py,
twse_stock_trend_prompt.py, taifex_derivatives_prompt.py`.

### Workflow prompts (`maverick/server/prompts.py` → `bawan/platform/prompts.py`)

| reference import | bawan import |
|---|---|
| `from maverick.backtesting.tools_support import backtesting_extra_available` | `from bawan.backtest.tools_support import backtesting_extra_available` (tools_support.py:44) |
| `from fastmcp import FastMCP` (TYPE_CHECKING) | `from fastmcp import FastMCP` (verify against reference usage; keep shape) |

Function bodies byte-identical. Placement is `platform/prompts.py` NOT the prompts package
(impl-map R2b — discovery would break).

## §2 Header rule

Every ported file starts (after docstring) with:

```python
# P3d port: verbatim from <reference path> (spec node <id>).
# Import adaptations per bawan/p3d-porting-contract.md §1; all other lines identical.
```

Reference paths: `maverick-mcp/maverick/platform/<f>.py`, `TWSEMCPServer/prompts/<f>.py`,
`maverick-mcp/maverick/server/prompts.py` (header notes placement adaptation per R2b).
`bawan/platform/server.py` wiring is NOT a port — no header; wiring rationale comment per §4.

## §3 Numeric/cast boundaries

- serde serialization cascade (msgpack+zlib for DataFrames → msgpack → JSON fallback) is exact —
  no tolerance, no reordering. `ensure_timezone_naive` behavior verbatim.
- cache key generation (`generate_cache_key`, `_MAX_KEY_LENGTH=250`, SHA-256 collapse) verbatim.
- Test tolerances ported verbatim — do not loosen.
- No numba/vectorbt casts in this phase.

## §4 Wiring (Task B only)

- `pyproject.toml` (Task A): add deps `msgpack>=1.2.1`, `redis[hiredis]>=8.0.1` (mirroring
  maverick-mcp/pyproject.toml:27-28); add marker `redis: marks tests that require Redis access`
  to `[tool.pytest.ini_options] markers` (maverick :147 precedent).
- `bawan/platform/server.py` `build_server()` — after `register_all_tools(mcp)`:
  1. Gap-tolerant template-prompt loop (impl-map R4, R1): `discover_prompt_modules()` →
     `importlib.import_module` → `prompt_tags(inspect.getsource(m), registered.tags)` in
     `try/except LookupError`; on LookupError: re-extract with `TOOL_REFERENCE.findall`, union
     tags of resolvable names from `registered.tags`, `logger.warning` sorted missing names;
     zero-resolvable → untagged. Then `mcp.prompt(prompt_of(module), tags=set(tags))`.
  2. Workflow prompts: `from bawan.platform.prompts import register as register_workflow_prompts;
     register_workflow_prompts(mcp)`. Order: tools → templates → workflows.
  3. The 13 known missing names (R1) are the EXPECTED LookupError set — the warning must fire for
     the 8 affected modules and NOT for `taifex_derivatives_prompt` (0 missing).
- `bawan/prompts/__init__.py` is a port (§1), but package `__init__` needs no lazy-wiring pattern
  (no domain services behind it).
- Probe (after Task B): `build_server()` → `list_tools()` count stays **151**; `list_prompts()`
  returns **12**: the 9 template names + `analyze_stock`, `review_portfolio`,
  `run_backtest_workflow` (extras gate verified True in dev env).

## §5 Test policy

- Placement `tests/unit/` (impl-map R6 table); 6 files: `test_serde.py`, `test_cache.py`,
  `test_cache_redis_expiry.py` (Task A); `test_prompt_registration_unit.py`,
  `test_prompt_tool_references_unit.py`, `test_platform_prompts.py` (Task B).
- Adaptations ONLY per impl-map R6 (import rewrites; `FastMCP("test")` instead of missing
  `_CapturingMCP`; `KNOWN_GAP` constant = the 13 R1 names, assert `missing ⊆ KNOWN_GAP` so the
  test fails loudly in either direction).
- Tag assertions keep TWSE expected values (taifex→`{"taifex"}`; institutional_flow→
  `{"twse","tpex","taifex","mops","tdcc"}`); if bawan SOURCE_TAGS produce a different union,
  DOCUMENT in the report — do NOT silently edit.
- `test_cache_redis_expiry.py` uses a fake redis object — no live server; keep `@pytest.mark.redis`.
- Every task's scoped tests must pass before commit; full gate before final commit.

## §6 Trace table (spec nodes → targets)

| spec node | target | task |
|---|---|---|
| `bawan.platform.serde` | `bawan/platform/serde.py` | A |
| `bawan.platform.cache` | `bawan/platform/cache.py` | A |
| `bawan.prompts.registry` (TWSE `prompts/__init__.py:33-70`) | `bawan/prompts/__init__.py` | B |
| `bawan.prompts.dividend-strategy` | `bawan/prompts/dividend_investment_strategy_prompt.py` | B |
| `bawan.prompts.foreign-investment-analysis` | `bawan/prompts/foreign_investment_analysis_prompt.py` | B |
| `bawan.prompts.fundamental-healthcheck` | `bawan/prompts/company_fundamental_healthcheck_prompt.py` | B |
| `bawan.prompts.hotspot-monitoring` | `bawan/prompts/market_hotspot_monitoring_prompt.py` | B |
| `bawan.prompts.institutional-flow` | `bawan/prompts/institutional_flow_prompt.py` | B |
| `bawan.prompts.investment-screening` | `bawan/prompts/investment_screening_prompt.py` | B |
| `bawan.prompts.pre-trade-risk-scan` | `bawan/prompts/pre_trade_risk_scan_prompt.py` | B |
| `bawan.prompts.stock-trend-analysis` | `bawan/prompts/twse_stock_trend_prompt.py` | B |
| `bawan.prompts.taifex-derivatives` | `bawan/prompts/taifex_derivatives_prompt.py` | B |
| `bawan.prompts.workflow-prompts` | `bawan/platform/prompts.py` | B |