# P4e impl-map — providers（base/searxng verbatim＋FinMind/Anue authored）＋ service wiring

Date: 2026-12-15. Design: `bawan/2026-12-15-bawan-p4e-design.md` (v2, amended per user
ruling m09877/m09932). Contract: `bawan/p4e-porting-contract.md` (operational rules — this
file carries rulings/rationale; the contract carries tables/specs workers execute against).
Supersedes the P4 master contract §7 HOLD for the items listed in R2–R9.

## Rulings

### R1 — Async HTTP resilience layer lands as `bawan/platform/http_async.py`

`maverick-mcp/maverick/platform/http.py` (268L) is the **async** httpx layer
(`create_client`, `request_resilient`, `CircuitOpenError`, rate limiter, breaker). bawan's
existing `bawan/platform/http.py` is the **sync** (requests-based) port of a different node —
it has `CircuitOpenError` and `request_resilient` but **no `create_client`** and is not
async. SearXNG (verbatim), FinMind and Anue all need the async primitives.

Ruling: port the async module verbatim as **`bawan/platform/http_async.py`** (new file; no
name collision), satisfying confirmed node `bawan.platform.http-resilience` (it already cites
the async source ranges). §1 import adaptation: `maverick.platform.config` →
`bawan.platform.config` (HttpSettings/get_platform_settings — verified both exist with
identical fields). Tests: `maverick-mcp/tests/platform/test_http.py` (279L) →
`tests/platform/test_http_async.py`; `test_http_recovery.py` →
`tests/platform/test_http_async_recovery.py` (imports → `bawan.*`).

Dependency: `httpx>=0.28.1` moves from the dev extra to **main `[project]` dependencies**
(it is runtime-reachable now; the dev-only placement was a P4d latent gap for evals jev.py).

### R2 — `providers/base.py` verbatim port

Node `bawan.research.providers-base` (7 ranges). 192L; imports only `logging`, `typing`,
`maverick.research.config` → §1 single-line adaptation. Carries `WebSearchError` (plain
Exception — the docstring's legacy-package rationale stays verbatim per contract §0),
`WebSearchProvider` (api_key/health/timeout-tier machinery: `_SHORT_QUERY_WORDS=3`,
`_MEDIUM_QUERY_WORDS=8`, 30/45/60s tiers, `_MIN_TIMEOUT_SECONDS=30.0`, `_BUDGET_FRACTION=0.6`,
`_MAX_NON_TIMEOUT_FAILURES=6`), `_calculate_timeout`, `_record_failure`/`_record_success`,
`is_healthy`, `search_multiple_providers`, `_timeframe_to_date`.

### R3 — `providers/searxng.py` verbatim port (REVIVED)

Node `bawan.research.provider-searxng` (ranges 103-154, 156-207) — revived by the 2026-12-15
ruling (design v2 方案 A). Whole 207L file ports; imports per contract §1 — note the
`maverick.platform.http` → **`bawan.platform.http_async`** mapping (R1). Keyless: degrades by
returning nothing usable when `SEARXNG_BASE_URL` is unset (service simply does not inject it).

### R4 — FinMind provider is contract-authored (no maverick source)

New TW news source (FEATURE-MAP 決策 #2, 2026-12-15 revision: FinMind/Anue are **additive**,
not replacements). Full spec: contract **§7.1**. New store node `bawan.research.provider-finmind`
created citing contract §7.1 (same pattern as P4c sentiment-index/synthesis-report, except the
spec lives in the phase contract itself — no separate `docs/contracts/` file; noted deviation,
rationale: phase-local spec, avoids duplication). Header cites contract §7.1.

### R5 — Anue (cnyes) provider is contract-authored

Public JSON, no auth (FEATURE-MAP: 免登入). Full spec: contract **§7.2**. New store node
`bawan.research.provider-anue` citing contract §7.2. `w-dwdata-hub` fetchCnyes precedent:
pageLimit 30, pageDelayMs 500, retryStatus [403] — we use 20/page (the API's real page size),
max 3 pages, 500ms inter-page delay.

### R6 — `research/config.py` gains exactly one field (sanctioned deviation)

`finmind_api_token: SecretStr | None` via `_resolve_finmind_api_token()` reading env
`FINMIND_API_TOKEN`, marked `# P4e addition` (pattern: `_resolve_exa_api_key` config.py:88).
Node `bawan.research.config` cites maverick `config.py:110-116` — additions outside the cited
range keep the digest valid; store note records the sanctioned extension (task F).
`search_backend`/`searxng_base_url`/`exa_api_key` stay verbatim (service simply ignores
`search_backend` for provider selection — R7). `tests/research/conftest.py` scrub list gains
`FINMIND_API_TOKEN` (same task; prevents live-token leakage into offline tests).

### R7 — `service.py` adapted port (provider injection replaces backend routing)

Node `bawan.research.service` (4 ranges) ports with the hunks listed in contract **§7.3**:
imports → bawan ＋ drop `ExaSearchProvider` ＋ add FinMind/Anue; `_build_default_agent`
injects Anue (always) ＋ FinMind (token set) ＋ SearXNG (base_url set) as
`Sequence[SearchClient]` — `DeepResearchAgent` fans out and collects per-client errors, so
one provider failing degrades instead of crashing (design: 降級不炸); `_search_configured`
→ always `True` (Anue needs no configuration). `search_backend` becomes inert for the default
agent (documented in the hunk comment). Everything else byte-identical.

### R8 — tools/probe re-ruling (P4 §4 flagged this moment) + Exa export removal

- `tools._research_extra_available()`: probe **langgraph only** (drop the `exa_py`
  find_spec — Exa is cancelled; SearXNG is keyless so no extra package is needed for search).
- `tools.register()` warning text and tool docstrings: drop "exa-py"/"Exa" mentions
  (prose hunks listed in contract §7.4; store note on `bawan.research.tools`).
- `research/__init__.py`: remove `ExaSearchProvider` from `__all__`/`_LAZY_EXPORTS`
  (it can never resolve now); add the configure block to `register_tools` (contract §7.4 —
  realizes the P4 §1 DI ruling: no-arg `ResearchService()` mirroring maverick
  `assembly.py:88-92`); store note on `bawan.research.research-root`.
- pyproject: drop `exa-py>=2.13.0` from the `[research]` extra; `uv sync --extra research`
  afterwards (prunes exa-py from the dev venv; `tests/research/test_init.py` exa guards then
  skip cleanly until task E2 removes them).
- `tests/research/test_tools_availability.py` + `test_init.py`: adapt per §7.4 (E1 fixes what
  breaks immediately; E2 removes the dead exa guards and the `:114` service guard).

### R9 — research import-linter contracts ×3 land with E1

Ported from `maverick-mcp/pyproject.toml:296-316` with `maverick` → `bawan` (contract §7.4
carries the exact TOML): layers forward-only (tools / service:service_support /
agents|providers / config / types), research-core-never-imports-domains, research-service+tools-
never-import-domains. P4 §4 deferred these "until the provider files exist" — they exist now.
`lint-imports` must stay 0 broken (11 contracts). `tests/research/test_layers.py` (maverick
subprocess check, asserts "0 broken") ports in E2.

## Node map (P4e scope)

| spec node | treatment | landing | task |
|---|---|---|---|
| bawan.platform.http-resilience | verbatim (async source) | `bawan/platform/http_async.py` | B |
| bawan.research.providers-base | verbatim | `bawan/research/providers/base.py` | A |
| bawan.research.provider-searxng | verbatim (revived) | `bawan/research/providers/searxng.py` | B |
| bawan.research.provider-finmind | **authored** (contract §7.1) | `bawan/research/providers/finmind.py` | C |
| bawan.research.provider-anue | **authored** (contract §7.2) | `bawan/research/providers/anue.py` | D |
| bawan.research.service | adapted (contract §7.3) | `bawan/research/service.py` | E1 |
| bawan.research.config | verbatim ＋ R6 field | `bawan/research/config.py` | A |
| bawan.research.tools | verbatim ＋ R8 hunks | `bawan/research/tools.py` | E1 |
| bawan.research.research-root | verbatim ＋ R8 hunks | `bawan/research/__init__.py` | E1 |
| bawan.research.provider-exa | **stays cancelled** | — (no landing) | — |

## Dependency analysis

```
R6 config (finmind_api_token) ─┬─> R2 base.py ─┬─> R3 searxng.py ──┐
                               │               ├─> R4 finmind.py ──┼─> R7 service.py ─> R8 wiring
R1 http_async.py ──────────────┘               └─> R5 anue.py ─────┘        │
                                                                            v
                                              R9 import-linter contracts (E1) + full gates (E2)
```

- A (base＋config) is independent of R1; B needs both (searxng imports base ＋ http_async).
- C/D need A＋B; disjoint files, but commits stay sequential (single repo, no index races).
- E1 needs C＋D＋E2-independent pyproject work; E2 needs E1.

## Task split (one task = one commit; workers commit inline — 30m no-output watchdog)

| task | scope | tests | commit message |
|---|---|---|---|
| **P4e-A** | `providers/base.py` verbatim; config `finmind_api_token`; conftest scrub ＋ `FINMIND_API_TOKEN`; base unit tests (timeout tiers, budget floor, failure threshold, health gate) | new `tests/research/test_providers_base.py` | `P4e-A: port research providers base.py verbatim; config finmind_api_token wiring; conftest scrub; base unit tests` |
| **P4e-B** | `platform/http_async.py` verbatim (R1); `providers/searxng.py` verbatim (R3); httpx → main deps | `tests/platform/test_http_async.py`, `test_http_async_recovery.py`, `tests/research/test_searxng.py` | `P4e-B: port async platform http layer + SearXNG provider verbatim; httpx main dep; platform+searxng tests` |
| **P4e-C** | `providers/finmind.py` authored (§7.1) | `tests/research/test_finmind.py` (offline ＋ env-gated live) | `P4e-C: author FinMind provider (TW news, additive source) + offline tests + env-gated live test` |
| **P4e-D** | `providers/anue.py` authored (§7.2) | `tests/research/test_anue.py` (offline) | `P4e-D: author Anue/cnyes provider (public TW news JSON) + offline tests` |
| **P4e-E1** | `service.py` adapted (§7.3); tools probe/wording (§7.4); `__init__.py` export removal ＋ configure block (§7.4); pyproject: drop exa-py, httpx already in (B), 3 research contracts (R9); `uv sync --extra research`; fix whatever existing tests break | scoped: full suite must stay 0 failed | `P4e-E1: adapt service.py (provider injection); tools probe re-ruling; register_tools configure block; drop ExaSearchProvider export; pyproject exa-py removal + research import-linter contracts` |
| **P4e-E2** | test ports: `test_service.py` (adapted), `test_evidence.py`, `test_layers.py`; `test_init.py` guards (remove exa guards ＋ `:114` service guard); full gates green | all | `P4e-E2: port research service/evidence/layers tests; release test_init guards; full gates green` |
| **P4e-F** | orchestrator close: store notes ×5 ＋ nodes finmind/anue confirm-pass; ledger rows; verify FEATURE-MAP; final full gate | — | `P4e-F: ledger close, store notes, provider-finmind/anue nodes` |

Test-port mapping (maverick → bawan): `test_providers.py` 411L → **A**: port only the
base-behavior tests (`_StubProvider:378`, timeout tiers :391/:396, failure-threshold :404,
health-disable/reset/circuit tests where they exercise base behavior via stubs) — adapt exa
fixtures to `_StubProvider`; DROP exa-only tests (FakeAsyncExa :38, content-options :123,
exa_py import guards :74/:105); report the drop list. `test_searxng.py` 235L → **B** near-
verbatim (imports → bawan). `test_service.py` 580L → **E2** adapted (provider-injection cases
replace exa cases; FakeAgent/_fixture_report/_configured_settings/configured_llm/_service
structure kept). `test_evidence.py` → **E2**. `test_layers.py` → **E2** (verbatim subprocess
check). `test_init.py` → **E1/E2** per R8.

## Worker operating rules (all tasks)

1. Must-reads before touching anything: `bawan/p4e-porting-contract.md` (full), this file,
   the task's §7/spec section, and the reference files being ported.
2. FORBIDDEN: `compress`, `decompress`, `search_context` (session-killers). Read files
   directly with read/grep/sed.
3. Fidelity: verbatim ports — non-import diff vs reference must be EMPTY (contract §0);
   run the §6 fidelity `diff <(sed -n ...) ` self-check per file and paste outputs in the
   report. Authored files follow §7 exactly; deviations only via STOP.
4. Gates per task (§6): scoped pytest, `lint-imports` 0 broken, scoped ruff (fix introduced,
   tolerate inherited), full `uv run pytest -q` 0 failed from E1 onward.
5. Commit inline after each green chunk — the 30m no-output watchdog SIGTERMs idle workers;
   a task that dies with work on disk is resumable, a task that dies uncommitted is not.
6. STOP and report (do not improvise) when: reference and contract disagree, a cited range
   doesn't match, a gate fails for reasons outside the task's scope, or §7 is ambiguous.
7. Report format: files created/modified, commit hash, gate output tails, fidelity diffs,
   deviations taken (with contract §), tests dropped (with reason), open questions.