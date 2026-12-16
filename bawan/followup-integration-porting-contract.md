# follow-up B — Integration gate (live drift tier) — PORTING CONTRACT

Companion to `bawan-mcp/bawan/followup-integration-impl-map.md` (this doc's rulings IF-R1…IF-R7, tasks IF-B1…IF-B5).
C's contract is the separate `followup-ksection-porting-contract.md`. **B adds NO wagui spec nodes** (see §3).

---

## §0 Fidelity policy

**Ported verbatim (fidelity-critical):**
- `fetch_or_skip` exception taxonomy — `TWSEMCPServer/tests/helpers.py:83` (full code in §7.1). Which exception →
  skip vs raise is the **entire point** of the helper; it must be **byte-identical**.
- `_is_taifex_csv_fallback(url, body)` + `TAIFEX_OPENAPI_HOST` — the TAIFEX CSV-fallback exception (part of the
  taxonomy). Port with `fetch_or_skip`.
- `gateway_or_skip` — port **only if** a gateway-style drift test needs it (IF-B3+); otherwise omit.

**May differ (the ONLY permitted deltas):**
1. The client-call line, if bawan's `fetch_json` signature differs from the reference's (it does **not** materially —
   bawan `fetch_json(url, params, timeout, headers, json_body, cache_ttl)` vs reference `fetch_json(url, **kwargs)`;
   `**kwargs` maps cleanly — so in practice **zero delta**).
2. The `§2` mandated header comment on every new file.
3. Import lines (§1).

**Diff self-check (run for every ported symbol; paste output into the task report):**
```
diff <(sed -n '<ref_start>,<ref_end>p' TWSEMCPServer/tests/helpers.py) \
     <(sed -n '<land_start>,<land_end>p' bawan-mcp/tests/integration/helpers.py)
```
The only lines that may differ are the §2 header, §1 imports, and (at most) the client-call line. Any other diff is
a **STOP** — re-read the reference, do not "improve" it.

**HTTPError-emission verification (IF-B1 gate):** the reference `fetch_or_skip` catches `requests.HTTPError` for the
5xx→skip branch. Verify bawan's `_request`/`fetch_json` actually **raise** `requests.HTTPError` on 4xx/5xx (i.e. call
`raise_for_status()`). If bawan does **not** raise on status, the 5xx→skip branch would never fire — in that case the
drift-tier client call must use a fetch path that raises on status, or the helper must check `response.status_code`.
**IF-B1's helper unit tests (§7.5) are the safety net:** the `5xx→skip` and `404→fail` cases will expose this
immediately. Record whichever adaptation you make.

## §1 Imports

New file `bawan-mcp/tests/integration/helpers.py` needs:
```python
import json
import pytest
import requests
from bawan.platform.api_client import TWSEAPIClient
```
(`requests.exceptions.ChunkedEncodingError` is reached via `requests.exceptions.…` inline, exactly as the reference
does — do **not** add a separate top-level import unless the reference has one.)

**Import convention (matches this codebase):** `tests/` is a regular package (`tests/__init__.py` exists) and existing
tests import helpers **absolutely** (`from tests.helpers import scripted_server`). So create an **empty**
`bawan-mcp/tests/integration/__init__.py` and import the integration helper **absolutely**:
`from tests.integration.helpers import fetch_or_skip` — **not** a relative `from .helpers import …`.

## §2 Mandated header comment

Every **new** file (`tests/integration/helpers.py`, `tests/integration/conftest.py`, each
`tests/integration/test_*.py`) begins with:
```python
# follow-up B (integration gate) — <one-line purpose>. Ported/adapted from
# TWSEMCPServer/tests/<ref> under bawan/2026-12-15-bawan-integration-ksection-design.md §1.
```
Ported symbols keep their reference docstrings verbatim.

## §3 Spec nodes — NONE

**B adds zero wagui spec nodes.** It is test infrastructure (a live drift gate), not a business requirement. The
business requirements are already the **237 confirmed nodes** (+ C's 15 pending). Do **not** create nodes under
`specs/requirements/` for B. (If a future change wants field-dependency traceability, that is a separate scope.)

## §4 Wiring hunks

### §4.1 `pyproject.toml` — register `integration` marker (IF-R1)
In `[tool.pytest.ini_options] markers` (currently :53-56), add the third entry. **Keep** `addopts = "-m 'not integration'"` (:57) unchanged.
```toml
markers = [
    "offline: unit/contract test that must not hit a live API",
    "redis: marks tests that require Redis access",
    "integration: live upstream API test (opt-in; excluded by default)",
]
```
This also clears the existing `PytestUnknownMarkWarning` from `tests/portfolio/test_service_concurrency.py:22`.

### §4.2 `tests/conftest.py` — scope `block_network` by marker (IF-R2)
Add `request` to the fixture signature and yield **without patching** for `integration`-marked tests. The `guarded`
body and `_ALLOWED_HOSTS` are unchanged.
```python
@pytest.fixture(autouse=True)
def block_network(monkeypatch, request):
    if request.node.get_closest_marker("integration"):
        yield                      # live test: do NOT patch — upstream access allowed
        return
    original = requests.Session.request

    def guarded(self, method, url, *args, **kwargs):
        host = urlparse(url).hostname or ""
        if host not in _ALLOWED_HOSTS:
            raise AssertionError(f"blocked live network call to {url} in offline tests")
        return original(self, method, url, *args, **kwargs)

    monkeypatch.setattr(requests.Session, "request", guarded)
    yield
```
(`pytest_configure` at :8-11 may also `addinivalue_line` the `integration` marker for parity, but §4.1's pyproject
registration is sufficient — optional.)

### §4.3 new `tests/integration/` package
Create **empty** `tests/integration/__init__.py` (so `tests.integration` is a regular subpackage, matching
`tests/__init__.py`). Then `tests/integration/helpers.py` holds the ported `fetch_or_skip` (+ `_is_taifex_csv_fallback`,
`TAIFEX_OPENAPI_HOST`, optionally `gateway_or_skip`). The offline `tests/helpers.py` (`scripted_server`) is **left
untouched**. Import the helper absolutely: `from tests.integration.helpers import fetch_or_skip`.

### §4.4 new `tests/integration/conftest.py`
Integration-tier fixtures: an env-gate helper/fixture for FinMind (`FINMIND_API_TOKEN`) and any shared live-client
fixture. Keep it thin — most policy lives in the helpers + per-family tests.

## §5 Test policy

- **Every live test** carries `@pytest.mark.integration` (so the default `addopts` deselects it; `pytest -m integration`
  runs it). No exceptions.
- **Drift assertion shape:** for each endpoint, `required = TOOL_REQUIRED_FIELDS[endpoint]`; fetch live; take a sample
  row; `missing = [f for f in required if f not in sample]`; `assert not missing`. A **missing field = a real drift
  finding = a failing test** (that is the gate working). A **transient** upstream condition is skipped by
  `fetch_or_skip`, never a silent pass.
- **`TOOL_REQUIRED_FIELDS` map** lives per-family test module (or a shared `tests/integration/field_deps.py`); seeded
  from reference `TWSEMCPServer/tests/tool_field_dependencies.py` + bawan's parsers. The worker derives the exact field
  set per endpoint (design §4 delegates this).
- **Fetch path per family:** JSON endpoints → `fetch_or_skip(full_url)` (uses `fetch_json`, which takes a full URL).
  `fetch_data(endpoint)` (base-relative, normalised list) is the alternative for TWSE-openapi list endpoints. ZIP/CSV
  (`fetch_bytes`) or postback/HTML families (NDC, SITCA, TWSE-site, MOPS-scrape) → use the **module's own live fetch**
  wrapped in the same transient-skip policy; record the adaptation.
- **Env gates (IF-R5):** FinMind test `@pytest.mark.skipif(not os.environ.get("FINMIND_API_TOKEN"), reason="FINMIND_API_TOKEN not set")`
  (Redis-gated precedent). Anue is public — no gate. **Never hard-code a token**; redact in any log.
- **Hermetic offline preserved:** the 2,747+ offline tests must still never touch the network (`block_network` §4.2).

## §6 Gates (every task)

1. `pytest` (default) → **2,747+ passed, 0 failed**, integration deselected (count should not drop).
2. `block_network` still blocks a non-integration test that attempts an external host (offline hermetic).
3. `lint-imports` clean; `ruff` clean.
4. Every new live test is `@pytest.mark.integration`-marked (grep check).
5. IF-B5 only: `pytest -m integration` run once — record per-family pass/skip/fail; any **real drift** is reported, not
   hidden.

## §7 Authoring specs (exact code)

### §7.1 `fetch_or_skip` — port verbatim from `TWSEMCPServer/tests/helpers.py:83`
```python
def fetch_or_skip(url: str, **kwargs):
    """Fetch URL; skip test on upstream 5xx, empty body, or connection error. 404 still FAILs.

    A response body that parses to valid-but-wrong JSON (renamed/missing/reordered fields)
    is NOT skipped here — it's returned as-is so the caller's own field assertions run and
    fail normally. Only genuinely transient conditions are skipped.
    """
    try:
        return TWSEAPIClient.get_instance().fetch_json(url, **kwargs)
    except requests.HTTPError as e:
        if e.response is not None and e.response.status_code >= 500:
            pytest.skip(f"Upstream server error ({e.response.status_code}): {url}")
        raise
    except requests.ConnectionError as e:
        pytest.skip(f"Cannot reach upstream: {url} — {e}")
    except requests.exceptions.ChunkedEncodingError as e:
        # Response stream cut off mid-transfer — a network-level failure, not a schema
        # change, so always transient.
        pytest.skip(f"Upstream connection dropped mid-response: {url} — {e}")
    except json.JSONDecodeError as e:
        # Only skip on a genuinely empty body (upstream hiccup). A non-empty body that
        # fails to parse (e.g. the endpoint started returning CSV/HTML instead of JSON —
        # see issue #58 for a real occurrence) is a permanent format change, not a
        # transient failure, so let it raise and fail the test instead of masking it.
        doc = getattr(e, "doc", None) or ""
        if not doc.strip():
            pytest.skip(f"Upstream returned an empty body: {url} — {e}")
        if _is_taifex_csv_fallback(url, doc):
            # Narrow exception to the rule above, scoped to one host. A site-wide,
            # permanent switch to CSV would still fail: see
            # test_taifex_api.py::test_openapi_still_serves_json_for_some_endpoint.
            pytest.skip(f"{TAIFEX_OPENAPI_HOST} served CSV instead of JSON (transient): {url}")
        raise
```
**Read the full reference** for the exact `_is_taifex_csv_fallback` body, the `TAIFEX_OPENAPI_HOST` value, and
`gateway_or_skip` — port them alongside (they are part of the taxonomy). Do not paraphrase docstrings.

### §7.2 `tests/integration/conftest.py` — env gate (IF-R5)
```python
import os
import pytest

requires_finmind = pytest.mark.skipif(
    not os.environ.get("FINMIND_API_TOKEN"),
    reason="FINMIND_API_TOKEN not set — skipping live FinMind drift test",
)
```
(Extend with a shared live-client fixture only if a family test needs one; keep thin.)

### §7.3 drift test skeleton (per family; IF-B2 first does TWSE openapi)
```python
# follow-up B (integration gate) — live drift: TWSE openapi endpoints. Ported pattern from
# TWSEMCPServer/tests/tool_field_dependencies.py under design §1.
import pytest
from tests.integration.helpers import fetch_or_skip

# endpoint (full URL) -> required fields the bawan parser chain consumes.
# Worker derives from reference tool_field_dependencies.py + bawan parsers.
TWSE_OPENAPI_REQUIRED = {
    "https://openapi.twse.com.tw/v1/exchangeReport/TWT88U": ["Code", "Name"],  # illustrative
    # … one entry per drifted-checked endpoint …
}

@pytest.mark.integration
@pytest.mark.parametrize("url,required", sorted(TWSE_OPENAPI_REQUIRED.items()))
def test_required_fields_present(url, required):
    rows = fetch_or_skip(url)
    sample = rows[0] if isinstance(rows, list) and rows else rows
    assert isinstance(sample, dict), f"{url}: expected object rows, got {type(sample).__name__}"
    missing = [f for f in required if f not in sample]
    assert not missing, f"drift: {url} missing required fields {missing}"
```

### §7.4 FinMind / Anue gates (IF-B4)
- FinMind: decorate with `requires_finmind` (§7.2); fetch via the FinMind provider's live path with
  `FINMIND_API_TOKEN`; assert required fields. **Skip if env absent.**
- Anue: public — no gate; fetch `api.cnyes.com` live; assert required fields.

### §7.5 helper unit tests (IF-B1) — `tests/integration/test_helpers_unit.py`
These run **offline** (mocked; NOT `@pytest.mark.integration` — they test the skip/fail split without live network):
- `5xx` → `pytest.skip` (monkeypatch `fetch_json` to raise `requests.HTTPError` with a 503 response).
- `404` → raises (HTTPError with 404 propagates).
- `requests.ConnectionError` → skip.
- `ChunkedEncodingError` → skip.
- `JSONDecodeError` with empty `doc` → skip.
- `JSONDecodeError` with non-empty non-JSON `doc` (and not TAIFEX host) → raises.
- `_is_taifex_csv_fallback`: TAIFEX host + CSV first line → True; `{`/`[` first char → False; non-TAIFEX host → False.
Use `tests/helpers.py:scripted_server` or `monkeypatch`/`unittest.mock` to drive these. This is what verifies the
§0 HTTPError-emission question empirically.

## §8 Trace (family → test → task)

| family | test file | required-fields source | task |
|---|---|---|---|
| (helper) | `tests/integration/test_helpers_unit.py` | — (skip/fail split) | IF-B1 |
| TWSE openapi | `tests/integration/test_twse_openapi.py` | reference map + bawan parsers | IF-B2 |
| TWSE site / TPEx / MOPS / MIS / TDCC / NDC / CBC / SITCA / TAIFEX | `test_<family>.py` each | reference map + module fetch | IF-B3 |
| FinMind | `tests/integration/test_finmind.py` (env-gated) | provider contract | IF-B4 |
| Anue | `tests/integration/test_anue.py` | provider contract | IF-B4 |
| (close) | — | — | IF-B5 |

**CMoney: no row** — formally dropped (IF-R6); record in ledger + design.