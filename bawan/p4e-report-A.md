# P4e Task A report — providers base.py verbatim port + config FinMind wiring + base tests

Date: 2026-12-15. Contract: `bawan/p4e-porting-contract.md` (§0, §1, §2, §5, §6, §7.4 C1);
rulings: `bawan/p4e-impl-map.md` (R2, R6, Task A row). HEAD before the task: `f0f1ce0`, tree clean.

## Commits

| Hash | Chunk | Message |
|---|---|---|
| `d12d0a6` | A1+A4 | `P4e-A: port research providers base.py verbatim; port base unit tests (exa-only tests dropped)` |
| `4ecc1c9` | A2+A3 | `P4e-A: config finmind_api_token wiring (R6); conftest scrubs FINMIND_API_TOKEN` |

Report committed after both green chunks (tree left clean).

## Files created/modified

- **Created** `bawan/research/providers/base.py` (194 lines = reference 192 + 2 header lines) — A1, verbatim port of `maverick-mcp/maverick/research/providers/base.py`.
- **Created** `tests/research/test_providers_base.py` (99 lines) — A4, ported base-class tests.
- **Modified** `bawan/research/config.py` — A2 (contract §7.4 C1): `import os` (needed by the C1 resolver code, marked), `_resolve_finmind_api_token()` resolver (contract's code verbatim, docstring carries the P4e/R6 mark), `finmind_api_token: SecretStr | None` field directly after `exa_api_key`, marked `# P4e addition (R6)`. `exa_api_key`/`search_backend`/`searxng_base_url` untouched.
- **Modified** `tests/research/conftest.py` — A3: `"FINMIND_API_TOKEN"` added to `_ENV_VARS_TO_SCRUB` immediately after `"EXA_API_KEY"` (bare-string entry, no comment — same convention as existing entries).

## A1 fidelity evidence

Reference-vs-port diff — ONLY the two permitted hunks (contract §0.1, §1, §2):

```
$ diff maverick-mcp/maverick/research/providers/base.py bawan-mcp/bawan/research/providers/base.py
26a27,28
> # P4e port: verbatim from maverick-mcp/maverick/research/providers/base.py (spec node bawan.research.providers-base).
> # Import adaptations per bawan/p4e-porting-contract.md §1; all other lines identical.
33c35
< from maverick.research.config import ResearchSettings, get_research_settings
---
> from bawan.research.config import ResearchSettings, get_research_settings
```

Stricter equivalence check (ported file with header lines 27-28 deleted and the config import
reverted, diffed against reference lines 1-192):

```
$ diff <(sed -n '1,192p' .../maverick/research/providers/base.py) \
       <(sed '27,28d' .../bawan/research/providers/base.py | sed 's/^from bawan\.research\.config ...$/from maverick.../')
FIDELITY CHECK: EMPTY DIFF — PASS
```

## A4 — tests kept / adapted / dropped

KEPT in `tests/research/test_providers_base.py` (5 tests, all via `_StubProvider`, ref :378):

| test | reference | treatment |
|---|---|---|
| `test_calculate_timeout_tiers_by_query_length` | :391 | verbatim |
| `test_calculate_timeout_respects_budget_floor` | :396 | verbatim |
| `test_record_failure_uses_configured_timeout_threshold` | :404 | verbatim |
| `test_provider_disables_itself_after_repeated_non_timeout_failures` | :269 | adapted |
| `test_successful_search_resets_failure_count` | :294 | adapted |

Adaptation note (impl-map Task A: "health-disable/reset/circuit tests where they exercise base
behavior via stubs — adapt exa fixtures to `_StubProvider`"): the reference's two health tests
drove `_record_failure`/`_record_success` through `ExaSearchProvider.search()` with a fake
`exa_py`; the ported versions call the base-class methods directly on `_StubProvider`. The
reference :269 subclass-level assertions (6th call's `call_count`, 7th call rejected with
"disabled due to repeated failures" — that gate/message lives in `exa.py`'s `search()`, not in
`base.py`) are exa-specific and dropped with the exa tests; the base-level disable threshold
(6 non-timeout failures → `is_healthy() is False`) and `_record_success` reset are preserved.

DROPPED — exa-specific, 10 tests + fixtures (Exa stays cancelled, impl-map R7/R8; no bawan
landing for `ExaSearchProvider`):

1. `test_providers_package_imports_without_exa_py_loaded` (ref :74) — exa_py import guard
2. `test_search_raises_when_exa_py_is_not_installed` (ref :105) — exa_py import guard
3. `test_search_passes_content_options_nested_under_contents` (ref :123) — content-options
4. `test_search_normalizes_fields` (ref :146) — FakeAsyncExa result normalization
5. `test_search_defaults_missing_score_and_author` (ref :181) — FakeAsyncExa result normalization
6. `test_search_truncation_boundaries` (ref :210) — FakeAsyncExa content truncation
7. `test_search_sorts_by_financial_relevance_then_score` (ref :228) — FakeAsyncExa sorting
8. `test_search_wraps_client_error_in_web_search_error` (ref :255) — FakeAsyncExa error wrapping
9. `test_open_circuit_breaker_short_circuits_subsequent_calls` (ref :321) — exa + platform.http breaker
10. `test_search_timeout_raises_web_search_error` (ref :354) — FakeAsyncExa timeout wrapping

Dropped fixtures/helpers: `_install_fake_exa_py` (incl. `FakeAsyncExa`, ref :38), `_result`,
`_Response`. No network access in the ported tests (all sync, no fakes of live modules needed).

Coverage note: the task's KEEP list also names the `WebSearchProvider` abstract contract,
`search_multiple_providers`, and `_timeframe_to_date` — the reference 411-line test file
contains no tests for these (nothing to port). The ported file covers the complete base-class
behavior surface the reference tests actually exercise. Flagged as open question 1 below.

## Gate outputs (tails)

Run after each green chunk; final state re-verified after `4ecc1c9`:

- `uv run pytest tests/research/test_providers_base.py tests/research/test_config.py -q`
  → `18 passed in 0.01s` (0 failed)
- `uv run pytest tests/research -q` (extra safety for the conftest scrub change)
  → `225 passed, 2 skipped in 0.88s`
- `uv run lint-imports` → `Contracts: 8 kept, 0 broken.`
- `uv run ruff check bawan/research/providers/base.py bawan/research/config.py tests/research/conftest.py tests/research/test_providers_base.py`
  → `Found 1 error.` — `BLE001 Do not catch blind exception: Exception` at
  `bawan/research/providers/base.py:168:24`. The other three files are clean.

### Inherited ruff finding (tolerated, noted per gate allowance)

`base.py:168` `except Exception as e:` (in `search_multiple_providers`) is byte-identical to the
reference (`maverick-mcp/maverick/research/providers/base.py:166`); the fidelity diff above
proves no other line differs. Contract §0.1 forbids changing any other line in a verbatim port,
so the finding cannot be fixed here. It is not introduced by this task: checking the reference
file itself under bawan's resolved config (`ruff check --config pyproject.toml
../maverick-mcp/maverick/research/providers/base.py`) produces the same single error, and
pre-existing untouched bawan files carry the same finding class (`bawan/screening/tools.py` →
6 errors under the same command). Note: bawan's `pyproject.toml` `[tool.ruff]` has no
`[tool.ruff.lint]` section, yet BLE001 resolves as enabled — the effective rule set comes from
outside the project file; worth a look in a later task.

## Deviations taken

None. No STOP condition hit. (The `import os` line in `config.py` is a necessary consequence
of the contract's own §7.4 C1 resolver code, which reads `os.environ`; it is marked
`# P4e addition (R6)`.)

## Open questions

1. The KEEP list names `search_multiple_providers`, `_timeframe_to_date`, and the abstract
   `NotImplementedError` contract, but the reference test file has no tests for them — a strict
   port has nothing to port. If coverage is wanted, it needs an authored follow-up (contract
   §0.4 territory), not a port.
2. BLE001 vs verbatim ports: future verbatim ports (`searxng.py`, `service.py`) may inherit the
   same finding; a `per-file-ignores`/config decision may be needed then (pyproject changes are
   out of Task A scope).
