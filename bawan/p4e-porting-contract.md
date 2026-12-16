# P4e porting contract — providers ＋ service wiring (base/searxng verbatim; FinMind/Anue authored)

Operational rules for the P4e tasks. Rulings and rationale live in `bawan/p4e-impl-map.md`
(R1–R9) — read it first. Design: `bawan/2026-12-15-bawan-p4e-design.md` (v2). This contract
supersedes the P4 master contract §7 HOLD for the items listed there.

## §0 Fidelity rules

1. **Verbatim ports** (`http_async.py`, `base.py`, `searxng.py`): the ONLY lines that may
   differ from the reference are (a) import lines per the §1 table, and (b) the mandated
   header comment (§2). Everything else — including prose, brand strings, historical
   references to the `maverick` tree — stays byte-identical. Self-check per file:
   `diff <(sed -n '<range>' <reference>) <(sed -n '<range>' <bawan file>)` after filtering
   the §1 import lines and the header; the diff must be EMPTY. Paste outputs in the report.
2. **Adapted ports** (`service.py`): byte-identical except the §7.3 hunks (each hunk is
   listed with exact replacement code). Any additional deviation = STOP.
3. **Extended verbatim** (`config.py`): the P4a verbatim port plus the §7.4 C1 hunk only.
4. **Authored files** (`finmind.py`, `anue.py`, new tests): follow §7.1/§7.2 exactly;
   deviations only via STOP.
5. Shared result shape (all providers, enforced by §7.1/§7.2): exactly 11 keys —
   `url, title, content, raw_content, published_date, score, financial_relevance, provider,
   author, domain, is_authoritative`.

## §1 Import adaptations (verbatim files)

### `bawan/platform/http_async.py` ← `maverick-mcp/maverick/platform/http.py`

| reference import | bawan replacement |
|---|---|
| `from maverick.platform.config import HttpSettings, get_platform_settings` | `from bawan.platform.config import HttpSettings, get_platform_settings` |

That is the only `maverick` import in the file (stdlib + httpx for the rest). Verified
signatures to preserve: `CircuitOpenError`(:22), `CircuitBreaker`(:33), `get_breaker`(:132),
`reset_breakers`(:139), `RateLimiter`(:144), `request_with_retry`(:173),
`create_client(settings=None, *, transport=None) -> httpx.AsyncClient`(:209),
`request_resilient(name, client, method, url, *, settings=None, retry_statuses=..., **kwargs)`(:230).

### `bawan/research/providers/base.py` ← `maverick-mcp/maverick/research/providers/base.py`

| reference import | bawan replacement |
|---|---|
| `from maverick.research.config import ResearchSettings, get_research_settings` | `from bawan.research.config import ResearchSettings, get_research_settings` |

### `bawan/research/providers/searxng.py` ← `maverick-mcp/maverick/research/providers/searxng.py`

| reference import | bawan replacement |
|---|---|
| `from maverick.platform.config import HttpSettings, get_platform_settings` | `from bawan.platform.config import HttpSettings, get_platform_settings` |
| `from maverick.platform.http import CircuitOpenError, create_client, request_resilient` | `from bawan.platform.http_async import CircuitOpenError, create_client, request_resilient` |
| `from maverick.research.config import ResearchSettings` | `from bawan.research.config import ResearchSettings` |
| `from maverick.research.providers.base import WebSearchError, WebSearchProvider` | `from bawan.research.providers.base import WebSearchError, WebSearchProvider` |
| `from maverick.research.providers.scoring import extract_domain, financial_relevance, is_authoritative_source` | `from bawan.research.providers.scoring import extract_domain, financial_relevance, is_authoritative_source` |

### `bawan/research/service.py` ← `maverick-mcp/maverick/research/service.py` (adapted)

All `maverick.*` → `bawan.*` per §1 pattern, PLUS the §7.3 hunks (Exa import dropped,
FinMind/Anue imports added, `_build_default_agent`/`_search_configured` replaced, docstring
hunk). Nothing else differs.

## §2 Header comments

- Verbatim port — insert immediately after the module docstring:
  `# P4e port: verbatim from <reference path> (spec node <id>). Import adaptations per`
  `# bawan/p4e-porting-contract.md §1; all other lines identical.`
- Adapted port — `# P4e adapted port: from <reference path> (spec node <id>).`
  `# Wiring hunks per bawan/p4e-porting-contract.md §7.3; all other lines identical.`
- Authored — `# P4e build: authored against bawan/p4e-porting-contract.md §7.1`
  `# (spec node bawan.research.provider-finmind).` / `§7.2 … provider-anue).`

## §3 Spec nodes

| node | source cited | landing | task |
|---|---|---|---|
| bawan.platform.http-resilience | maverick `platform/http.py` (ranges in store) | `bawan/platform/http_async.py` | B |
| bawan.research.providers-base | base.py ranges | `bawan/research/providers/base.py` | A |
| bawan.research.provider-searxng | searxng.py:103-154, 156-207 | `bawan/research/providers/searxng.py` | B |
| bawan.research.provider-finmind | **new** — cites this contract §7.1 range | `bawan/research/providers/finmind.py` | C |
| bawan.research.provider-anue | **new** — cites this contract §7.2 range | `bawan/research/providers/anue.py` | D |
| bawan.research.service | service.py ranges | `bawan/research/service.py` | E1 |
| bawan.research.config | config.py:110-116 | `bawan/research/config.py` ＋ C1 hunk | A |
| bawan.research.tools | tools.py ranges | `bawan/research/tools.py` ＋ T1–T3 hunks | E1 |
| bawan.research.research-root | `__init__.py`:89-108 | `bawan/research/__init__.py` ＋ I1/I2 hunks | E1 |
| bawan.research.provider-exa | — | **stays cancelled** — no landing, ever | — |

## §4 Wiring

- `registry/server.py`: NO changes (research tools already register via `register_tools`).
- pyproject hunks: §7.4 P1 (httpx → main deps; drop exa-py from `[research]` extra) and
  P2 (3 research import-linter contracts). After E1: `uv sync --extra research`.
- Probe counts unchanged by P4e: 164 base / 167 with extra (3 research tools).

## §5 Test policy

1. Offline by default. `tests/research/conftest.py` env-scrub list gains `FINMIND_API_TOKEN`
   (task A; same pattern as EXA_API_KEY/LLM_API_KEY entries).
2. Live FinMind test: capture token at module import (`_TOKEN = os.environ.get("FINMIND_API_TOKEN")`),
   `@pytest.mark.skipif(not _TOKEN, reason="live FinMind test")`, body `monkeypatch.setenv`s
   the token before constructing the provider (conftest scrubs per-test), plus
   `@pytest.mark.timeout(60)`.
3. Provider HTTP tests use `httpx.MockTransport(handler)` — mirror the pattern in the
   ported `test_searxng.py`.
4. Port mapping (details in impl-map): `test_providers.py` 411L → **A** (base-behavior tests
   only, adapted to `_StubProvider:378`; DROP exa-only tests — FakeAsyncExa, content-options,
   exa_py import guards — and report the drop list); `test_searxng.py` 235L → **B**
   near-verbatim (imports → bawan); platform `test_http.py` 279L ＋ `test_http_recovery.py`
   → **B** as `test_http_async.py` / `test_http_async_recovery.py`; `test_service.py` 580L
   → **E2** adapted (provider-injection cases replace exa cases); `test_evidence.py`,
   `test_layers.py` → **E2**; `test_init.py` guards → **E1** (uv sync prunes exa-py so exa
   guards skip) then **E2** (remove exa guards :109/:113 ＋ service guard :114 ＋
   `ExaSearchProvider` from the test's import list); `test_tools_availability.py` → **E1**
   (adapt whatever the probe/wording hunks break).

## §6 Gates (every task; run in `bawan-mcp/`)

```
uv run pytest tests/<scope> -q      # scoped green
uv run lint-imports                 # 0 broken (11 contracts from E1 on)
uv run ruff check <changed files>   # fix introduced; inherited tolerated (P4 contract:190 precedent)
```
- **E1 onward**: full `uv run pytest -q` must end 0 failed; record new totals in the report.
- Verbatim tasks (A, B): §0 fidelity diffs pasted in the report.
- Workers commit inline after each green chunk (30m no-output watchdog).

## §7.1 FinMind provider (authored, task C)

File: `bawan-mcp/bawan/research/providers/finmind.py`. API verified 2026-05:
`GET https://api.finmindtrade.com/api/v4/data` with query params
`dataset=TaiwanStockNews`, `data_id={stock_id}`, `start_date=YYYY-MM-DD` (one day per
request); header `Authorization: Bearer {token}`; ~600 req/hr with token; response
`{"status": …, "msg": …, "data": [ {date, stock_id, title, content, link, source, …} ]}`
(FEATURE-MAP:104 fields).

> Erratum 2026-12-16 (first live run with token): v4 rows actually carry only
> `date/link/source/stock_id/title` — no `content`. Probed 2330 across
> 2026-06-01 / 11-15 / 12-01 / 12-10 / 12-16 (286+ rows, zero with `content`);
> the v3 endpoint is retired (404); FinMind's older docs name the body field
> `description`, which current v4 does not return either. `_map_items` maps
> missing content to "" by design; the integration drift detector asserts the
> four shipped fields (Option A ruling, sensei 2026-12-16).

Constants: `_BREAKER_NAME = "finmind_search"`, `_CONTENT_CHARS = 2000`,
`_DEFAULT_SCORE = 0.7`, `_MAX_CODES_PER_SEARCH = 5`, `_STOCK_CODE_RE = re.compile(r"\b\d{4,6}\b")`,
`_BASE_URL = "https://api.finmindtrade.com"`, `_DATASET = "TaiwanStockNews"`.

Class `FinMindProvider(WebSearchProvider)`:

```python
def __init__(self, api_key: str, *, settings: ResearchSettings | None = None,
             http_settings: HttpSettings | None = None,
             transport: httpx.AsyncBaseTransport | None = None) -> None:
```
`super().__init__(api_key, settings=settings)`; store `_http_settings`/`_transport`;
log `"Initialized FinMindProvider"` — NEVER the token.

- `is_healthy()` override: `return bool(self.api_key.strip()) and super().is_healthy()`.
- `_request_settings(timeout_seconds) -> HttpSettings`: same shape as searxng's
  (platform retries/backoff/rate ＋ research breaker thresholds ＋ per-search timeout).
- `search(query, num_results=10, timeout_budget=None)`:
  1. `codes = list(dict.fromkeys(_STOCK_CODE_RE.findall(query)))[:_MAX_CODES_PER_SEARCH]`;
     no codes → log debug ＋ `return []`.
  2. Health gate: not `is_healthy()` → if `not self.api_key.strip()`: raise
     `WebSearchError("FinMind provider disabled: missing API token (set FINMIND_API_TOKEN)")`;
     else `"FinMind provider disabled due to repeated failures"` (searxng wording).
  3. `search_timeout = self._calculate_timeout(query, timeout_budget)`;
     `http_settings = self._request_settings(search_timeout)`.
  4. Per code (loop): `items = await self._fetch_news(code, http_settings, search_timeout)`;
     map each raw item (§mapping below); extend results. Per-code exception ladder:
     `TimeoutError` → `_record_failure("timeout")` ＋ warning ＋ skip;
     `CircuitOpenError` → `_record_failure("error")` ＋ warning ＋ skip;
     other `Exception` → `_record_failure("error")` ＋ warning ＋ skip; keep `first_error`.
  5. After loop: zero results AND `first_error` → raise `first_error` wrapped as
     `WebSearchError` (preserve `__cause__`; timeout case → message
     `"FinMind search timed out"`). Zero results without error → `_record_success()` ＋ `[]`.
     ≥1 success → `_record_success()`.
  6. Sort mapped results by `(financial_relevance, score)` reverse (searxng pattern),
     truncate `[:num_results]`.
- `_fetch_news(stock_id, http_settings, timeout) -> list[dict]`:
  `create_client(http_settings, transport=self._transport)` ＋
  `asyncio.wait_for(request_resilient(_BREAKER_NAME, client, "GET", f"{_BASE_URL}/api/v4/data",
  settings=http_settings, params=params, headers=headers), timeout=timeout)`;
  `params = {"dataset": _DATASET, "data_id": stock_id, "start_date": date.today().isoformat()}`;
  `headers = {"Authorization": f"Bearer {self.api_key}"}`. HTTP ≥400 →
  `WebSearchError(f"FinMind returned HTTP {response.status_code}")`; non-JSON → wrapped
  `WebSearchError`; payload not dict → `WebSearchError("FinMind returned a non-object payload")`;
  `payload.get("data")` non-list → `[]`; if `payload.get("status")` present and ≠ 200 →
  `WebSearchError(f"FinMind API error: {payload.get('msg')}")`.
- `fetch_news(stock_id: str) -> list[dict]`: public structured accessor for future tools —
  `_fetch_news` ＋ same mapping; single code, today's date.
- `get_content`: leave base `NotImplementedError` (no extraction endpoint).

**Mapping (raw FinMind item → shared 11-key shape), all defensive `.get()`, skip non-dicts:**

| key | value |
|---|---|
| url | `str(item.get("link") or "")` |
| title | `str(item.get("title") or "No Title")` |
| content | `str(item.get("content") or "")[:_CONTENT_CHARS]` |
| raw_content | = content |
| published_date | `str(item.get("date") or "")` |
| score | `_DEFAULT_SCORE` (no native score) |
| financial_relevance | `financial_relevance(url=url, text=content, title=title, published_date=published_date or None)` |
| provider | `"finmind"` |
| author | `str(item.get("source") or "")` |
| domain | `extract_domain(url)` |
| is_authoritative | `is_authoritative_source(url)` |

**Redaction (contract-level, tested):** the token must NEVER appear in log records or raised
messages — exception text carries only status/msg/stock_id; headers are built inside
`_fetch_news` and never echoed.

**Tests** `tests/research/test_finmind.py` (offline, MockTransport): shape mapping ＋
11 keys ＋ truncation ＋ sort/truncate; no-codes → `[]`; missing token → disabled error
mentioning `FINMIND_API_TOKEN` ＋ `is_healthy()` False; redaction (caplog ＋ error text must
not contain the token); HTTP error wrapped ＋ failure counting → disabled after
`_MAX_NON_TIMEOUT_FAILURES` searches; timeout path records `"timeout"`; partial code failure
(one 500, one OK) → partial results ＋ warning, no raise; all codes fail → raises first error;
live test per §5.2.

## §7.2 Anue (cnyes) provider (authored, task D)

File: `bawan-mcp/bawan/research/providers/anue.py`. APIs verified 2026-05:
search `GET https://api.cnyes.com/media/api/v1/search/news?q=…&page=N` (**`limit` param is
ignored — real page size is 20**; items under `payload["items"]["data"][]`; fields
`newsId, title (with <mark> highlight tags), signature (byline), content (HTML-escaped),
publishAt (epoch seconds, UTC), category[], keyword[]`); category feed
`GET /media/api/v1/newslist/category/{slug}?page=1&limit=N` (**`limit` honored here**).
Article URL: `https://news.cnyes.com/news/id/{newsId}`. Public — no auth.
w-dwdata-hub precedent: pageDelayMs 500, retry on 403.

Constants: `_BREAKER_NAME = "anue_search"`, `_CONTENT_CHARS = 2000`, `_DEFAULT_SCORE = 0.7`,
`_PAGE_SIZE = 20`, `_MAX_PAGES = 3`, `_PAGE_DELAY_SECONDS = 0.5` (module constant — tests
monkeypatch to 0), `_BASE_URL = "https://api.cnyes.com"`.

Class `AnueProvider(WebSearchProvider)`:

```python
def __init__(self, *, settings: ResearchSettings | None = None,
             http_settings: HttpSettings | None = None,
             transport: httpx.AsyncBaseTransport | None = None) -> None:
```
`super().__init__("", settings=settings)` — Anue is keyless (base stores but never reads a
key; same comment as searxng's). `is_healthy()`: base behavior (no key gate).
`_request_settings`: searxng pattern.

- `search(query, num_results=10, timeout_budget=None)`:
  1. Health gate → `WebSearchError("Anue provider disabled due to repeated failures")`.
  2. Timeout ＋ settings as §7.1 step 3.
  3. Pagination: `for page in range(1, _MAX_PAGES + 1)`: GET `/media/api/v1/search/news`,
     `params = {"q": query, "page": page}`. Parse `items` defensively
     (`payload.get("items", {}).get("data", [])`, non-dict payload → `[]`). Map items
     (§mapping). Append mapped. Stop conditions: mapped count ≥ `num_results`; OR page
     returned < `_PAGE_SIZE` raw items (end of results); OR last page. Between pages:
     `await asyncio.sleep(_PAGE_DELAY_SECONDS)`. Per-page error ladder: first page failure →
     record ＋ raise (`TimeoutError` → `_record_failure("timeout")` ＋
     `WebSearchError(f"Anue search timed out after {search_timeout:.1f} seconds")`;
     `CircuitOpenError`/other → `_record_failure("error")` ＋ wrap; existing `WebSearchError`
     → record ＋ re-raise). Later-page failure → warning ＋ break (partial results degrade).
     Zero results ＋ `first_error` → raise it; else `_record_success()`.
  4. **Order preserved** (cnyes ranks by relevance — do NOT re-sort like searxng); truncate
     `[:num_results]`.
- `get_category_news(category_slug: str = "twstock", limit: int = 20) -> list[dict]`: single
  request, `params = {"page": 1, "limit": min(limit, _PAGE_SIZE)}`; same error wrapping
  (no breaker recording on this accessor — it is a direct utility, not a search); returns
  mapped items.

**Mapping (raw cnyes item → shared shape); skip non-dicts and items without `newsId`:**

| key | value |
|---|---|
| url | `f"https://news.cnyes.com/news/id/{item['newsId']}"` |
| title | `re.sub(r"</?mark>", "", str(item.get("title") or ""))` or `"No Title"` if empty |
| content | `html.unescape(str(item.get("content") or ""))[:_CONTENT_CHARS]` |
| raw_content | = content |
| published_date | `publishAt` epoch sec (UTC) → `datetime.fromtimestamp(int(v), tz=timezone(timedelta(hours=8))).isoformat()` → `"…+08:00"` (Taipei, no DST — fixed offset, no zoneinfo dep); missing/invalid → `""` |
| score | `_DEFAULT_SCORE` |
| financial_relevance | `financial_relevance(url=url, text=content, title=title, published_date=published_date or None)` |
| provider | `"anue"` |
| author | `str(item.get("signature") or "").strip()` |
| domain | `extract_domain(url)` |
| is_authoritative | `is_authoritative_source(url)` |

(`keyword[]`/`category[]` dropped — the shared shape is fixed at 11 keys.)

**Tests** `tests/research/test_anue.py` (offline, MockTransport, `_PAGE_DELAY_SECONDS` → 0):
shape mapping (mark stripped, entities unescaped, exact epoch→+08:00 string, URL built,
author=signature, 11 keys); pagination stops at `_MAX_PAGES` with exactly 3 requests when
num_results unmet; short page → 1 request; enough results → 1 request ＋ truncation; API order
preserved (no re-sort); HTTP ≥400 wrapped; missing `items` key → `[]`; page-2 failure →
partial results ＋ warning, no raise; `get_category_news` params (`page=1`, `limit` capped at
20) ＋ mapping; failure counting → disabled after `_MAX_NON_TIMEOUT_FAILURES` searches.

## §7.3 service.py adaptation hunks (task E1)

- **S1 docstring** (`service.py:27` region): the sentence "default factory
  (`_build_default_agent`) constructs a real `ExaSearchProvider` (or `SearXNGProvider`, per
  `ResearchSettings.search_backend`)" → rewrite: default factory injects every available
  search client — Anue (public, always), FinMind (`FINMIND_API_TOKEN`), SearXNG
  (`SEARXNG_BASE_URL`) — and the agent fans out across them (P4e R7). Adjust any other Exa
  prose in the module docstring; list every prose hunk in the report.
- **S2 imports** (reference :104-140): `maverick.*` → `bawan.*`; DROP
  `from …providers.exa import ExaSearchProvider`; ADD:
  ```python
  from bawan.research.providers.anue import AnueProvider
  from bawan.research.providers.finmind import FinMindProvider
  ```
  (keep `WebSearchProvider`, `SearXNGProvider, time_range_for`, `service_support`, `types`
  imports per §1).
- **S3 `_build_default_agent`** (reference :164-189) — replace body with:
  ```python
        # P4e R7: inject every available search client. Anue is a public JSON
        # source (always available); FinMind and SearXNG are additive and
        # degrade individually (missing config -> simply not injected). The
        # agent fans out across clients and collects per-client errors, so one
        # failing provider degrades the report instead of crashing it.
        # `ResearchSettings.search_backend` is inert here -- Exa is cancelled
        # (P4e ruling R7); the legacy backend switch no longer selects.
        clients: list[WebSearchProvider] = [AnueProvider(settings=self._settings)]
        token = self._settings.finmind_api_token
        if token is not None:
            clients.append(
                FinMindProvider(token.get_secret_value(), settings=self._settings)
            )
        if self._settings.searxng_base_url is not None:
            clients.append(
                SearXNGProvider(
                    self._settings.searxng_base_url,
                    settings=self._settings,
                    time_range=time_range_for(self._settings.default_timeframe),
                )
            )
        return DeepResearchAgent(
            search_clients=clients, persona=persona, default_depth=default_depth
        )
  ```
  Signature `(self, *, persona: Persona, default_depth: ResearchDepth) -> DeepResearchAgent`
  unchanged; the two legacy `assert` blocks disappear with the replaced body.
- **S4 `_search_configured`** (reference :190-194) — replace with:
  ```python
    def _search_configured(self) -> bool:
        """P4e R7: search is always configured -- Anue is a public JSON source
        that needs no credentials. FinMind/SearXNG are additive and degrade
        individually at request time, so there is no backend to validate."""
        return True
  ```
  `_configuration_error` (:196+, calls it at :213) stays byte-identical — its search branch
  becomes inert but the structure is preserved.
- **S5** everything else byte-identical.

## §7.4 tools / `__init__` / pyproject / config hunks

- **C1 (task A) `research/config.py`**: mirror `_resolve_exa_api_key`'s pattern (read the
  existing resolver first) — add env resolver
  ```python
  def _resolve_finmind_api_token() -> SecretStr | None:
      """P4e addition (impl-map R6): FINMIND_API_TOKEN wiring for the additive
      FinMind TW-news provider."""
      raw = os.environ.get("FINMIND_API_TOKEN", "").strip()
      return SecretStr(raw) if raw else None
  ```
  and field `finmind_api_token: SecretStr | None = Field(default_factory=_resolve_finmind_api_token)`
  in the same model as `exa_api_key`/`searxng_base_url`, each marked `# P4e addition (R6)`.
  `search_backend`/`searxng_base_url`/`exa_api_key` untouched (search_backend becomes inert —
  S3; Exa stays cancelled). Store note records the sanctioned extension (task F).
- **T1 (E1) `tools.py` `_research_extra_available` (:58-62)** — replace with:
  ```python
  def _research_extra_available() -> bool:
      """Probe for the `[research]` extra (langgraph) without importing it.

      P4e R8: the `exa_py` probe is gone -- Exa is cancelled and SearXNG is
      keyless (no extra package), so langgraph is the only availability gate.
      """
      return importlib.util.find_spec("langgraph") is not None
  ```
- **T2 (E1) `tools.py` register() warning (:169-171)**: package list "(langgraph/exa-py …"
  → "(langgraph …"; keep the rest of the message (install hint) verbatim.
- **T3 (E1) `tools.py` docstrings** (:4, :9, :12 header ＋ any tool docstrings mentioning
  exa/Exa): adjust to the langgraph-only probe / provider set; list every prose hunk.
- **I1 (E1) `research/__init__.py`**: remove the TYPE_CHECKING exa import (:80) and the
  `"ExaSearchProvider"` `_LAZY_EXPORTS` entry; ImportError message (:107)
  "(langchain-core, langgraph, exa-py, ...)" → "(langchain-core, langgraph, ...)"; adjust
  module-docstring exa-py mentions where misleading (:3, :75, :97 — historical rationale may
  stay; list hunks). Store note on `bawan.research.research-root`.
- **I2 (E1) `register_tools`**: after `tools.register(mcp)` append:
  ```python
      # P4e R8: wire the real service when the extra is present (mirrors maverick
      # assembly.py:88-92); base installs keep the no-service fallback where the
      # tools raise one clear RuntimeError per call.
      if research_extra_available():
          from bawan.research.service import ResearchService

          tools.configure(ResearchService())
  ```
  (`research_extra_available` is already imported at :48.)
- **P1 (E1) pyproject**: main `[project]` dependencies gain `"httpx>=0.28.1"` with comment
  `# P4e R1: async platform http layer + research providers (runtime-reachable; was dev-only).`;
  remove `httpx` from the dev list (dedupe); remove `"exa-py>=2.13.0"` from `[research]`.
- **P2 (E1) pyproject `[importlinter]`**: port the 3 research contracts verbatim from
  `maverick-mcp/pyproject.toml:296-316`, `maverick` → `bawan`; paste the final TOML in the
  report. `lint-imports` must be 0 broken (11 contracts).

## §8 Trace

- Design v2: `bawan/2026-12-15-bawan-p4e-design.md` (986c757); user rulings m09877/m09932
  (SearXNG kept, FinMind/Anue additive, Exa cancelled); P4 master contract §7 HOLD superseded.
- FEATURE-MAP 決策 #2 (2026-12-15 revision): `bawan/FEATURE-MAP.md:104-114, 173`.
- API verification: FinMind tutor docs (finmind.github.io), api.cnyes.com probed 2026-05,
  w-dwdata-hub fetchCnyes precedent (pageLimit/pageDelayMs/retryStatus).
- Ledger: `bawan/2026-12-15-bawan-p4-ledger.md` (P4e rows appended per task; close by F).