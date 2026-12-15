# P4e-E2 task report — research test-suite ports + test_init guard release

Date: 2026-12-15. Scope per `bawan/p4e-impl-map.md` row P4e-E2 and the task brief
(contract `bawan/p4e-porting-contract.md` §5 item 4 port mapping).

Commits (all gates green at each step):

1. `69fcd6e` P4e-E2: port research test_service.py adapted to provider injection (R7)
2. `f6beb80` P4e-E2: port research test_evidence.py (near-verbatim) + test_layers.py (verbatim)
3. `c660505` P4e-E2: port research service/evidence/layers tests; release test_init guards; full gates green

No changes to `bawan/research/service.py`, `bawan/research/tools.py`, or any provider
module (hard rule 5). No ported test revealed a bug in the E1-landed code — every
test passed against it without adaptation.

## Fidelity notes per file

### tests/research/test_service.py — ADAPTED port (reference 580L / 22 tests → 24 tests)

Names preserved for chunk 2's `test_evidence.py` imports: `FakeAgent`,
`_configured_settings`, `_fixture_report`, `_service`, `configured_llm`.

Ported verbatim (18 tests): `test_run_comprehensive_errors_when_llm_not_configured`,
`test_run_comprehensive_errors_when_llm_config_incomplete`,
`test_analyze_company_not_configured_error_names_symbol`,
`test_analyze_sentiment_not_configured_error_names_topic`,
`test_run_comprehensive_success_pins_real_report_fields`,
`test_run_comprehensive_defaults_persona_and_depth_from_settings`,
`test_run_comprehensive_invalid_persona_and_scope_fall_back_to_defaults`,
`test_run_comprehensive_max_sources_defaults_from_settings`,
`test_analyze_company_success_pins_real_report_fields`,
`test_analyze_sentiment_success_pins_real_report_fields`,
`test_analyze_sentiment_defaults_timeframe_from_settings`, the three timeout tests,
`test_run_comprehensive_agent_failure_returns_typed_error`, and both timeout-warning
tests. `FakeAgent` and `_fixture_report` are verbatim (bawan type paths only).

Adaptations (all per contract §5 item 4 "provider-injection cases replace exa cases"
and the brief; adaptation preferred over dropping in every case):

| reference test | bawan replacement | reason |
|---|---|---|
| `_configured_settings` seeded `exa_api_key=SecretStr("test-exa-key")` | body is `ResearchSettings(**overrides)` — no credentials seeded | bawan `_search_configured()` ALWAYS returns True (Anue public JSON, R7); there is no search credential to seed. Name/signature preserved for chunk 2. |
| `configured_llm` set `LLM_API_KEY="test-llm-key"` literally | key built via chr() concatenation (`_fake_llm_key()`); same for `_fake_finmind_token()` | hard rule 3 / P4e-C redaction incident — never write a literal fake secret. |
| `test_run_comprehensive_errors_when_exa_not_configured` | `test_search_is_always_configured_bare_settings_reach_the_llm_gate` | the exa-missing error path cannot fire in bawan (search always configured); inverted to prove bare `ResearchSettings()` passes the gate and the run proceeds with the LLM configured. The remaining not-configured path is the LLM one — covered by the verbatim LLM tests. |
| `test_run_comprehensive_errors_when_searxng_not_configured` | `test_searxng_backend_without_a_url_is_not_a_configuration_error` | same dead-path logic (not explicitly named in the brief): `search_backend` is inert in bawan (R7), so "searxng" without a URL is not a config error; the run proceeds. |
| `test_searxng_backend_does_not_require_an_exa_key` | `test_searxng_backend_works_without_finmind_token` | the brief's option A: searxng + base URL works with no FinMind token (or any credential). |
| `test_default_agent_factory_picks_exa_by_default` + `test_default_agent_factory_picks_the_searxng_provider` | four provider-injection tests via shared `_captured_clients` helper: always-Anue; FinMind only with `finmind_api_token`; SearXNG only with `searxng_base_url` (+ `base_url`/`time_range` pinning: default_timeframe "1m" → "month"); full fan-out `[Anue, FinMind, SearXNG]` | matches bawan `_build_default_agent` (R7). The stub agent captures the `search_clients` constructor kwarg — the real `DeepResearchAgent` stores it as `self.search_clients` (`bawan/research/agents/graph.py:151`). |

All exa references dropped (the reference's exa-key fixture seeding above; there was no
FakeAsyncExa in this reference file — that lived in `test_providers.py`, out of E2 scope).

Lint-level only adjustments (no semantic change, forced by bawan's ruff config):
dropped the `# noqa: E402` directives (E402 is not enabled in bawan — RUF100 flags
them as unused; the maverick reference config enabled E402), and renamed the unused
unpacked variable `method` → `_method` in `test_analyze_sentiment_defaults_timeframe_from_settings`
(RUF059; the reference had the same unused unpack).

Dropped tests: NONE.

### tests/research/test_evidence.py — NEAR-VERBATIM port (21 tests)

Structure, parameterization cases (5 citation shapes × 3 MCP boundaries; 2 failure
modes × 3 boundaries), and every assertion unchanged. Adaptations: `maverick.*` →
`bawan.*` imports (`tools`, `service`, `types`, `agents.synthesis`, `agents.graph`);
the `.test_service` re-import block's `# noqa: E402, F401` reduced to `# noqa: F401`
(E402 not enabled → RUF100; F401 is enabled — `configured_llm` is referenced only
via the `pytestmark` fixture string). A port note was added to the module docstring
(project convention). `pytest.importorskip("langgraph")` kept at top.

### tests/research/test_layers.py — VERBATIM port (1 test)

Byte-identical to the reference (12L): pure subprocess check (`lint-imports` on PATH,
returncode 0, "0 broken" in stdout). No maverick imports, nothing to adapt.

### tests/research/test_init.py — guard release (chunk 3, contract §5 item 4)

- `test_import_extra_only_members_from_package`: removed `pytest.importorskip("exa_py")`,
  `pytest.importorskip("bawan.research.providers.exa")`, `pytest.importorskip("bawan.research.service")`
  and the stale P4b BLOCKED comment; removed `ExaSearchProvider` from the
  `from bawan.research import (...)` list and its `assert isinstance(ExaSearchProvider, type)`.
  Kept the langgraph importorskip and all other asserts.
- `test_every_exported_name_resolves_on_the_package`: same removals (exa_py guard,
  providers.exa + service guards, stale P4b comments).
- Header docstring rewritten to the langgraph-only reality (bawan.research naming, no
  exa-py mentions, P4e note recording R8/T1 and the E1/E2 service port); the port
  comment block updated to record the E2 release.
- Untouched, per the brief: the `__all__` expected-set test (E1 already released it)
  and both simulated-absent tests.
- Deviation (one, recorded): beyond the brief's list, `import bawan.research as research`
  → `from bawan import research` (PLR0402). Verified pre-existing at HEAD
  (`git show HEAD:tests/research/test_init.py | ruff check --stdin-filename ...`
  flags the same error), in a chunk-3 file, semantically identical, and required for
  the gate-4 command to print zero errors.

### tests/research/conftest.py — UNCHANGED

The known P4e-B gap (conftest resets the sync breaker registry
`bawan.platform.http.reset_breakers` but not the async one,
`bawan.platform.http_async.reset_breakers`) did NOT manifest: no ported test exercises
providers through `http_async` — the service tests fake the agent entirely, the
provider-injection tests only construct providers (no requests), and the evidence
zero-evidence tests use `FakeSearchClient`. No breaker-state leakage or flakiness was
observed across repeated runs, so per the brief's conditional ("if you see
... leakage/flakiness") no change was made.

## Dropped-test list

NONE. Every reference test in `test_service.py` was ported or replaced with an
equivalent-or-stronger bawan case (22 → 24 tests; the two exa-default-agent tests
became four provider-injection tests).

## Gate tails (last lines of each gate command output)

Chunk 1 gate — `uv run pytest tests/research/test_service.py -q`:

```
........................                                                 [100%]
24 passed in 0.20s
```

Chunk 2 gate — `uv run pytest tests/research/test_evidence.py tests/research/test_layers.py -q`:

```
......................                                                   [100%]
22 passed in 0.58s
```

Chunk 3 gate 1 — `uv run pytest tests/research -q`:

```
...................s.................................................... [ 67%]
........................................................................ [ 90%]
...............................                                          [100%]
318 passed, 1 skipped in 0.89s
```

Chunk 3 gate 2 — `uv run pytest -q` (FULL suite; final run after the last edit):

```
    inferred_freq = pd.infer_freq(dt_index)

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
2745 passed, 1 skipped, 8 deselected, 1 xfailed, 1690 warnings in 125.76s (0:02:05)
```

Arithmetic vs the pre-E2 baseline (2697 passed / 3 skipped / 8 deselected / 1 xfailed):
+46 new ported tests (24 service + 21 evidence + 1 layers) and +2 previously-skipped
test_init extra-tier tests that now actually run = 2745 passed; skipped 3 → 1 (the
remaining skip is the env-gated live FinMind test in `test_finmind.py`). 0 failed.

Chunk 3 gate 3 — `uv run lint-imports`:

```
Bawan portfolio layers are forward-only KEPT
Bawan portfolio core never imports other domains KEPT
Bawan screening layers are forward-only KEPT
Bawan screening core never imports other domains KEPT
Research layers are forward-only KEPT
The research core never imports domains KEPT
Research service and tools never import other domains KEPT

Contracts: 11 kept, 0 broken.
```

Chunk 3 gate 4 — `uv run ruff check tests/research/test_service.py tests/research/test_evidence.py tests/research/test_layers.py tests/research/test_init.py tests/research/conftest.py`:

```
All checks passed!
```

## Open questions

1. Pre-existing RUF100 findings (unused `# noqa: E402`) remain in
   `tests/research/test_agents_analyzer.py`, `test_agents_graph.py`, and
   `test_agents_subagents.py` — inherited P4b findings, tolerated per project
   precedent and outside E2 scope. A future lint pass could drop those directives
   the same way this task did in the new files.
2. The simulated-absent tests in `test_init.py` still carry maverick-era prose
   ("`import maverick.research` never touches langchain/langgraph/exa-py") in their
   docstrings — the brief said not to touch those tests, so they stay as-is. A future
   prose pass could align them with the langgraph-only reality.
3. The `search_backend` setting (default `"exa"`, now inert) and the `exa_api_key`
   field remain in `ResearchSettings` (config.py was not in E2 scope). The ported
   tests pin the inert behavior; whether to retire the fields themselves is a
   product decision outside this task.