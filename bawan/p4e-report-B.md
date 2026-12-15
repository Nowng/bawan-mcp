# P4e-B task report — async platform http layer + SearXNG provider (verbatim) + platform/searxng tests

Task: P4e Task B (`bawan/p4e-impl-map.md` Task B row, line ~140). Operational rules:
`bawan/p4e-porting-contract.md` (§0 fidelity, §1 import tables, §2 header, §5 tests, §6 gates,
§7.4 P1). Base HEAD verified before starting: `46fc880`, tree clean. Reference tree
`maverick-mcp/` treated read-only (read only).

Commits (this task):
- `76216e8` P4e-B: port async platform http layer + SearXNG provider verbatim; httpx main dep
- `6af906a` P4e-B: port platform http_async/recovery + searxng tests; add empty tests/__init__.py (maverick layout; avoids stdlib platform collision)
- (this report committed immediately after; see `git log --oneline -1`)

## Files created / modified

Created:
- `bawan/platform/http_async.py` (270L = reference 268L + 2 header lines) — verbatim port of
  `maverick-mcp/maverick/platform/http.py` (spec node `bawan.platform.http-resilience`).
- `bawan/research/providers/searxng.py` (209L = reference 207L + 2 header lines) — verbatim port of
  `maverick-mcp/maverick/research/providers/searxng.py` (spec node `bawan.research.provider-searxng`).
- `tests/__init__.py` (empty, 0 bytes — same as maverick's `tests/__init__.py`) — see deviation D1.
- `tests/platform/__init__.py` (empty — matches maverick `tests/platform/__init__.py` and every
  existing bawan tests/ subpackage).
- `tests/platform/test_http_async.py` (279L) ← `maverick-mcp/tests/platform/test_http.py`.
- `tests/platform/test_http_async_recovery.py` (193L) ← `maverick-mcp/tests/platform/test_http_recovery.py`.
- `tests/research/test_searxng.py` (235L) ← `maverick-mcp/tests/research/test_searxng.py`.
- `bawan/p4e-report-B.md` (this report).

Modified:
- `pyproject.toml` — §7.4 P1 (Task-B portion): `httpx>=0.28.1` moved from the `dev` list into main
  `[project] dependencies` with the exact contract comment
  `# P4e R1: async platform http layer + research providers (runtime-reachable; was dev-only).`
  Version constraint kept. `[research]` untouched (exa-py removal is task E1). The historical P4d
  comment above the dev list was left untouched (the P1 hunk authorizes no comment edits there;
  see open questions).
- `uv.lock` — metadata-only churn from the move (httpx entry relocated from the dev group to the
  main group in the lockfile's `dependencies`/`requires-dist` metadata; no package version
  changes, no new packages). Committed with the pyproject change to keep the tree clean; no
  `uv sync` was run (task-permitted; churn noted per instructions, not blocking).

## B1 fidelity evidence — `bawan/platform/http_async.py`

Raw diff (reference → port), complete:

```
6a7,8
> # P4e port: verbatim from maverick-mcp/maverick/platform/http.py (spec node bawan.platform.http-resilience).
> # Import adaptations per bawan/p4e-porting-contract.md §1; all other lines identical.
15c17
< from maverick.platform.config import HttpSettings, get_platform_settings
---
> from bawan.platform.config import HttpSettings, get_platform_settings
```

§0 self-check (strip the §2 header lines, restore the §1 import, diff vs reference) → EMPTY:

```
$ diff <(grep -v -e '^# P4e port: verbatim from maverick-mcp/maverick/platform/http\.py' \
        -e '^# Import adaptations per bawan/p4e-porting-contract\.md' \
        bawan/platform/http_async.py \
      | sed 's/^from bawan\.platform\.config import HttpSettings, get_platform_settings$/from maverick.platform.config import HttpSettings, get_platform_settings/') \
      maverick-mcp/maverick/platform/http.py
FILTERED_DIFF_EMPTY_OK
```

Only the §2 header insertion + the single §1 import line differ; everything else (including the
docstring's historical `maverick/` references, per §0) is byte-identical.

## B2 fidelity evidence — `bawan/research/providers/searxng.py`

Raw diff (reference → port), complete:

```
16a17,18
> # P4e port: verbatim from maverick-mcp/maverick/research/providers/searxng.py (spec node bawan.research.provider-searxng).
> # Import adaptations per bawan/p4e-porting-contract.md §1; all other lines identical.
26,30c28,32
< from maverick.platform.config import HttpSettings, get_platform_settings
< from maverick.platform.http import CircuitOpenError, create_client, request_resilient
< from maverick.research.config import ResearchSettings
< from maverick.research.providers.base import WebSearchError, WebSearchProvider
< from maverick.research.providers.scoring import (
---
> from bawan.platform.config import HttpSettings, get_platform_settings
> from bawan.platform.http_async import CircuitOpenError, create_client, request_resilient
> from bawan.research.config import ResearchSettings
> from bawan.research.providers.base import WebSearchError, WebSearchProvider
> from bawan.research.providers.scoring import (
```

All 5 §1 import adaptations (contract lines 44–49), including the
`maverick.platform.http` → `bawan.platform.http_async` rename. §0 self-check (strip header,
restore the 5 maverick imports, diff vs reference) → EMPTY:

```
$ diff <(grep -v -e '^# P4e port: verbatim from maverick-mcp/maverick/research/providers/searxng\.py' \
        -e '^# Import adaptations per bawan/p4e-porting-contract\.md' \
        bawan/research/providers/searxng.py \
      | sed -e 's/^from bawan\.platform\.config import HttpSettings, get_platform_settings$/from maverick.platform.config import HttpSettings, get_platform_settings/' \
            -e 's/^from bawan\.platform\.http_async import CircuitOpenError, create_client, request_resilient$/from maverick.platform.http import CircuitOpenError, create_client, request_resilient/' \
            -e 's/^from bawan\.research\.config import ResearchSettings$/from maverick.research.config import ResearchSettings/' \
            -e 's/^from bawan\.research\.providers\.base import WebSearchError, WebSearchProvider$/from maverick.research.providers.base import WebSearchError, WebSearchProvider/' \
            -e 's/^from bawan\.research\.providers\.scoring import ($/from maverick.research.providers.scoring import (/') \
      maverick-mcp/maverick/research/providers/searxng.py
FILTERED_DIFF_EMPTY_OK
```

Docstring prose mentioning `maverick.platform.http.request_resilient` and `exa.py` stays
byte-identical per §0 (historical references preserved).

## B4 tests — ported / dropped

Dropped: **none**. All three reference test files were ported whole (reference already carries the
test_http.py / test_http_recovery.py split the contract names; no recovery-boundary split needed).
All tests offline via `httpx.MockTransport` (contract §5.3); no network.

Ported test names (32 functions → 36 collected items; `test_exhausted_status_…` parametrized ×5):

`tests/platform/test_http_async.py` (12): test_retry_then_success,
test_retries_exhausted_returns_last_response, test_breaker_opens_after_threshold_and_recovers,
test_half_open_admits_single_probe, test_breaker_registry_returns_same_instance,
test_rate_limiter_spaces_calls, test_rate_limiter_rejects_non_positive_rate,
test_request_resilient_succeeds_end_to_end,
test_request_resilient_opens_breaker_and_short_circuits_transport,
test_exhausted_status_opens_breaker_and_failed_probe_reopens (param 429/500/502/503/504),
test_nonretryable_status_keeps_response_for_provider_hint,
test_resilient_custom_retry_status_exhaustion_uses_same_policy.

`tests/platform/test_http_async_recovery.py` (9): test_cancelled_probe_reopens_and_recovers_after_a_new_window,
test_wait_for_timeout_reopens_probe_with_a_new_window,
test_cancelled_closed_call_does_not_count_as_a_dependency_failure,
test_cancelled_probe_cannot_undo_an_explicit_reset,
test_old_success_cannot_clear_a_new_open_window,
test_old_failure_cannot_reopen_a_successfully_recovered_breaker,
test_old_failure_cannot_displace_the_current_probe,
test_probe_result_cannot_undo_a_reset_and_new_failure,
test_old_success_after_reset_cannot_clear_new_failure_count.

`tests/research/test_searxng.py` (11): test_time_range_mapping,
test_search_sends_json_format_and_normalizes_results, test_search_defaults_missing_fields,
test_search_truncates_to_num_results_and_content_length,
test_search_omits_time_range_when_none, test_forbidden_explains_how_to_enable_json,
test_non_json_body_is_reported_with_the_hint, test_other_http_errors_name_the_status,
test_transport_error_wraps_into_web_search_error,
test_provider_disables_itself_after_repeated_failures,
test_open_circuit_breaker_short_circuits_subsequent_calls.

Test adaptations (per impl-map R1 "imports → `bawan.*`" / §5 near-verbatim):
- Import lines only: `maverick.platform.config` → `bawan.platform.config`;
  `maverick.platform.http` → `bawan.platform.http_async`; `maverick.research.*` → `bawan.research.*`.
- Functional binding fix (part of the import adaptation): in `test_http_async.py` the inline
  `from maverick.platform import http` inside `test_exhausted_status_…` became
  `from bawan.platform import http_async` and its `monkeypatch.setattr(http, "time", …)` became
  `monkeypatch.setattr(http_async, "time", …)`; same for the `clock` fixture module import in
  `test_http_async_recovery.py`. The patch target must be the ported module.
- Module docstrings referencing maverick paths were left untouched ("imports only" adaptation
  scope; consistent with §0's preserve-historical-references rule).

## Gates (tails, run in `bawan-mcp/`)

1. Scoped: `uv run pytest tests/platform/test_http_async.py tests/platform/test_http_async_recovery.py tests/research/test_searxng.py -q`
   → `36 passed in 0.34s` (0 failed). First attempt errored during collection — see deviation D1.
2. Regression: `uv run pytest tests/platform tests/research -q` → `261 passed, 2 skipped in 1.02s` (0 failed).
3. `uv run lint-imports` → `Contracts: 8 kept, 0 broken.` (11 contracts arrive with E1 per R9.)
4. `uv run ruff check bawan/platform/http_async.py bawan/research/providers/searxng.py tests/platform/test_http_async.py tests/platform/test_http_async_recovery.py tests/research/test_searxng.py`
   → `All checks passed!` (exit 0). **Inherited-ruff notes: none** — no BLE001 (or any other)
   finding on the verbatim-inherited `except Exception` lines; searxng.py's handler re-raises via
   `raise WebSearchError(...) from e` and ruff's configured select (default E4/E7/E9/F;
   `[tool.ruff]` sets only line-length/target-version) does not flag it. Nothing needed fixing.
5. Extra safety (not a B gate): full `uv run pytest -q` →
   `2663 passed, 2 skipped, 8 deselected, 1 xfailed, 1690 warnings in 128.14s (0:02:08)` —
   confirms the `tests/__init__.py` layout addition (D1) breaks nothing suite-wide.

## Deviations

- **D1 — added empty `tests/__init__.py`** (0 bytes; maverick's is also 0 bytes). The contract and
  impl-map do not mention it, but the §5.4 platform-test port is impossible without it under
  bawan's existing layout: bawan's `tests/` had no top-level `__init__.py`, so `tests/platform/`
  (which carries `__init__.py` per the reference layout and every existing bawan tests/ subpackage)
  resolved as top-level package `platform`, colliding with the stdlib `platform` module already in
  `sys.modules` → collection error
  `ModuleNotFoundError: No module named 'platform.test_http_async'; 'platform' is not a package`.
  The reference layout (`maverick-mcp/tests/__init__.py`, empty) is exactly what prevents this, and
  bawan's existing tests already import through the `tests.` prefix (`from tests.helpers import
  scripted_server` in 15+ files, `from tests.portfolio.test_service import …` in
  `tests/portfolio/test_tools.py:1571,1602`), so the empty file aligns the layout with the
  reference and with bawan's own established import style. Verified: full suite green (gate 5).
  Minimal enabler — no other structural change made.
- **D2 — `uv.lock` metadata-only churn committed** (task explicitly permitted: note, don't block).
- **D3 — commit split**: the suggested single commit was split into code (`76216e8`) + tests
  (`6af906a`), explicitly allowed ("optionally split provider/code vs tests"); the code commit
  carries the first half of the impl-map's exact message.

Everything else: no deviations. Verbatim ports differ from references only by the §2 header and the
§1 import lines (evidence above). Forbidden files untouched: `research/service.py`,
`research/tools.py`, `research/__init__.py`, `[research]` extra, `config.py`, `conftest.py`
(including `tests/research/conftest.py`).

## Open questions

1. E1 note: the historical P4d comment above the dev extra ("Dev-only: evals is an INFRA package no
   MCP tool imports; base installs stay lean.") is now stale w.r.t. httpx (moved to main by P1).
   Left untouched because the P1 hunk authorizes no comment edits there; E1 (the pyproject/importlinter
   task) may want to refresh or drop it.
2. `tests/research/conftest.py` resets the breaker registry of `bawan.platform.http` (the sync
   module); nothing resets `bawan.platform.http_async`'s registry. The ported searxng tests pass
   deterministically without a reset (verified; `conftest.py` is not modifiable in task B), but if
   future research tests exercise the async registry under the `searxng_search` breaker name, the
   E1/E2 owner may want a per-test reset of the http_async registry.