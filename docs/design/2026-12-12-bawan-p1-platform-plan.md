# bawan P1 — Platform & Server Skeleton Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Stand up the `bawan-mcp` greenfield repo and deliver a runnable FastMCP server skeleton — symbol/module conventions, the tool-registration framework, the HTTP-resilience stack, and the platform utilities — so every `bawan.platform.*` spec node is implemented, unit/contract-tested, and traceable.

**Architecture:** Mirror the `maverick-mcp` package layout under a new top-level `bawan-mcp/` (its own git repo). All P1 code lives in `bawan/platform/` (every P1 spec id is `bawan.platform.*`; the cross-domain `server/` exposure directory is deferred to P2+). Data sources are hidden behind a `sources/` interface so unit/contract tests inject canned payloads and never hit a live API.

**Tech Stack:** Python 3.12+, FastMCP (`fastmcp==4.1.3`, the priority-reference TWSEMCPServer pin), `mcp>=2.3.0` (`mcp.types.ToolAnnotations`), `requests` (the sync HTTP stack), `starlette>=1.9.0` (`/health` route types), `python-dotenv` (`.env`), `pydantic` (arg validation); dev `pytest`, `ruff==0.17.1`; `uv` for env/deps. **Sync-stack decision:** tools are plain SYNC functions (FastMCP runs them in worker threads — node `bawan.platform.tool-decorators`), so all HTTP is sync `requests`, matching the priority reference TWSEMCPServer. maverick's async `httpx`-based `http-resilience` (node `bawan.platform.http-resilience`) is ported to SYNC signatures (`threading.Lock`, `time.sleep`, `requests.Session`).

**Spec:** `../../../docs/design/2026-12-12-bawan-implementation-design.md` (§5 layout, §5.3 test strategy, §7 gate) + the confirmed store at `../../../.wagui/stores/bawan/` (nodes `bawan.platform.*`, phase ①). Reference code (guide only; **spec wins on conflict**): `TWSEMCPServer/`, `maverick-mcp/`.

## Global Constraints

- **Repo:** new top-level `bawan-mcp/`, `git init`-ed as its own repo (`stock/` is not a repo). Every task commits (diffable gate evidence).
- **Layout:** `bawan-mcp/bawan/platform/` for P1 code; `bawan-mcp/tests/{unit,contract}/`; `bawan-mcp/pyproject.toml` (uv). Mirror maverick package layout.
- **id namespace:** every node id is `bawan.<domain>.<feature>[.<aspect>]`; `<domain>` ∈ {platform, marketdata, derivatives, chips, technical, screening, backtest, portfolio, research, prompts, evals} (design node `bawan.platform.module-architecture`). P1 = all `platform`.
- **Design conventions (nodes `bawan.platform.symbol-namespace` + `bawan.platform.module-architecture`):** cross-cutting concerns are design-decision nodes, not per-domain requirements; the module tree mirrors the intended architecture. These constrain structure — they carry no standalone runtime test.
- **Tests:** unit = domain logic on synthetic/canned data, **no live API**; contract = FastMCP tool registration/schema/input-validation/output-shape on canned payloads. `sources/` behind an interface; live adapters (TWSE official / FinMind / Anue / CMoney) are integration, **out of per-phase gate scope**.
- **Fidelity:** every implemented behavior traces to a confirmed spec node (trace matrix below); reference-code conflicts are written back to the store as `under_review`, never bypassed.
- **Gate (green-or-blocked, §7):** (1) `pytest` unit+contract all green (no live API); (2) fidelity trace complete; (3) no unresolved spec conflicts; (4) run artifacts + gate evidence committed. Any miss → **blocked**, stop and report.
- **Dep versions:** `fastmcp==4.1.3` (priority-ref TWSEMCPServer pin), `mcp>=2.3.0`, `requests>=2.32.4`, `starlette>=1.9.0`, `python-dotenv`, `pydantic`; dev `pytest`, `ruff==0.17.1`. Floors mirror the priority reference; recorded in `pyproject.toml`.
- **Messages:** user-facing tool errors are localized (Chinese), matching the spec nodes' exact strings (查無公司代號, 日期不存在, 日期/引數錯誤, offset out of range, etc.).
- **Two circuit breakers (FLAGGED for review):** the spec keeps BOTH `circuit-breaker` (node 2, from SYNC TWSEMCPServer `utils/circuit_breaker.py` — `Failure`/`check`/`success`/`failure`, per-site, rich block/HTML classification, used by `api-client`) AND `http-resilience` (node 6, from maverick `platform/http.py` — a SELF-CONTAINED `RateLimiter` + `CircuitBreaker` w/ `CircuitOpenError`/probe/half-open/generation). They are SEPARATE modules (`circuit_breaker.py` and `http.py`); each faithfully implements its node. `api-client` uses node 2's breaker; node 6 is general resilience infrastructure consumed in P2+. The plan does NOT silently merge them — if you prefer one unified breaker, that is a review-time spec change.
- **P1 server skeleton (phasing):** `server-assembly` (node 12) describes FULL domain wiring (MarketDataService injection, settings/engine/cache resolution), but those domains + `config`/`cache`/`db` are P2+/P3 nodes. P1 `build_server()` is a SKELETON: construct `FastMCP`, `register_all_tools` (framework, no domain tools yet), `/health` route. `server-app` implements `.env` load + arg parse + the `SystemExit(1)` wrapper (tested w/ a monkeypatched `build_server` that raises); real settings/`DATABASE_URL` validation is P3. Fidelity trace marks server-assembly PARTIAL in P1 (framework part), completed P2+.

## Review Focus

Failure modes the spec implies that no single node's happy-path test would catch — each is pinned to an owning task below:

1. **Impossible-but-well-formed dates** (e.g. `20261301`): the 8-digit pattern admits nonexistent Gregorian days → must reject with `日期不存在`, not silently pass. *(Task 9 — `calendar_date`.)*
2. **Out-of-range pagination / offset past the last page**: `limit<1`, `limit>max`, `offset<0`, or offset beyond the tail → localized `InvalidArgument` / "offset out of range", never a crash or silent empty. *(Task 2 — `pagination`/`formatters`.)*
3. **UTF-8 boundary truncation of Chinese replies**: a reply over the size cap must cut at a codepoint boundary and append the localized notice — no mojibake, no broken multibyte char. *(Task 8 — `response_limit`.)*
4. **Upstream failure classification**: 403/429+anti-scrape/5xx, empty body, and HTML-for-JSON all count as failures that open the breaker (`UpstreamUnavailable` w/ remaining cooldown, honoring `Retry-After`); a plain 4xx does not. *(Task 3 — `circuit_breaker`; Task 6 — `http`.)*
5. **Startup config failure**: missing `.env` is a silent no-op, but an invalid `DATABASE_URL`/bad settings must fail cleanly — one-line stderr message + `SystemExit(1)`, not a raw traceback. *(Task 12 — `app`.)*

## File Structure

All paths relative to `bawan-mcp/`.

**Created (source):**
- `pyproject.toml` — uv project; deps `fastmcp==4.1.3`, `mcp>=2.3.0`, `requests>=2.32.4`, `starlette>=1.9.0`, `python-dotenv`, `pydantic`; dev `pytest`, `ruff==0.17.1`; pytest config (markers: `offline`; default addopts runs unit-only).
- `.gitignore` — `__pycache__/`, `.venv/`, `*.egg-info/`, `.pytest_cache/`, `.ruff_cache/`.
- `bawan/__init__.py`, `bawan/platform/__init__.py` — package markers.
- `bawan/platform/errors.py` — shared exception hierarchy `InvalidArgument(ValueError)`, `UpstreamFormatError(ValueError)`, `DeadlineExceeded(TimeoutError)`, `UpstreamUnavailable(requests.exceptions.ConnectionError)`. The `platform/` layer must not import fastmcp, so these non-fastmcp exceptions are what the tool layer (`decorators`) maps to `ToolError` *(shared; backs pagination, circuit-breaker, deadline, tool-decorators, tool-factory)*
- `bawan/platform/date_helper.py` — `taipei_today()` *(date-helper)*
- `bawan/platform/pagination.py` — `Page`/`Paged` frozen dataclasses (validation lives in `Page.__post_init__`: `limit`∈[1,max_limit], `offset`≥0 → `InvalidArgument`; `take`/`past_end`/`out_of_range`/`span`/`more`) *(pagination)*
- `bawan/platform/formatters.py` — `format_list_response(...)`, `cap_rows(...)` *(formatters)*
- `bawan/platform/circuit_breaker.py` — `CircuitBreaker` + `UpstreamUnavailable` *(circuit-breaker)*
- `bawan/platform/deadline.py` — `time_budget(...)`, `request_timeout(...)` *(deadline)*
- `bawan/platform/http_transport.py` — `new_site_session(...)`, site TLS policy, Retry-After cap *(http-transport)*
- `bawan/platform/http.py` — `acquire`, `call`, `request_resilient`, `request_with_retry` *(http-resilience)*
- `bawan/platform/api_client.py` — `fetch_bytes`, `fetch_json`, `fetch_data`, `fetch_company_data`, `fetch_latest_market_data` + cache *(api-client)*
- `bawan/platform/structured.py` — `structured_reply(...)` *(structured-output)*
- `bawan/platform/response_limit.py` — `response_limit(...)` *(response-limit)*
- `bawan/platform/decorators.py` — `handle_api_errors` / `wrapper` *(tool-decorators)*
- `bawan/platform/params.py` — `calendar_date(...)` *(tool-params)*
- `bawan/platform/validation.py` — `on_call_tool` middleware *(tool-validation)*
- `bawan/platform/factory.py` — `create_company_tool`, `create_list_tool`, `render`, `tool_fn` *(tool-factory)*
- `bawan/platform/registry.py` — `enabled_sources`, `register_all_tools`, `register`, `source_tags`, `ToolRegistrar` *(tool-registry)*
- `bawan/platform/server.py` — `build_server(...)`, `/health` route *(server-assembly + server-health)*
- `bawan/platform/app.py` — `main`, `parse_args`, `load_env_file` *(server-app)*

**Created (tests):** `tests/conftest.py` (offline marker + `block_network` autouse fixture); `tests/unit/test_<module>.py` per module above; `tests/contract/test_tool_registration.py`, `tests/contract/test_server_skeleton.py`.

**Deferred (not P1):** `bawan/server/` (cross-domain tool exposure), `bawan/sources/` live adapters, `bawan/market_data/` etc. — P2+.

## Fidelity Trace Matrix (spec node → task → test)

| Spec node | Task | Test file |
|---|---|---|
| `bawan.platform.date-helper` | 2 | `tests/unit/test_date_helper.py` |
| `bawan.platform.pagination` | 2 | `tests/unit/test_pagination.py` |
| `bawan.platform.formatters` | 2 | `tests/unit/test_formatters.py` |
| `bawan.platform.circuit-breaker` | 3 | `tests/unit/test_circuit_breaker.py` |
| `bawan.platform.deadline` | 4 | `tests/unit/test_deadline.py` |
| `bawan.platform.http-transport` | 5 | `tests/unit/test_http_transport.py` |
| `bawan.platform.http-resilience` | 6 | `tests/unit/test_http.py` |
| `bawan.platform.api-client` | 7 | `tests/unit/test_api_client.py` |
| `bawan.platform.structured-output` | 8 | `tests/unit/test_structured.py` |
| `bawan.platform.response-limit` | 8 | `tests/unit/test_response_limit.py` |
| `bawan.platform.tool-decorators` | 8 | `tests/unit/test_decorators.py` |
| `bawan.platform.tool-params` | 9 | `tests/unit/test_params.py` |
| `bawan.platform.tool-validation` | 9 | `tests/unit/test_validation.py` |
| `bawan.platform.tool-factory` | 10 | `tests/unit/test_factory.py` |
| `bawan.platform.tool-registry` | 11 | `tests/contract/test_tool_registration.py` |
| `bawan.platform.server-health` | 12 | `tests/contract/test_server_skeleton.py` |
| `bawan.platform.server-assembly` | 12 | `tests/contract/test_server_skeleton.py` |
| `bawan.platform.server-app` | 12 | `tests/unit/test_app.py` |
| `bawan.platform.symbol-namespace` | — (convention) | enforced via id/module layout |
| `bawan.platform.module-architecture` | — (convention) | enforced via id/module layout |

---
## Tasks

Each task is TDD: write the failing test → run it (expect FAIL) → implement → run it (expect PASS) → commit. Run every test command from the `bawan-mcp/` directory. All tests run under the Task-1 offline harness (`block_network` autouse fixture blocks any non-localhost `requests` call), so no task may reach a live API.

### Task 1: Repo scaffold & offline test harness

**Files:**
- Create: `bawan-mcp/pyproject.toml`
- Create: `bawan-mcp/.gitignore`
- Create: `bawan-mcp/bawan/__init__.py`
- Create: `bawan-mcp/bawan/platform/__init__.py`
- Create: `bawan-mcp/tests/conftest.py`
- Test: `bawan-mcp/tests/unit/test_scaffold.py`

**Interfaces:**
- Consumes: nothing (first task).
- Produces: importable package `bawan.platform`; a pytest harness with an `offline` marker and a global autouse `block_network` fixture (monkeypatches `requests.Session.request`, allows only hosts `127.0.0.1`/`localhost`/`::1`, else raises `AssertionError("blocked live network call …")`); a `git` repo. Every later task imports from `bawan.platform.*` and runs under this harness.

- [ ] **Step 1: Write the failing test**

```python
# bawan-mcp/tests/unit/test_scaffold.py
import pytest


def test_bawan_platform_is_importable():
    import bawan  # noqa: F401
    import bawan.platform  # noqa: F401


def test_offline_harness_blocks_live_network():
    import requests
    with pytest.raises(AssertionError, match="blocked live network"):
        requests.get("https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/unit/test_scaffold.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'bawan'` (package not yet created).

- [ ] **Step 3: Create the scaffold**

`pyproject.toml`:
```toml
[project]
name = "bawan-mcp"
version = "0.1.0"
description = "Bawan MCP server — TW financial-data tools"
requires-python = ">=3.12"
dependencies = [
    "fastmcp==4.1.3",
    "mcp>=2.3.0",
    "requests>=2.32.4",
    "starlette>=1.9.0",
    "python-dotenv",
    "pydantic",
]

[project.optional-dependencies]
dev = ["pytest", "ruff==0.17.1"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["bawan"]

[tool.pytest.ini_options]
testpaths = ["tests"]
markers = ["offline: unit/contract test that must not hit a live API"]
addopts = "-m 'not integration'"

[tool.ruff]
line-length = 100
target-version = "py312"
```

`.gitignore`: `__pycache__/`, `.venv/`, `*.egg-info/`, `.pytest_cache/`, `.ruff_cache/`, `dist/`, `.env`.

`bawan/__init__.py` and `bawan/platform/__init__.py`: empty package markers (may hold a docstring only).

`tests/conftest.py`:
```python
from urllib.parse import urlparse

import pytest
import requests

_ALLOWED_HOSTS = {"127.0.0.1", "localhost", "::1"}


def pytest_configure(config):
    config.addinivalue_line(
        "markers", "offline: unit/contract test that must not hit a live API"
    )


@pytest.fixture(autouse=True)
def block_network(monkeypatch):
    original = requests.Session.request

    def guarded(self, method, url, *args, **kwargs):
        host = urlparse(url).hostname or ""
        if host not in _ALLOWED_HOSTS:
            raise AssertionError(f"blocked live network call to {url} in offline tests")
        return original(self, method, url, *args, **kwargs)

    monkeypatch.setattr(requests.Session, "request", guarded)
    yield
```

Then install the env: Run `uv sync --extra dev`. Expected: resolves and installs `fastmcp==4.1.3` et al.

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/unit/test_scaffold.py -v`
Expected: 2 passed.

- [ ] **Step 5: Commit**

```bash
cd bawan-mcp && git init
git add -A && git commit -m "chore: scaffold bawan-mcp repo with offline test harness"
```

---

### Task 2: Shared errors & base utilities (date-helper, pagination, formatters)

**Files:**
- Create: `bawan/platform/errors.py`
- Create: `bawan/platform/date_helper.py`
- Create: `bawan/platform/pagination.py`
- Create: `bawan/platform/formatters.py`
- Test: `bawan-mcp/tests/unit/test_errors.py`, `tests/unit/test_date_helper.py`, `tests/unit/test_pagination.py`, `tests/unit/test_formatters.py`

**Interfaces:**
- Consumes: Task-1 harness.
- Produces:
  - `errors.py`: `InvalidArgument(ValueError)`, `UpstreamFormatError(ValueError)`, `DeadlineExceeded(TimeoutError)`, `UpstreamUnavailable(requests.exceptions.ConnectionError)`.
  - `date_helper.py`: `taipei_today() -> datetime` (midnight today at UTC+8).
  - `pagination.py`: `@dataclass(frozen) Page(limit:int, offset:int=0, max_limit:int|None=None)` — `__post_init__` raises `InvalidArgument` when `limit<1` or (`max_limit` set and `limit>max_limit`) or `offset<0`; `.take(rows:Sequence[T]) -> Paged[T]`. `@dataclass(frozen) Paged(Generic[T])(rows:List[T], total:int, offset:int, limit:int)` — `.past_end -> bool`, `.out_of_range(data_type:str) -> str`, `.span(unit='筆') -> str`, `.more(unit='筆') -> str`.
  - `formatters.py`: constants `DEFAULT_DISPLAY_LIMIT = 50`, `MSG_NO_MATCHING_DATA = "查無符合條件的{data_type}。"`, `MSG_TOTAL_RECORDS = "共有 {count} 筆{data_type}："`, `MSG_OFFSET_OUT_OF_RANGE = "offset={offset} 已超出範圍，{data_type}共 {count} 筆。"`; `format_list_response(data:Sequence[T], data_type:str, formatter:Callable[[T],str]|None=None, limit:int=50, offset:int=0) -> str`; `cap_rows(rows:List[Any], limit:int, hint:str="請縮小查詢範圍") -> tuple[List[Any], str]`.

- [ ] **Step 1: Write the failing tests**

```python
# tests/unit/test_errors.py
from bawan.platform.errors import (
    DeadlineExceeded, InvalidArgument, UpstreamFormatError, UpstreamUnavailable,
)
import requests.exceptions


def test_exception_hierarchy():
    assert issubclass(InvalidArgument, ValueError)
    assert issubclass(UpstreamFormatError, ValueError)
    assert issubclass(DeadlineExceeded, TimeoutError)
    assert issubclass(UpstreamUnavailable, requests.exceptions.ConnectionError)
```

```python
# tests/unit/test_date_helper.py
from datetime import datetime, timezone, timedelta
from bawan.platform.date_helper import taipei_today


def test_taipei_today_is_midnight_at_utc_plus_8():
    now = taipei_today()
    assert now.utcoffset() == timedelta(hours=8)
    assert (now.hour, now.minute, now.second) == (0, 0, 0)
```

```python
# tests/unit/test_pagination.py
import pytest
from bawan.platform.errors import InvalidArgument
from bawan.platform.pagination import Page


def test_page_rejects_limit_below_one():
    with pytest.raises(InvalidArgument, match="limit 必須介於"):
        Page(limit=0)


def test_page_rejects_offset_negative():
    with pytest.raises(InvalidArgument, match="offset 不可為負數"):
        Page(limit=10, offset=-1)


def test_page_take_slices_rows():
    paged = Page(limit=2).take(list(range(5)))
    assert paged.rows == [0, 1]
    assert paged.total == 5


def test_page_past_end_when_offset_skips_all():
    paged = Page(limit=10, offset=99).take([1, 2, 3])
    assert paged.past_end
    assert "已超出範圍" in paged.out_of_range("股票")
```

```python
# tests/unit/test_formatters.py
from bawan.platform.formatters import format_list_response, cap_rows


def test_format_list_response_empty_returns_no_matching():
    assert format_list_response([], "股票") == "查無符合條件的股票。"


def test_format_list_response_renders_header_and_rows():
    out = format_list_response([{"code": "2330", "name": "臺積電"}], "股票")
    assert "共有 1 筆股票：" in out
    assert "2330" in out


def test_cap_rows_appends_note_only_when_dropped():
    kept, note = cap_rows(list(range(3)), limit=10)
    assert note == ""
    kept, note = cap_rows(list(range(10)), limit=3)
    assert kept == [0, 1, 2]
    assert "僅顯示前 3 筆" in note
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/unit/test_errors.py tests/unit/test_date_helper.py tests/unit/test_pagination.py tests/unit/test_formatters.py -v`
Expected: FAIL — `ModuleNotFoundError` for each new module.

- [ ] **Step 3: Implement**

`errors.py`: the four exception classes exactly as in the Interfaces block (copy the reference docstrings' intent: `InvalidArgument` = a bad caller argument; `UpstreamFormatError` = unrecognized upstream shape; `DeadlineExceeded` = a time budget ran out; `UpstreamUnavailable` = a site's circuit is open). No fastmcp import.

`date_helper.py`: `_TAIPEI = timezone(timedelta(hours=8))`; `taipei_today()` returns `datetime.now(_TAIPEI).replace(hour=0, minute=0, second=0, microsecond=0)`.

`pagination.py`: port the reference `Page`/`Paged` verbatim (exact Chinese in the `InvalidArgument` messages and `span`/`more`/`out_of_range` strings, from the reference `utils/pagination.py` + `utils/constants.py`). `MSG_OFFSET_OUT_OF_RANGE` is imported from `formatters.py` (or a shared constants location — see note).

`formatters.py`: implement `format_list_response` and `cap_rows` plus the private default formatter `format_properties_with_values_multiline(item) -> str` (joins `f"{key}: {value}"` lines). Use the exact constants above. `format_list_response` logic: empty→`MSG_NO_MATCHING_DATA`; else `Page(limit,offset).take(data)`, `past_end`→`out_of_range(data_type)`, else header `MSG_TOTAL_RECORDS` + `（span）` when span non-empty, rows, then `more()` footer.

> **Note:** the reference keeps `MSG_OFFSET_OUT_OF_RANGE` in `utils/constants.py` while `MSG_NO_MATCHING_DATA`/`MSG_TOTAL_RECORDS`/`DEFAULT_DISPLAY_LIMIT` are also in constants. For bawan, co-locate all four string constants in `formatters.py` (single source) and import `MSG_OFFSET_OUT_OF_RANGE` into `pagination.py` from there. This keeps P1 free of a separate `constants.py` (a `config`-backed constants module arrives in P3).

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/unit/test_errors.py tests/unit/test_date_helper.py tests/unit/test_pagination.py tests/unit/test_formatters.py -v`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add bawan/platform/errors.py bawan/platform/date_helper.py bawan/platform/pagination.py bawan/platform/formatters.py tests/unit/test_errors.py tests/unit/test_date_helper.py tests/unit/test_pagination.py tests/unit/test_formatters.py
git commit -m "feat(platform): shared errors, date-helper, pagination, formatters"
```

---

### Task 3: Circuit breaker (SYNC)

**Files:**
- Create: `bawan/platform/circuit_breaker.py`
- Test: `bawan-mcp/tests/unit/test_circuit_breaker.py`

**Interfaces:**
- Consumes: `errors.UpstreamUnavailable` (Task 2).
- Produces (`bawan.platform.circuit_breaker`): `BLOCK_PAGE_MARKERS = (b"FOR SECURITY REASONS",)`; `BLOCKED_STATUSES = frozenset({403, 429})`; `@dataclass(frozen) Failure(reason:str, blocked:bool=False, retry_after:float=0.0)`; `is_timeout(exc) -> bool`; `failure_of_exception(exc) -> Failure | None`; `failure_of_response(status:int, content:bytes, expect_json:bool, headers) -> Failure | None`; `class CircuitBreaker(threshold=3, cooldown=30, max_cooldown=600, clock=time.monotonic)` with `.check(site)`, `.success(site)`, `.failure(site, failure:Failure)`. `check(site)` raises `UpstreamUnavailable` while the site's circuit is open. Thread-safe (a `threading.Lock`). SYNC.

- [ ] **Step 1: Write the failing tests**

```python
# tests/unit/test_circuit_breaker.py
import pytest
from bawan.platform.circuit_breaker import (
    CircuitBreaker, Failure, failure_of_response, is_timeout,
)
from bawan.platform.errors import UpstreamUnavailable


def test_429_classified_blocked():
    f = failure_of_response(429, b"", expect_json=False, headers={})
    assert f is not None and f.blocked


def test_5xx_is_failure():
    assert failure_of_response(503, b"", expect_json=False, headers={}) is not None


def test_plain_4xx_is_not_failure():
    assert failure_of_response(404, b"nope", expect_json=False, headers={}) is None


def test_html_instead_of_json_is_failure():
    assert failure_of_response(200, b"<html>", expect_json=True, headers={}) is not None


def test_breaker_opens_after_threshold_and_check_raises():
    clock = [0.0]
    cb = CircuitBreaker(threshold=2, cooldown=30, clock=lambda: clock[0])
    for _ in range(2):
        cb.failure("twse", Failure("boom", blocked=True))
    with pytest.raises(UpstreamUnavailable):
        cb.check("twse")


def test_success_resets_failure_count():
    cb = CircuitBreaker(threshold=3)
    cb.failure("x", Failure("e"))
    cb.success("x")  # resets; a later single failure must not open
    cb.failure("x", Failure("e"))
    cb.check("x")  # still closed → no raise
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/unit/test_circuit_breaker.py -v`
Expected: FAIL — `ModuleNotFoundError: bawan.platform.circuit_breaker`.

- [ ] **Step 3: Implement**

Port the reference `utils/circuit_breaker.py` to SYNC. Key behaviors pinned by the tests: `failure_of_response` returns `None` for plain 4xx (not in `BLOCKED_STATUSES`, not ≥500), a `Failure(blocked=True)` for 403/429, a `Failure` for ≥500, and a `Failure` when `expect_json` and the body is HTML/empty/block-marked. `CircuitBreaker.failure` opens the circuit when `failure.blocked` OR the trip count reaches `threshold`; `check` raises `UpstreamUnavailable` (message includes remaining cooldown) while open; `success` pops the site's failure state. Cooldown grows `min(max_cooldown, max(cooldown * 2**trips, retry_after))`. Keep the reference's exact classification order.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/unit/test_circuit_breaker.py -v`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add bawan/platform/circuit_breaker.py tests/unit/test_circuit_breaker.py
git commit -m "feat(platform): sync circuit breaker with block/HTML classification"
```

---

### Task 4: Request deadline / time budget

**Files:**
- Create: `bawan/platform/deadline.py`
- Test: `bawan-mcp/tests/unit/test_deadline.py`

**Interfaces:**
- Consumes: `errors.DeadlineExceeded` (Task 2).
- Produces (`bawan.platform.deadline`): `@contextmanager time_budget(seconds:float, hint:str="請稍後再試")`; `request_timeout(timeout:float) -> tuple[float, bool]` (raises `DeadlineExceeded` when the budget is already spent; returns `(effective_timeout, was_shortened)`); `budget_exceeded() -> DeadlineExceeded`. Budget is carried in a `ContextVar`; a nested `time_budget` never extends the outer one.

- [ ] **Step 1: Write the failing tests**

```python
# tests/unit/test_deadline.py
import time
import pytest
from bawan.platform.deadline import time_budget, request_timeout, budget_exceeded
from bawan.platform.errors import DeadlineExceeded


def test_request_timeout_returns_full_when_budget_large():
    with time_budget(30):
        left, shortened = request_timeout(5)
        assert left > 0 and shortened is False


def test_request_timeout_shortened_when_budget_smaller():
    with time_budget(2):
        left, shortened = request_timeout(30)
        assert shortened is True and left <= 2


def test_request_timeout_raises_when_budget_spent():
    with time_budget(0.0):
        time.sleep(0.01)
        with pytest.raises(DeadlineExceeded):
            request_timeout(5)


def test_nested_budget_never_extends():
    with time_budget(10):
        with time_budget(60):  # outer (10) still governs
            left, _ = request_timeout(5)
            assert left <= 10
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/unit/test_deadline.py -v`
Expected: FAIL — `ModuleNotFoundError: bawan.platform.deadline`.

- [ ] **Step 3: Implement**

Port the reference `utils/deadline.py`. `_Budget(seconds, end, hint, requests=0)` in a `ContextVar`. `time_budget` computes `end = min(outer_end, now + seconds)` when a budget is already active (never extends). `request_timeout(timeout)`: raise `budget_exceeded()` if `now >= end`; else return `(min(timeout, end - now), (end - now) < timeout)`. `budget_exceeded()` returns `DeadlineExceeded(hint)`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/unit/test_deadline.py -v`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add bawan/platform/deadline.py tests/unit/test_deadline.py
git commit -m "feat(platform): request deadline time-budget with contextvar nesting"
```

---

### Task 5: HTTP transport (session, retries, TLS policy)

**Files:**
- Create: `bawan/platform/http_transport.py`
- Test: `bawan-mcp/tests/unit/test_http_transport.py`

**Interfaces:**
- Consumes: nothing from earlier platform tasks beyond the harness (uses `requests`/`urllib3`).
- Produces (`bawan.platform.http_transport`): `NON_STRICT_X509_SITES = frozenset({"cbc.gov.tw"})`; `RETRY_BACKOFF_FACTOR = 1.0`; `RETRY_JITTER = 0.5`; `class UpstreamRetry(Retry)` with `.get_backoff_time()` and `.increment(...)`; `upstream_retry() -> UpstreamRetry`; `class _NonStrictX509Adapter(requests.adapters.HTTPAdapter)`; `new_site_session(site:str, verify:bool=True) -> requests.Session`.

- [ ] **Step 1: Write the failing tests**

```python
# tests/unit/test_http_transport.py
import pytest
from requests.adapters import HTTPAdapter
from urllib3.exceptions import MaxRetryError
from bawan.platform.http_transport import (
    UpstreamRetry, upstream_retry, new_site_session,
    _NonStrictX509Adapter, NON_STRICT_X509_SITES,
)


class _Resp:
    """Minimal fake: UpstreamRetry.increment reads only .headers."""

    def __init__(self, headers):
        self.headers = headers


def test_upstream_retry_caps_large_retry_after():
    r = upstream_retry()
    resp = _Resp({"Retry-After": "9999"})
    with pytest.raises(MaxRetryError):
        # Retry-After far beyond MAX_RETRY_AFTER (10.0) must not be honored.
        r.increment(method="GET", url="https://x/", response=resp, _pool=None, _stacktrace=None)


def test_upstream_retry_get_backoff_time_respects_min():
    r = upstream_retry()
    # MIN_BACKOFF = 1.0 floor even when super() would return less.
    assert r.get_backoff_time() >= 1.0


def test_new_site_session_mounts_retry_adapter():
    s = new_site_session("twse")
    adapter = s.adapters["https://"]
    assert isinstance(adapter, HTTPAdapter)
    assert isinstance(adapter.max_retries, UpstreamRetry)


def test_cbc_verify_true_mounts_non_strict_adapter():
    cbc = new_site_session("cbc.gov.tw", verify=True)
    assert isinstance(cbc.adapters["https://"], _NonStrictX509Adapter)


def test_cbc_verify_false_uses_plain_adapter():
    cbc = new_site_session("cbc.gov.tw", verify=False)
    assert not isinstance(cbc.adapters["https://"], _NonStrictX509Adapter)


def test_non_strict_site_set_contains_cbc():
    assert "cbc.gov.tw" in NON_STRICT_X509_SITES
```

> `UpstreamRetry.increment` reads only `response.headers`, so the `_Resp` fake above pins the Retry-After cap without a live socket. `new_site_session` mounts one adapter instance on both `https://` and `http://`, so the TLS-policy assertions inspect `session.adapters["https://"]`.

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/unit/test_http_transport.py -v`
Expected: FAIL — `ModuleNotFoundError: bawan.platform.http_transport`.

- [ ] **Step 3: Implement**

Port the reference `utils/http_transport.py`. `UpstreamRetry(Retry)` with `MIN_BACKOFF = 1.0`, `MAX_RETRY_AFTER = 10.0`: `get_backoff_time()` = `max(MIN_BACKOFF, super().get_backoff_time())`; `increment(method, url, response, error, *args, **kwargs)` raises `MaxRetryError` when the response's `Retry-After` exceeds `MAX_RETRY_AFTER`, else delegates to `super().increment(...)`. `upstream_retry()` builds `UpstreamRetry(total=2, connect=2, read=0, status=2, status_forcelist=(502, 503, 504), allowed_methods={"GET", "POST"}, backoff_factor=RETRY_BACKOFF_FACTOR, backoff_jitter=RETRY_JITTER, respect_retry_after_header=True, raise_on_status=False)`. `_NonStrictX509Adapter` disables strict cert verification. `new_site_session(site, verify=True)` returns a pooled `requests.Session` with the `UpstreamRetry` mounted on http/https, and `_NonStrictX509Adapter` only when `verify and site in NON_STRICT_X509_SITES`. The test defines a minimal `_Resp` fake (exposing only `.headers`), which is all `UpstreamRetry.increment` reads.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/unit/test_http_transport.py -v`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add bawan/platform/http_transport.py tests/unit/test_http_transport.py
git commit -m "feat(platform): http transport with retry-after cap and site TLS policy"
```

---

### Task 6: HTTP resilience (rate limit + breaker, SYNC port of maverick)

**Files:**
- Create: `bawan/platform/http.py`
- Test: `bawan-mcp/tests/unit/test_http.py`

**Interfaces:**
- Consumes: `requests` (sync). This is the SYNC port of maverick's async `platform/http.py`.
- Produces (`bawan.platform.http`): `_DEFAULT_RETRY_STATUSES = frozenset({429, 500, 502, 503, 504})`; `class CircuitOpenError(name:str, seconds_until_half_open:float)`; `class CircuitBreaker(name:str, settings)` with `.state` property (`"closed"|"open"|"half_open"`), `.reset()`, `.call(fn, *args, **kwargs)` (SYNC); `get_breaker(name:str, settings=None) -> CircuitBreaker`; `reset_breakers()`; `class RateLimiter(rate_per_second:float, burst:int|None=None)` with `.acquire()`; `request_with_retry(client, method, url, *, retries:int, backoff_base:float, retry_statuses, **kwargs) -> requests.Response`; `request_resilient(name, client, method, url, *, settings=None, retry_statuses=None, **kwargs) -> requests.Response`. Default settings values (passed explicitly in P1; a `config`-backed `HttpSettings` arrives in P3): `timeout=20, retries=3, backoff_base=0.3, rate=5.0, breaker_threshold=5, recovery=60`.

- [ ] **Step 1: Write the failing tests**

```python
# tests/unit/test_http.py
import time
import pytest
import requests
from bawan.platform.http import (
    CircuitBreaker, CircuitOpenError, RateLimiter, reset_breakers,
    request_with_retry,
)


def test_rate_limiter_acquire_blocks_on_deficit():
    rl = RateLimiter(rate_per_second=10, burst=1)
    rl.acquire()  # first is free
    start = time.monotonic()
    rl.acquire()  # must wait ~0.1s for a token
    assert time.monotonic() - start >= 0.05


def test_breaker_opens_then_raises_circuit_open():
    reset_breakers()
    # settings stub with breaker_threshold / recovery
    cb = CircuitBreaker("x", _Settings(threshold=1, recovery=60))
    with pytest.raises(CircuitOpenError):
        for _ in range(2):
            cb.call(_always_fails)


def test_request_with_retry_retries_on_503():
    calls = {"n": 0}
    def fake_send(request, **kwargs):
        calls["n"] += 1
        return _Resp(status=503 if calls["n"] < 3 else 200)
    resp = request_with_retry(_Client(fake_send), "GET", "https://x/",
                              retries=3, backoff_base=0.0, retry_statuses=(503,))
    assert resp.status_code == 200
    assert calls["n"] == 3
```

Provide `_Settings`, `_always_fails`, `_Resp`, `_Client` helpers in the test file (a `_Client.send`-style callable so `request_with_retry` can be driven without a live socket; `block_network` keeps any real host blocked).

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/unit/test_http.py -v`
Expected: FAIL — `ModuleNotFoundError: bawan.platform.http`.

- [ ] **Step 3: Implement**

Port maverick `platform/http.py` to SYNC: replace `asyncio.Lock`→`threading.Lock`, `await asyncio.sleep`→`time.sleep`, `httpx`→`requests`. `CircuitBreaker.call` implements CLOSED/OPEN/HALF_OPEN under the lock: OPEN→raise `CircuitOpenError(name, seconds_until_half_open)`; HALF_OPEN admits exactly one probe (probe failure re-opens); `failure_count >= threshold` opens with `recovery` cooldown; success closes. `RateLimiter.acquire` is a token bucket that sleeps the deficit. `request_with_retry` retries on transport errors and `retry_statuses` with exponential backoff `backoff_base * 2**attempt`. `request_resilient` wraps rate-limit + breaker around `request_with_retry`. Keep the reference's breaker-generation semantics.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/unit/test_http.py -v`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add bawan/platform/http.py tests/unit/test_http.py
git commit -m "feat(platform): sync http resilience (rate limiter + breaker)"
```

---

### Task 7: API client (fetch + cache + breaker + deadline wiring)

**Files:**
- Create: `bawan/platform/api_client.py`
- Create: `bawan-mcp/tests/helpers.py`
- Test: `bawan-mcp/tests/unit/test_api_client.py`

**Interfaces:**
- Consumes: `circuit_breaker.CircuitBreaker`/`Failure` (Task 3), `http_transport.new_site_session`/`upstream_retry` (Task 5), `deadline.time_budget`/`request_timeout` (Task 4), `errors` (Task 2).
- Produces (`bawan.platform.api_client`): `class TWSEAPIClient(base_url:str, user_agent:str, request_interval:float=0.5, verify_ssl:bool=True, cache_ttl:int=60, breaker:Optional[CircuitBreaker]=None)`; `.get_instance()` classmethod singleton; `.fetch_data(endpoint:str, timeout:float=30) -> list` (rows as dicts); `.fetch_company_data(endpoint:str, code:str, timeout:float=30) -> dict | None`; `.fetch_latest_market_data(endpoint:str, count:int|None=None, timeout:float=30) -> list` (the tail `data[-count:]`); `.fetch_json(url, params=None, timeout=30, headers=None, json_body=None, cache_ttl=0) -> Any`; `.fetch_bytes(url, data=None, params=None, headers=None, timeout=30, method="GET", cache_ttl=0, session=None) -> bytes`. `APIConfig`: `BASE_URL="https://openapi.twse.com.tw/v1"`, `REQUEST_INTERVAL=0.5`, `DEFAULT_TIMEOUT=30.0`, `CACHE_TTL=60`, `BREAKER_FAILURES=3`, `BREAKER_COOLDOWN=30`, `BREAKER_MAX_COOLDOWN=600`.

- [ ] **Step 1: Write the failing tests**

First add a canned-server helper (localhost is allowed by `block_network`):

```python
# bawan-mcp/tests/helpers.py
import contextlib
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


@contextlib.contextmanager
def scripted_server(*responses):
    """A 127.0.0.1 ThreadingHTTPServer that returns the given bodies in order.

    Each response is a tuple (status, body:bytes, content_type). Context manager
    yielding (base_url, server)."""
    state = {"i": 0, "responses": list(responses)}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            status, body, ctype = state["responses"][min(state["i"], len(state["responses"]) - 1)]
            state["i"] += 1
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield_base = f"http://127.0.0.1:{srv.server_address[1]}"
    try:
        yield yield_base, srv
    finally:
        srv.shutdown()
```

```python
# tests/unit/test_api_client.py
import json
import pytest
from bawan.platform.api_client import TWSEAPIClient
from tests.helpers import scripted_server


def test_fetch_company_data_returns_matching_row():
    body = json.dumps([{"公司代號": "2330", "公司名稱": "臺積電"},
                       {"公司代號": "2317", "公司名稱": "鴻海"}]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        row = client.fetch_company_data("/companies", "2330")
        assert row["公司名稱"] == "臺積電"


def test_fetch_company_data_returns_none_when_no_match():
    body = json.dumps([{"公司代號": "2317"}]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        assert client.fetch_company_data("/companies", "9999") is None


def test_fetch_latest_market_data_returns_tail():
    body = json.dumps(list(range(10))).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        assert client.fetch_latest_market_data("/x", count=3) == [7, 8, 9]
```

> `scripted_server` is decorated with `@contextlib.contextmanager`, so `with scripted_server(...) as (base, _srv):` works directly in tests (no separate fixture wiring). Keep it localhost-only so `block_network` permits it.

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/unit/test_api_client.py -v`
Expected: FAIL — `ModuleNotFoundError: bawan.platform.api_client`.

- [ ] **Step 3: Implement**

Port the reference `utils/api_client.py` (SYNC, `requests`). Wire in: a `CircuitBreaker` (node 3) checked before each send, `request_timeout` (node 4) to cap per-request timeouts, `new_site_session`/`upstream_retry` (node 5) for transport, and an in-memory TTL cache keyed by URL honoring `cache_ttl`. `fetch_company_data` scans for the first row whose `公司代號`/`Code`/`權證代號` equals `code`, else `None`. `fetch_latest_market_data` returns `data[-count:]` when `count` set. `fetch_json`/`fetch_bytes` are the low-level primitives (`fetch_data` builds on `fetch_json`). Respect `request_interval` between calls (a `time.sleep`).

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/unit/test_api_client.py -v`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add bawan/platform/api_client.py tests/helpers.py tests/unit/test_api_client.py
git commit -m "feat(platform): TWSE API client with cache, breaker, and deadline wiring"
```

---

### Task 8: Structured output, response limit, error-mapping decorator

**Files:**
- Create: `bawan/platform/structured.py`
- Create: `bawan/platform/response_limit.py`
- Create: `bawan/platform/decorators.py`
- Test: `bawan-mcp/tests/unit/test_structured.py`, `tests/unit/test_response_limit.py`, `tests/unit/test_decorators.py`

**Interfaces:**
- Consumes: `errors.InvalidArgument` (Task 2), `fastmcp` (`ToolResult`, `ToolError`), `pydantic`.
- Produces:
  - `structured.py`: `_adapter(result_type)` (a `@lru_cache`d `pydantic.TypeAdapter`); `output_schema(result_type) -> dict` (compressed, titles pruned); `structured_reply(text:str, result) -> fastmcp.tools.ToolResult` (`content=text`, `structured_content` = the dumped model).
  - `response_limit.py`: `response_limit(max_size:int, tools=None) -> ResponseLimitingMiddleware` (from `fastmcp.server.middleware.response_limiting`; `truncation_suffix` = `MSG_RESPONSE_TRUNCATED`; text tools only).
  - `decorators.py`: `MSG_QUERY_FAILED = "查詢失敗: {error}"`; `handle_api_errors(use_code_param:bool=False)` decorator factory whose inner `wrapper(*args, **kwargs)` lets `ToolError` pass, maps `InvalidArgument`→`ToolError(str(e))` (message unchanged, no 查詢失敗 prefix), and any other exception→log + `ToolError(MSG_QUERY_FAILED.format(error=str(e)))`.

- [ ] **Step 1: Write the failing tests**

```python
# tests/unit/test_structured.py
from pydantic import BaseModel
from bawan.platform.structured import output_schema, structured_reply


class Quote(BaseModel):
    code: str
    price: int


def test_output_schema_is_a_dict_without_titles():
    schema = output_schema(Quote)
    assert isinstance(schema, dict)
    assert "title" not in schema


def test_structured_reply_carries_text_and_structured_content():
    out = structured_reply("ok", Quote(code="2330", price=1000))
    assert out.content == "ok"
    assert out.structured_content == {"code": "2330", "price": 1000}
```

```python
# tests/unit/test_decorators.py
import pytest
from fastmcp.exceptions import ToolError
from bawan.platform.decorators import handle_api_errors
from bawan.platform.errors import InvalidArgument


@handle_api_errors()
def bad():
    raise InvalidArgument("引數錯誤")


@handle_api_errors()
def boom():
    raise RuntimeError("upstream down")


def test_invalid_argument_maps_to_tool_error_without_prefix():
    with pytest.raises(ToolError) as ei:
        bad()
    assert "引數錯誤" in str(ei.value)
    assert "查詢失敗" not in str(ei.value)


def test_other_exception_maps_to_query_failed():
    with pytest.raises(ToolError) as ei:
        boom()
    assert "查詢失敗" in str(ei.value)
```

```python
# tests/unit/test_response_limit.py
from bawan.platform.response_limit import response_limit


def test_response_limit_returns_middleware():
    mw = response_limit(max_size=100)
    assert mw is not None  # a ResponseLimitingMiddleware instance
```

> For `response_limit`, also add a behavioral test asserting the truncation suffix string is `MSG_RESPONSE_TRUNCATED` (the exact `……\n\n⚠️ 回應超過 {max_size:,} 位元組上限…` copy), and that truncation cuts at a UTF-8 codepoint boundary (no mojibake) for a Chinese payload — this pins Review Focus #3.

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/unit/test_structured.py tests/unit/test_decorators.py tests/unit/test_response_limit.py -v`
Expected: FAIL — `ModuleNotFoundError` for each new module.

- [ ] **Step 3: Implement**

Port the reference `toolkit/structured.py`, `toolkit/response_limit.py`, `toolkit/decorators.py`. `MSG_RESPONSE_TRUNCATED` (exact string): `"……\n\n⚠️ 回應超過 {max_size:,} 位元組上限，以上只是前段，最後一行可能不完整。請縮小查詢：用 limit／offset 分頁、指定代號或類別，或縮短日期區間。"` — define it in `response_limit.py` (or import from a shared constants home). `handle_api_errors` is a plain SYNC decorator (no async).

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/unit/test_structured.py tests/unit/test_decorators.py tests/unit/test_response_limit.py -v`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add bawan/platform/structured.py bawan/platform/response_limit.py bawan/platform/decorators.py tests/unit/test_structured.py tests/unit/test_decorators.py tests/unit/test_response_limit.py
git commit -m "feat(platform): structured output, response limit, error-mapping decorator"
```

---

### Task 9: Tool params & Chinese validation middleware

**Files:**
- Create: `bawan/platform/params.py`
- Create: `bawan/platform/validation.py`
- Test: `bawan-mcp/tests/unit/test_params.py`, `tests/unit/test_validation.py`

**Interfaces:**
- Consumes: `fastmcp` (`Middleware`, `ToolError`, `fastmcp.exceptions.ValidationError`), `pydantic`.
- Produces:
  - `params.py`: `Limit = Annotated[int, Field(ge=1)]`; `Offset = Annotated[int, Field(ge=0)]`; `calendar_date(value:str) -> str` (public; empty passes through, `strptime("%Y%m%d")` else `ValueError("日期不存在")`); `DATE_PATTERN = r"^\d{8}$"`; `TradingDate = Annotated[str, Field(pattern=r"^(\d{8})?$"), AfterValidator(calendar_date)]`; `RequiredTradingDate = Annotated[str, Field(pattern=DATE_PATTERN), AfterValidator(calendar_date)]`.
  - `validation.py`: `class ArgumentErrorsInChinese(Middleware)` with `async on_call_tool(context, call_next)` — on `fastmcp.exceptions.ValidationError` whose `__cause__` is a `pydantic.ValidationError`, raise `ToolError("；".join(describe(err) for err in cause.errors()))`; `describe(error:dict) -> str`; `describe_date_mismatch(name:str, received:str) -> str`.

- [ ] **Step 1: Write the failing tests**

```python
# tests/unit/test_params.py
import pytest
from bawan.platform.params import calendar_date


def test_calendar_date_accepts_valid():
    assert calendar_date("20260101") == "20260101"


def test_calendar_date_accepts_empty():
    assert calendar_date("") == ""


def test_calendar_date_rejects_nonexistent_day():
    with pytest.raises(ValueError, match="日期不存在"):
        calendar_date("20261301")  # month 13
```

```python
# tests/unit/test_validation.py
import pytest
from pydantic import TypeAdapter, ValidationError
from fastmcp.exceptions import ToolError
from bawan.platform.validation import describe, describe_date_mismatch
from bawan.platform.params import RequiredTradingDate


def test_describe_date_mismatch_suggests_gregorian():
    msg = describe_date_mismatch("date", "1150101")
    assert "日期" in msg


def test_pydantic_error_for_bad_date_becomes_chinese():
    ta = TypeAdapter(RequiredTradingDate)
    with pytest.raises(ValidationError) as ei:
        ta.validate_python("20261301")
    # the middleware's describe() turns each error into a Chinese sentence
    assert any("日期不存在" in describe(e) or "日期" in describe(e) for e in ei.value.errors())
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/unit/test_params.py tests/unit/test_validation.py -v`
Expected: FAIL — `ModuleNotFoundError` for each new module.

- [ ] **Step 3: Implement**

Port the reference `toolkit/params.py` and `toolkit/validation.py`. Make `calendar_date` public (the reference `_calendar_date` is private). `describe(error)` maps each pydantic error `type` to a Chinese sentence — pin at least: `greater_than_equal`, `string_pattern_mismatch` (route `\d{8}` patterns to `describe_date_mismatch`), `value_error`, `missing`, `unexpected_keyword_argument`, `literal_error`. `describe_date_mismatch(name, received)` recognizes ROC dates (year < 1911 → add 1911) and suggests a Gregorian `YYYYMMDD`. Keep the reference's exact Chinese phrasing.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/unit/test_params.py tests/unit/test_validation.py -v`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add bawan/platform/params.py bawan/platform/validation.py tests/unit/test_params.py tests/unit/test_validation.py
git commit -m "feat(platform): tool param types and Chinese validation middleware"
```

---

### Task 10: Tool factory (company + list tool builders)

**Files:**
- Create: `bawan/platform/factory.py`
- Test: `bawan-mcp/tests/contract/test_factory.py`

**Interfaces:**
- Consumes: `decorators.handle_api_errors` (Task 8), `params.Limit`/`Offset` (Task 9), `pagination.Page` + `formatters` (Task 2), `errors.InvalidArgument` (Task 2), `api_client.TWSEAPIClient` (Task 7), `MSG_NO_DATA_FOR_CODE = "查無{query_target}的{data_type}"`.
- Produces (`bawan.platform.factory`): `@dataclass(frozen) CompanyToolSpec(endpoint:str, name:str, description:str, empty_data_type:str="資料")`; `@dataclass(frozen) ListToolSpec(endpoint:str, name:str, summary:str, label:str, empty_data_type:str, formatter, filter_field:str|None=None, name_hint:str="名稱關鍵字（選填）", normalize=None)` with a `.description` property; `create_company_tool(mcp, spec:CompanyToolSpec, client=None) -> Callable[[str], str]`; `create_list_tool(mcp, spec:ListToolSpec, client=None) -> Callable`.

- [ ] **Step 1: Write the failing test**

```python
# bawan-mcp/tests/contract/test_factory.py
import pytest
from fastmcp import FastMCP
from bawan.platform.factory import CompanyToolSpec, ListToolSpec, create_company_tool
from tests.helpers import scripted_server
import json


def test_company_tool_returns_message_when_empty():
    body = json.dumps([{"公司代號": "2317"}]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        from bawan.platform.api_client import TWSEAPIClient
        client = TWSEAPIClient(base_url=base, user_agent="test")
        mcp = FastMCP("t")
        spec = CompanyToolSpec(endpoint="/companies", name="get_co", description="d", empty_data_type="公司")
        fn = create_company_tool(mcp, spec, client=client)
        out = fn("9999")  # no matching code
        assert out.startswith("查無")


def test_list_tool_description_includes_filter_hint():
    spec = ListToolSpec(
        endpoint="/x", name="list_x", summary="s", label="股票",
        empty_data_type="股票", formatter=None, filter_field="名稱",
    )
    assert "名稱關鍵字" in spec.description
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/contract/test_factory.py -v`
Expected: FAIL — `ModuleNotFoundError: bawan.platform.factory`.

- [ ] **Step 3: Implement**

Port the reference `toolkit/factory.py`. `create_company_tool` builds an inner `tool_fn(code)` decorated with `@handle_api_errors(use_code_param=True)`, registered via `mcp.tool(name=spec.name, description=spec.description)`; empty result→`MSG_NO_DATA_FOR_CODE.format(...)`. `create_list_tool` builds `with_name_filter(name="", limit=DEFAULT_DISPLAY_LIMIT, offset=0)` and `without_name_filter(limit, offset)` inner functions; `ListToolSpec.description` composes `summary` + the filter/limit/offset hints (including `limit: 回傳筆數上限（預設 50）`). Use `Page`/`format_list_response` for slicing and rendering.

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/contract/test_factory.py -v`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add bawan/platform/factory.py tests/contract/test_factory.py
git commit -m "feat(platform): company and list tool factory"
```

---

### Task 11: Tool registry (sources, tags, registration)

**Files:**
- Create: `bawan/platform/registry.py`
- Test: `bawan-mcp/tests/contract/test_tool_registration.py`

**Interfaces:**
- Consumes: `factory` (Task 10), `mcp.types.ToolAnnotations`, `fastmcp.FastMCP`.
- Produces (`bawan.platform.registry`): `READ_ONLY = ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=True)`; `SOURCES: dict[str,str]` (`twse`:證交所, `tpex`:櫃買中心, `taifex`:期交所, `mops`:公開資訊觀測站, `tdcc`:集保結算所, `sitca`:投信投顧公會, `ndc`:國發會, `cbc`:中央銀行); `SOURCE_TAGS: dict[str, frozenset[str]]`; `source_tags(module_path:str) -> frozenset[str]` (longest prefix; `LookupError` if none); `enabled_sources(include:str="", exclude:str="") -> frozenset[str]` (unknown→`ValueError`; result empty→`ValueError("every data source is excluded")`); `show_only_sources(mcp, sources)`; `@dataclass RegisteredTools(tags, structured)` with `.text_tools`; `class ToolRegistrar(mcp, tags=frozenset(), registered=None)` with `.tool(name_or_fn=None, **kwargs)` and `._register(fn, name, kwargs)`; `OPENAPI_PACKAGES`; `discover_tool_modules() -> list`; `register_all_tools(mcp, client=None) -> RegisteredTools` (fails fast: a module missing `register_tools`→`ImportError`).

- [ ] **Step 1: Write the failing test**

```python
# bawan-mcp/tests/contract/test_tool_registration.py
import pytest
from bawan.platform.registry import (
    SOURCES, enabled_sources, source_tags, register_all_tools,
)


def test_sources_has_the_eight_official_endpoints():
    assert set(SOURCES) == {"twse", "tpex", "taifex", "mops", "tdcc", "sitca", "ndc", "cbc"}


def test_enabled_sources_defaults_to_all():
    assert enabled_sources() == frozenset(SOURCES)


def test_enabled_sources_rejects_unknown():
    with pytest.raises(ValueError):
        enabled_sources(include="bogus")


def test_enabled_sources_empty_exclusion_raises():
    with pytest.raises(ValueError, match="every data source is excluded"):
        enabled_sources(exclude=",".join(SOURCES))


def test_source_tags_longest_prefix():
    tags = source_tags("bawan.market_data.twse")
    assert isinstance(tags, frozenset)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/contract/test_tool_registration.py -v`
Expected: FAIL — `ModuleNotFoundError: bawan.platform.registry`.

- [ ] **Step 3: Implement**

Port the reference `tools/__init__.py` into `bawan/platform/registry.py` (bawan's own layout per the module-architecture node). `ToolRegistrar.tool` forwards to `mcp.tool`, injecting `output_schema=None` for `str`-returning tools, `annotations=READ_ONLY`, and `tags`. `register_all_tools(mcp, client)` discovers tool modules (P1: none registered yet — the discovery must tolerate an empty set and still return a `RegisteredTools`), calls each module's `register_tools(ToolRegistrar(...), client)`, and fails fast on a module without `register_tools`. `source_tags` matches the longest dotted prefix against `SOURCE_TAGS`.

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/contract/test_tool_registration.py -v`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add bawan/platform/registry.py tests/contract/test_tool_registration.py
git commit -m "feat(platform): tool registry, source tags, and registration framework"
```

---

### Task 12: Server skeleton (assembly, /health, app entrypoint)

**Files:**
- Create: `bawan/platform/server.py`
- Create: `bawan/platform/app.py`
- Test: `bawan-mcp/tests/contract/test_server_skeleton.py`, `bawan-mcp/tests/unit/test_app.py`

**Interfaces:**
- Consumes: `registry.register_all_tools` (Task 11), `fastmcp.FastMCP`, `starlette` (`Request`, `PlainTextResponse`), `python-dotenv`, `argparse`.
- Produces:
  - `server.py`: `build_server() -> FastMCP` (P1 SKELETON: construct `FastMCP`, `register_all_tools`, mount `/health`; full domain/settings/cache wiring is P2+/P3 — fidelity marks server-assembly PARTIAL here); `@custom_route('/health', methods=['GET'])` `async def health(request) -> PlainTextResponse` returning `PlainTextResponse("ok")`, no upstream.
  - `app.py`: `_DEFAULT_HTTP_HOST = "127.0.0.1"`; `_DEFAULT_HTTP_PORT = 8003`; `load_env_file() -> None` (`find_dotenv(usecwd=True)` + `load_dotenv`, no override, missing→no-op); `parse_args(argv=None) -> argparse.Namespace` (`--transport` choices `stdio|http` default `stdio`; `--host`; `--port` int default 8003); `main(argv=None) -> None` (parse→load_env→setup_logging; `try build_server()` except→log + one-line stderr + `raise SystemExit(1) from exc`; run `mcp.run(transport=...)`).

- [ ] **Step 1: Write the failing tests**

```python
# bawan-mcp/tests/contract/test_server_skeleton.py
from bawan.platform.server import build_server


def test_build_server_returns_fastmcp_with_health_route():
    mcp = build_server()
    routes = {getattr(r, "path", None) for r in getattr(mcp, "_custom_routes", {}).values()} \
        if hasattr(mcp, "_custom_routes") else set()
    # structural: build_server returns a FastMCP instance
    assert mcp is not None
    assert type(mcp).__name__ == "FastMCP"
```

```python
# bawan-mcp/tests/unit/test_app.py
import sys
import pytest
from bawan.platform import app as app_mod


def test_parse_args_defaults():
    ns = app_mod.parse_args([])
    assert ns.transport == "stdio"
    assert ns.host == "127.0.0.1"
    assert ns.port == 8003


def test_load_env_file_missing_is_no_op(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert app_mod.load_env_file() is None


def test_main_exits_1_when_build_server_raises(monkeypatch):
    def boom():
        raise RuntimeError("config broken")
    monkeypatch.setattr(app_mod, "build_server", boom)
    with pytest.raises(SystemExit) as ei:
        app_mod.main([])
    assert ei.value.code == 1
```

> In `test_server_skeleton.py`, also add a live route check once `build_server` exists: drive `/health` through a `starlette.testclient.TestClient` (or FastMCP's HTTP app) and assert `200` + body `"ok"`. `block_network` permits the localhost transport client.

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/contract/test_server_skeleton.py tests/unit/test_app.py -v`
Expected: FAIL — `ModuleNotFoundError` for `bawan.platform.server` / `bawan.platform.app`.

- [ ] **Step 3: Implement**

`server.py`: `build_server()` constructs `FastMCP(name="bawan")`, calls `register_all_tools(mcp)`, and registers the `/health` `custom_route`. Keep it a skeleton — no domain injection. `health` returns `PlainTextResponse("ok")`.

`app.py`: port the reference `server/app.py` but make `load_env_file`/`parse_args` PUBLIC (the reference `_load_env_file`/`_parse_args` are private). `main` imports `build_server` from `.server` so the test can monkeypatch `app_mod.build_server`; on exception, print a one-line message to stderr and `raise SystemExit(1) from exc`. Run `mcp.run(transport="stdio")` or `mcp.run(transport="http", host=..., port=...)`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/contract/test_server_skeleton.py tests/unit/test_app.py -v`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add bawan/platform/server.py bawan/platform/app.py tests/contract/test_server_skeleton.py tests/unit/test_app.py
git commit -m "feat(platform): server skeleton with /health and app entrypoint"
```

---

## Gate (green-or-blocked)

P1 is complete when ALL hold; any miss → **blocked**, stop and report (do not proceed to P2):

1. `uv run pytest tests/unit tests/contract -v` — all green, no live API (offline harness enforced).
2. Fidelity trace complete: every `bawan.platform.*` node in the matrix above has a task + test; `server-assembly` marked PARTIAL (skeleton) with the P2+ completion noted.
3. No unresolved spec conflicts (the three builder-check conflicts are P2/P3/P4 scope — confirm none surfaced here).
4. All task commits present (`git log --oneline` shows one commit per task).