# follow-up B — Integration gate (live drift tier) — IMPL MAP

Date: 2026-12-15  Upstream: `bawan/2026-12-15-bawan-integration-ksection-design.md` §1 (B),
`bawan/2026-12-15-bawan-final-closeout-report.md` §6 residual-B,
`bawan/2026-12-12-bawan-implementation-design.md:22,:76` (integration gate = "另一道門、可選").
Companion contract: `bawan-mcp/bawan/followup-ksection-porting-contract.md` is **C's**; B's contract is
`bawan-mcp/bawan/followup-integration-porting-contract.md` (this doc's sibling).

---

## 0. What B is (and is NOT)

bawan's source families and research providers are **already real live clients** — the canned layer exists
only under `tests/` (`tests/helpers.py:scripted_server`, a localhost server). What is **missing** is the
layer that hits the **real** upstream APIs and catches **field/endpoint drift** that canned tests cannot see.

- B adds **test infrastructure only**. It does **not** touch any client implementation, any tool, or the
  offline hermetic suite. (design §1.4 anti-goals.)
- B adds **NO wagui spec nodes**. It is quality infrastructure, not a business requirement; the business
  requirements are already the 237 confirmed nodes (+ C's 15). See contract §3.

## 1. Ground truth (verified this session)

| fact | evidence |
|---|---|
| ONE client class in the whole package | `bawan/platform/api_client.py:73 class TWSEAPIClient` (only `Client` besides `research/agents/state.py:80 SearchClient` Protocol) |
| singleton accessor exists | `bawan/platform/api_client.py:120 def get_instance(cls)` (`_instance` :83) |
| `fetch_json` exists | `bawan/platform/api_client.py:329 def fetch_json(...)` (also `fetch_data`:256, `fetch_company_data`:297, `fetch_latest_market_data`:318, `fetch_bytes`:359) |
| base url | `APIConfig.BASE_URL = "https://openapi.twse.com.tw/v1"` (`bawan/platform/api_client.py:50`); ctor `base_url: str = APIConfig.BASE_URL` (:87) |
| `block_network` fixture | `bawan-mcp/tests/conftest.py:15-26` — autouse, patches `requests.Session.request`, `_ALLOWED_HOSTS={"127.0.0.1","localhost","::1"}`, raises `AssertionError(f"blocked live network call to {url} in offline tests")`; ends `yield` |
| `pytest_configure` | `bawan-mcp/tests/conftest.py:8-11` — registers ONLY `offline` |
| markers declared | `pyproject.toml:53-56` → `offline`, `redis`. **`integration` NOT declared** |
| `integration` already referenced | `pyproject.toml:57 addopts = "-m 'not integration'"`; used at `tests/portfolio/test_service_concurrency.py:22 pytest.param("postgresql", marks=pytest.mark.integration)` → emits `PytestUnknownMarkWarning` (confirmed in `--collect-only`: 2747/2755 collected, 8 deselected) |
| existing test helper | `bawan-mcp/tests/helpers.py` — ONLY `scripted_server` (offline localhost). **No `fetch_or_skip`** |
| reference `fetch_or_skip` | `TWSEMCPServer/tests/helpers.py:83` (full taxonomy captured; see contract §7) |
| reference field-dep map | `TWSEMCPServer/tests/tool_field_dependencies.py` (starting map for the drift tier) |
| suite baseline | 2,745 passed / 0 failed (closeout A); collect 2,755, 8 deselected |

**Family hosts referenced in bawan** (non-test grep): `openapi.twse.com.tw`, `www.twse.com.tw`,
`mis.twse.com.tw`, `mops.twse.com.tw` + `mopsov.twse.com.tw`, `www.tpex.org.tw`,
`opendata.tdcc.com.tw` + `www.tdcc.com.tw`, `ws.ndc.gov.tw`, `cpx.cbc.gov.tw`, `www.sitca.org.tw`,
`openapi.taifex.com.tw` + `www.taifex.com.tw`, `api.finmindtrade.com`, `api.cnyes.com` (Anue/Cnyes),
`api.typesafe.ai`, `openrouter.ai`. → all 10 design families + FinMind + Anue are present in code; but
reached through **one** `TWSEAPIClient` (base_url-parametric) and/or **module-specific** fetch. The drift
tier must reach each family via **whatever path bawan actually uses** (worker discovers per family; design §4
delegates per-family field choice).

## 2. Rulings

- **IF-R1 — register `integration` marker.** Add `"integration: live upstream API test (opt-in; excluded by default)"`
  to `pyproject.toml` `[tool.pytest.ini_options] markers` list. Keep `addopts = "-m 'not integration'"` (:57) so the
  live tier is **excluded by default, opt-in via `pytest -m integration`**. This also **fixes the existing
  `PytestUnknownMarkWarning`** from `test_service_concurrency.py:22`. (design §1.3.1)
- **IF-R2 — scope `block_network` by marker.** Change the autouse fixture to take `request` and **yield without
  patching** for `integration`-marked tests; all other tests keep the hard block (offline suite stays hermetic).
  Exact hunk in contract §4. (design §1.3.2)
- **IF-R3 — port `fetch_or_skip` (+ its TAIFEX helpers) verbatim** from `TWSEMCPServer/tests/helpers.py:83` into a
  **new** `bawan-mcp/tests/integration/helpers.py` (keep the offline `tests/helpers.py` pure). The exception
  taxonomy (5xx→skip, ConnectionError→skip, ChunkedEncodingError→skip, JSONDecodeError empty-body→skip / TAIFEX-CSV→skip /
  else→raise) is **fidelity-critical — byte-identical**; only the client call adapts to bawan's
  `TWSEAPIClient.get_instance().fetch_json`. Port `_is_taifex_csv_fallback` + `TAIFEX_OPENAPI_HOST` too (TAIFEX is in
  scope); port `gateway_or_skip` only if a gateway-style test needs it. (design §1.3.3)
- **IF-R4 — drift tier = `tests/integration/` + `TOOL_REQUIRED_FIELDS` map.** A map of
  `endpoint → required fields the bawan parser chain consumes`; per-endpoint tests assert `required ⊆ live response`.
  Seed the map from reference `tool_field_dependencies.py` + bawan's parsers; **worker discovers each family's exact
  live-fetch path, endpoint, and required fields** during IF-B2/IF-B3 (design §4 delegates field choice). Coverage =
  the 10 families + FinMind + Anue (design §1.2 table).
- **IF-R5 — env gates.** FinMind live test gated on `FINMIND_API_TOKEN` (`skipif` env absent — Redis-gated precedent);
  Anue is public (no gate). **No secret is ever hard-coded**; logs redact. SearXNG is **out of B scope** (a search
  provider, not a source family; if added later, gate on `SEARXNG_BASE_URL`). (design §1.5)
- **IF-R6 — CMoney formally DROPPED.** Neither bawan nor either reference ever implemented CMoney; P4e replaced the TW
  news source with **MOPS major_news**. Record the decision in the ledger + design; **no CMoney drift test**. (design §1.4)
- **IF-R7 — `APIConfig` env override is OUT of B core.** It is a separate follow-up (design §1.4 anti-goal; would
  ripple across all families). The drift tier constructs clients with **explicit `base_url`** (public families need no
  env), so no `APIConfig` change is required to run B.

## 3. Family / endpoint coverage map (drift tier)

> `fetch path` = how bawan reaches this family live (worker confirms per family). `fields` = required-field set the
> test asserts (worker derives from reference map + bawan parser; illustrative endpoints below).

| # | family | illustrative live endpoint | fetch path (bawan) | auth | test file (IF-B*) |
|---|--------|---------------------------|--------------------|------|-------------------|
| 1 | TWSE openapi | `openapi.twse.com.tw/v1/exchangeReport/...` | `TWSEAPIClient.get_instance().fetch_json` | public | `test_twse_openapi.py` (IF-B2 first) |
| 2 | TWSE website | `www.twse.com.tw/exchangeReport/STOCK_DAY` | module fetch (worker locates) | public | `test_twse_site.py` (IF-B3) |
| 3 | TPEx | `www.tpex.org.tw` | module fetch | public | `test_tpex.py` (IF-B3) |
| 4 | MOPS | `mops.twse.com.tw/mops/api` + legacy `mopsov` | module fetch | public | `test_mops.py` (IF-B3) |
| 5 | MIS realtime | `mis.twse.com.tw/stock/api/getStockInfo.jsp` | module fetch | public | `test_mis.py` (IF-B3) |
| 6 | TDCC | `tdcc.netinfo` + opendata (`SYNCHRONIZER_TOKEN` cookie) | module fetch | public | `test_tdcc.py` (IF-B3) |
| 7 | NDC | `ws.ndc.gov.tw` (ZIP/CSV) | module fetch | public | `test_ndc.py` (IF-B3) |
| 8 | CBC | `cpx.cbc.gov.tw` (FX) | module fetch | public | `test_cbc.py` (IF-B3) |
| 9 | SITCA | `www.sitca.org.tw` ASP.NET postback | module fetch | public | `test_sitca.py` (IF-B3) |
| 10 | TAIFEX | `openapi.taifex.com.tw` CSV + openapi | `fetch_json` + `_is_taifex_csv_fallback` | public | `test_taifex.py` (IF-B3) |
| + | FinMind | `api.finmindtrade.com/api/v4` | research provider | **`FINMIND_API_TOKEN`** | `test_finmind.py` (IF-B4, env-gated) |
| + | Anue | `api.cnyes.com` (public JSON) | research provider | public | `test_anue.py` (IF-B4) |

## 4. Task split (aligned to design §1.7 B-1…B-5)

- **IF-B1** (=design B-1) — *foundation*: register `integration` marker (pyproject) + scope `block_network`
  (conftest hunk) + port `fetch_or_skip`/`_is_taifex_csv_fallback`/`TAIFEX_OPENAPI_HOST` into new
  `tests/integration/helpers.py` + **helper's own unit tests** (skip-vs-fail split via mocked responses: 5xx→skip,
  404→fail, ConnectionError→skip, empty-body JSON→skip, non-empty bad JSON→fail). Commit.
- **IF-B2** (=design B-2) — `tests/integration/` skeleton + `tests/integration/conftest.py` (integration-marker
  handling, env-gate fixtures) + **first family (TWSE openapi)** drift test green against live. Commit.
- **IF-B3** (=design B-3) — remaining family drift tests one by one (TWSE site / TPEx / MOPS / MIS / TDCC / NDC / CBC /
  SITCA / TAIFEX). Commit per family (or small batches). **Record any real field drift found** (valuable output).
- **IF-B4** (=design B-4) — FinMind (env-gated) + Anue provider live tests + write the **CMoney-excluded** decision
  into ledger/design. Commit.
- **IF-B5** (=design B-5) — close: run `pytest -m integration` once (record pass/skip/fail per family), run default
  suite (must stay green, integration deselected), ledger + store notes, contract §6 gate pass. Commit.

**Dependency:** IF-B1 → IF-B2 → IF-B3 → IF-B4 → IF-B5 (sequential; each builds on the prior). IF-B3's per-family
commits are independent of each other (parallelizable across families if desired).

## 5. Worker rules (binding)

1. **Must read first:** design §1; `bawan-mcp/tests/conftest.py`; `bawan-mcp/pyproject.toml` `[tool.pytest.ini_options]`;
   `bawan-mcp/tests/helpers.py`; `TWSEMCPServer/tests/helpers.py` (fetch_or_skip + _is_taifex_csv_fallback +
   gateway_or_skip); `TWSEMCPServer/tests/tool_field_dependencies.py`; `bawan/platform/api_client.py`
   (get_instance/fetch_json/BASE_URL).
2. **FORBIDDEN:** calling `compress`/`decompress`/`search_context`; changing any client/tool implementation;
   hard-coding secrets; adding CMoney tests; weakening the offline `block_network` block for non-integration tests.
3. **Fidelity:** `fetch_or_skip` exception taxonomy byte-identical to reference (run the contract §0 diff self-check);
   only the client call line may differ.
4. **Gates (every task):** default suite green (`pytest` → 2,747+ passed, 0 failed, integration deselected);
   `block_network` still blocks offline tests; `lint-imports` clean; `ruff` clean; every live test carries
   `@pytest.mark.integration`.
5. **Commit inline** (30-min watchdog): conventional commits (`test(integration): ...`), one commit per task/family.
6. **STOP + report** (do not force): a family's live-fetch path cannot be located; a live API returns an unexpected
   shape (record it as a drift finding, do not paper over); `FINMIND_API_TOKEN` absent (skip FinMind, report).
7. **Report format:** per task — commit hash, gate results (default suite count, integration results), and any
   **drift findings** (field/endpoint changes discovered on live upstream).

## 6. Acceptance (design §5, B row)

- `pytest -m integration` green in a token-complete environment (or explicit skip reason per family).
- `pytest` (default, not integration) still **2,747+ passed, 0 failed**.
- `block_network` still blocks offline tests (offline suite hermetic).
- CMoney-excluded decision recorded; no secret hard-coded.