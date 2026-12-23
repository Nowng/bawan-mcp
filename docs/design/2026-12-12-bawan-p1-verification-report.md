# bawan P1 (platform) — implementation verification report

**Date:** 2026-12-12 · **Plan:** `../../../docs/design/2026-12-12-bawan-p1-platform-plan.md` · **Ledger:** `../../../docs/design/2026-12-12-bawan-p1-platform-ledger.md`
**Repo:** `bawan-mcp/` (local git, no remote) · **Spec authority:** bawan spec store (223 confirmed nodes) + `../../../docs/design/2026-12-12-bawan-implementation-design.md`

## 1. Result: GATE GREEN — P1 complete

All four green-or-blocked conditions (design §7) hold:

| # | Condition | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | `uv run pytest tests/unit tests/contract -v` all green, no live API | ✅ | **56 passed** in 2.51s; offline harness (`block_network` autouse fixture) enforced throughout |
| 2 | Fidelity trace complete; every `bawan.platform.*` node has a task + test; `server-assembly` PARTIAL | ✅ | 20 P1 nodes → 12 tasks (matrix §3); server-assembly marked PARTIAL (skeleton) |
| 3 | No unresolved spec conflicts | ✅ | The three builder-check conflicts are P2/P3/P4 scope; none surfaced in P1 |
| 4 | One commit per task | ✅ | 12 commits, `6452197..cb91d11`, linear history |

## 2. Test results

```
uv run pytest tests/unit tests/contract -v   →  56 passed in 2.51s
```
- Unit: 42 tests · Contract: 14 tests (factory ×2, registry ×5, server-skeleton ×1, + scaffold/errors/date/pagination/formatters/circuit_breaker/deadline/http_transport/http/api_client/structured/response_limit/decorators/params/validation/app).
- Python 3.13.14, pytest 9.2.0, fastmcp 4.1.3, mcp SDK v2, pydantic 2.14.4.

## 3. Fidelity trace (20 P1 nodes → 12 tasks)

| Spec node (bawan.platform.*) | Task | Module | Test |
|---|---|---|---|
| `errors` (infrastructure) | 2 | `errors.py` | `test_errors.py` |
| `date-helper` | 2 | `date_helper.py` | `test_date_helper.py` |
| `pagination` | 2 | `pagination.py` | `test_pagination.py` |
| `formatters` | 2 | `formatters.py` | `test_formatters.py` |
| `circuit-breaker` | 3 | `circuit_breaker.py` | `test_circuit_breaker.py` |
| `deadline` | 4 | `deadline.py` | `test_deadline.py` |
| `http-resilience` (transport) | 5 | `http_transport.py` | `test_http_transport.py` |
| `http-resilience` (client) | 6 | `http.py` | `test_http.py` |
| `api-client` | 7 | `api_client.py` | `test_api_client.py` |
| `structured` | 8 | `structured.py` | `test_structured.py` |
| `response-limit` | 8 | `response_limit.py` | `test_response_limit.py` |
| `tool-decorators` | 8 | `decorators.py` | `test_decorators.py` |
| `params` | 9 | `params.py` | `test_params.py` |
| `validation` | 9 | `validation.py` | `test_validation.py` |
| `tool-factory` | 10 | `factory.py`, `types.py` | `test_factory.py` |
| `registry` / `source-visibility` | 11 | `registry.py` | `test_tool_registration.py` |
| `server-assembly` (PARTIAL) | 12 | `server.py`, `app.py` | `test_server_skeleton.py`, `test_app.py` |
| `symbol-namespace` (design) | 1 | id/module layout | `test_scaffold.py` |
| `module-architecture` (design) | 1 | id/module layout | `test_scaffold.py` |

**PARTIAL:** `server-assembly` — P1 delivers the skeleton (`build_server`, `/health`, `app.main`); P2+ adds instructions, `ArgumentErrorsInChinese` middleware, `response_limit`, `show_only_sources`, and the DI-root `TWSEAPIClient`.

## 4. Deviations from the plan (builder rulings — all recorded in the ledger)

1. **Constants co-location (Task 2):** the brief placed the 4 pagination display constants in `formatters.py` with `pagination` importing `MSG_OFFSET_OUT_OF_RANGE` from it — circular. Resolved by co-locating all 4 in `pagination.py` (lowest-level module); `formatters` imports `Page` + 3 constants from `pagination`. Honors brief intent (single source, no `constants.py`), cycle-free.
2. **`fastmcp` content coercion (Task 8):** `structured_reply` text assertion adjusted to `out.content[0].text == "ok"` (fastmcp 4.1.3 coerces string content to `[TextContent]`).
3. **`MSG_RESPONSE_TRUNCATED` (Task 8):** defined in `response_limit.py` rather than the reference's `utils/constants.py` (not ported in P1); verified byte-identical to the reference string.
4. **`types.py` (Task 10):** created `bawan/platform/types.py` (`TWSEDataItem`, `DataFormatter` Protocol) — faithful port of `TWSEMCPServer/utils/types.py`, needed by `factory`'s formatter/normalize signatures and for P2/P3 reuse.
5. **`SOURCE_TAGS` re-keying (Task 11):** keyed on bawan domain **Python** paths (`bawan.market_data`, …) because spec ids use `bawan.marketdata` (no underscore, id-regex) but Python packages use `bawan.market_data` (underscore) per design §5.2.
6. **`discover_tool_modules` adaptation (Task 11):** reference's flat `tools/` pkgutil scan adapted to scan `bawan/` for domain packages, excluding infrastructure (`platform`, `sources`, `server`, `prompts`, `evals`, `_meta`). P1 returns `[]` (no tool domains yet).
7. **`app.py` is bawan-original (Task 12):** the reference `TWSEMCPServer/server.py` assembles at module level with no argparse/dotenv/`build_server`; `app.py` follows the brief's full interface spec, porting only the `@custom_route` + `PlainTextResponse("ok")` `/health` pattern.
8. **Two `CircuitBreaker` classes (Tasks 3 & 6):** intentional, different provenance — site-keyed `circuit_breaker.CircuitBreaker` (TWSE-derived, used by `api_client`) and name-keyed `http.CircuitBreaker` (maverick-derived, for `request_resilient`, P2+ consumers). No import collision.

## 5. Gate verdict

**GREEN.** P1 platform layer is complete, fully tested offline, and faithful to the reference code with all deviations recorded. Ready to proceed to P2 (market_data + derivatives + chips + technical) once the user gives the go-ahead.