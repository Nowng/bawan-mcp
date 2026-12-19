# P4 porting contract — research（15 nodes）＋ evals（8 nodes）

Rulings R1–R8 live in `p4-impl-map.md`. This file is the operative rules table for the worker.
One task, one commit, per sub-phase (impl-map R8).

## §0 Fidelity rule

Every ported file: **non-import diff vs reference EMPTY**, except adaptations explicitly listed
in §1–§4. Any other deviation = stop and report, do not improvise.

Two categories, never mixed:

1. **Verbatim ports** (19 nodes + support files): copied byte-verbatim from the reference line
   ranges / files in §3 (digest-verified against the spec store).
2. **Contract-authored builds** (4 NEW nodes — `bawan.research.sentiment-index`,
   `bawan.research.synthesis-report`, `bawan.evals.harness`, `bawan.evals.interface`): these
   have NO maverick source. Implement exactly the operations/invariants of their contract docs;
   the verbatim rule does not apply. Header per §2 (contract-authored form).

**RULING RECEIVED (2026-12-15, user): 「台股專屬 vs verbatim」通過 — confirms FEATURE-MAP
決策 #2: maverick agent architecture retained, providers replaced with 台股專屬
(FinMind＋TWSE官方＋Anue/CMoney). Consequences:** `providers/exa.py` and
`providers/searxng.py` are **CANCELLED** (not ported; kept as P4e reference material).
`providers/base.py` (provider-agnostic architecture) and `service.py` (architecture kept,
provider wiring adapted to TW) are **deferred to P4e**. Until P4e: no stubs, no placeholders,
no "port now, rewrite later". Research tools `configure()` wiring lands at P4e.
Store notes recorded on: bawan.research.provider-exa / provider-searxng / providers-base /
service (all 2026-12-15, by=orchestrator).

**AMENDMENT (2026-12-15, user): SearXNG 保留 — 「SearXNG 保留不要移除，因為 SearXNG 也能搜尋
新聞；FinMind、Anue 兩個來源作為新增來源。」 Consequences:** `bawan.research.provider-searxng`
is **REVIVED** (ported verbatim in P4e, same verbatim rule as other confirmed nodes);
FinMind／Anue clients are **ADDITIONAL** sources (new code, contract-authored, not
replacements); `providers/exa.py` stays **CANCELLED** (user named only SearXNG; Exa not
rescued — flag at next spec review if this reading is wrong). `providers/base.py` and
`service.py` remain deferred to P4e, now wired to the SearXNG＋FinMind＋Anue provider set.
`SEARXNG_BASE_URL` env config already exists in `bawan/research/config.py:105-112`.
Amendment note recorded in store on bawan.research.provider-searxng / provider-exa /
providers-base / service (by=orchestrator).

## §1 Import adaptations

### Research (`maverick-mcp/maverick/research/**` → `bawan-mcp/bawan/research/**`)

| reference import / string | bawan form | applies to |
|---|---|---|
| `from maverick.platform.config import _clean_env, _env_float, _env_int, _env_str` | `from bawan.platform.config import ...` (all four verified present: config.py:12/:21/:27/:51) | config.py |
| `from maverick.platform.llm import LLMProvider, get_llm_settings` | `from bawan.platform.llm import ...` (llm.py ported in P3a) | service.py (BLOCKED) |
| all intra-domain `maverick.research.*` imports | `bawan.research.*` | all |
| module-path STRINGS: `_LAZY_EXPORTS` targets, `ImportError` message `maverick.research.{name}`, docstring provenance lines | `bawan.research.*` equivalents (precedent: P3d R2a discovery-prefix adaptation) | `__init__.py`, tools.py |
| `from fastmcp import FastMCP` | unchanged | tools.py |
| discovery contract: package must expose `register_tools(mcp, client)` (registry.py:207 fails fast otherwise); maverick exposes `tools.register(mcp)` | ADD shim `def register_tools(mcp, client=None): tools.register(mcp)` (client unused) — the ONLY new code in the ported package (impl-map R3) | `__init__.py` |
| DI: maverick `server/assembly.py:88-92` does `research_tools.configure(ResearchService())` at assembly time; bawan `build_server()` has no per-domain DI step | configure block moves INTO the package's `register_tools`, mirroring assembly's no-arg `ResearchService()` — lands only when service.py unblocks (§7) | `__init__.py` (later) |

### Evals (`maverick-mcp/evals/**` → `bawan-mcp/bawan/evals/**`)

| reference import / string | bawan form | applies to |
|---|---|---|
| `from evals.tool_surface import seed` | `from bawan.evals.tool_surface import seed` | agent_server.py |
| `from maverick.market_data import data as market_data`, `from maverick.portfolio...`, `from maverick.screening.data`, `from maverick.platform.{config,db}` | `bawan.` equivalents — every target verified present in bawan (P2a/P3b/P3c done) | seed.py |
| `os.execve(..., [sys.executable, "-m", "maverick.server", "--transport", "stdio"], env)` | `[sys.executable, "-m", "bawan.platform.app", "--transport", "stdio"]` — bawan's stdio entry is `bawan/platform/app.py` (`main()` :41, `--transport` choices stdio/http :32-34); verified | agent_server.py:60-63 |
| `dotenv_values(HERE.parents[1] / ".env")` — repo root from `evals/tool_surface/` | `HERE.parents[2]` — bawan nests evals under `bawan/`, so the repo root is two levels up, not one (jev.py:102) | jev.py |
| brand strings ("Maverick", "maverick-eval-client") | adapt to bawan in prose AND data: per user ruling 2026-12-19 (fidelity spot-check follow-up, supersedes the data-verbatim clause for brand strings) `SERVER_NAME = "bawan"`, tempdir prefix `"bawan-agent-eval-"`, agent file `bawan-eval-client.md`, trace key `bawan_git_sha`, review `server_version = "BawanTraceReview/1"` all renamed. Non-brand DATA literals stay verbatim (`MODEL = "jev-latest"`, `TOKEN_CAP = 1_000_000`, API URL, env var names `DATABASE_URL`/`CACHE_SQLITE_PATH`/`TYPESAFE_API_KEY`) | agent_server.py, jev.py, agent_trace.py, review/server.py |

Do not add imports that are already present. No other adaptation is permitted.

## §2 Header rule

Verbatim ports — every ported file starts (after docstring) with:

```python
# P4 port: verbatim from <reference path> (spec node <id>).
# Import adaptations per bawan/p4-porting-contract.md §1; all other lines identical.
```

Reference paths are relative to the repo pair root: `maverick-mcp/maverick/research/<f>.py`,
`maverick-mcp/evals/<f>.py`. Support files without a dedicated node (types.py,
agents/{__init__,constants,state}.py, providers/__init__.py, evals `__init__.py`s) carry the
header with `(support file, no spec node)`.

Contract-authored builds (NEW nodes) use:

```python
# P4 build: authored against bawan/docs/contracts/<contract>.md (spec node <id>).
```

`bawan/evals/harness.py` implements `bawan/docs/contracts/evals-harness.md` ops
`seed_cases/run_case/judge/run_eval/review_dashboard` + invariants I1–I5;
`bawan/research/sentiment_index.py` implements `sentiment-index.md` ops
`compute_sentiment_index/get_sentiment_components/score_news_sentiment` + I1–I5;
`bawan/research/synthesis_report.py` implements `synthesis-report.md` ops
`synthesize_report/citations` + I1–I5 (I2: every claim cited; uncited claims dropped).
`bawan.evals.interface` is a design-decision node — no code target.

## §3 Node table — source ranges → landing

Full per-range digests live in the spec store (`.wagui/stores/bawan/specs/`); the ranges below
were spot-checked against the current sources on 2026-12-15. Nodes shown "+N more" have their
complete range list in the store node — cite the store, not this doc, for fidelity checks.

### research — verbatim (P4a/P4b), source root `maverick-mcp/maverick/research/`

| spec node | reference ranges | landing | phase |
|---|---|---|---|
| bawan.research.research-root | `__init__.py:89-108` | `bawan/research/__init__.py` | P4a |
| bawan.research.config | `config.py:110-116` | `bawan/research/config.py` (whole 170L file) | P4a |
| bawan.research.service-support | `service_support.py:127-173, 201-228, 245-277` | `bawan/research/service_support.py` | P4a |
| bawan.research.tools | `tools.py:75-104, 107-130, 133-154, 164-175` | `bawan/research/tools.py` | P4a |
| bawan.research.analyzer | `agents/analyzer.py:48-59, 89-157, 159-204, 206-266` | `bawan/research/agents/analyzer.py` | P4b |
| bawan.research.graph | `agents/graph.py` 14 ranges | `bawan/research/agents/graph.py` | P4b |
| bawan.research.subagents | `agents/subagents.py` 10 ranges | `bawan/research/agents/subagents.py` | P4b |
| bawan.research.synthesis | `agents/synthesis.py` 12 ranges | `bawan/research/agents/synthesis.py` | P4b |
| bawan.research.scoring | `providers/scoring.py:98-100, 103-154` | `bawan/research/providers/scoring.py` | P4b |

### research — deferred to P4e (ruling 2026-12-15 as amended: searxng REVIVED verbatim, exa cancelled, base/service adapted)

| spec node | reference ranges | would-be landing |
|---|---|---|
| bawan.research.providers-base | `providers/base.py:71-96, 98-123, 125-133, 139-143, 145-147, 149-174, 176-192` | `bawan/research/providers/base.py` |
| bawan.research.provider-exa | `providers/exa.py:129-135, 137-154, 156-222, 224-253, 255-301, 303-321` | `bawan/research/providers/exa.py` |
| bawan.research.provider-searxng | `providers/searxng.py:103-154, 156-207` | `bawan/research/providers/searxng.py` — **REVIVED 2026-12-15, verbatim port in P4e** |
| bawan.research.service | `service.py:196-217, 224-300, 302-376, 378-444` | `bawan/research/service.py` |

### research — contract-authored (P4c)

| spec node | contract | landing |
|---|---|---|
| bawan.research.sentiment-index | `bawan/docs/contracts/sentiment-index.md` | `bawan/research/sentiment_index.py` |
| bawan.research.synthesis-report | `bawan/docs/contracts/synthesis-report.md` | `bawan/research/synthesis_report.py` |

Order: sentiment-index FIRST (synthesis-report consumes its composite as sentiment context,
contract §3 "Sentiment context").

### evals — verbatim (P4d), source root `maverick-mcp/evals/`

| spec node | reference ranges | landing |
|---|---|---|
| bawan.evals.seed | `tool_surface/seed.py:133-152, 155-158` | `bawan/evals/tool_surface/seed.py` |
| bawan.evals.agent-trace | `tool_surface/agent_trace.py:43-135, 138-148, 159-192` | `bawan/evals/tool_surface/agent_trace.py` |
| bawan.evals.agent-server | `tool_surface/agent_server.py:26-33, 36-63` | `bawan/evals/tool_surface/agent_server.py` |
| bawan.evals.jev | `tool_surface/jev.py:70-81, 97-147` | `bawan/evals/tool_surface/jev.py` |
| bawan.evals.judge | `tool_surface/judge.py:72-95, 98-113, 116-132, 135-164` | `bawan/evals/tool_surface/judge.py` |
| bawan.evals.review-server | `review/server.py` 16 ranges | `bawan/evals/review/server.py` + `app.html` |

### evals — contract-authored / design (P4d)

| spec node | contract | landing |
|---|---|---|
| bawan.evals.harness | `bawan/docs/contracts/evals-harness.md` | `bawan/evals/harness.py` |
| bawan.evals.interface | design-decision, cites `bawan/2026-12-12-bawan-spec-design.md:131-136` | — (no code target) |

Assets: `cases.json`, `cases_batch2.json`, `cases_batch3.json`, `cases_correctness.json`,
`failure_modes.md`, `README.md`, `review/app.html` copied verbatim. Do NOT copy maverick's
`runs/`/`judges/` result artifacts (excluded at `maverick-mcp/pyproject.toml:75-76,109`).

## §4 Wiring

- `bawan/platform/registry.py` — NO edits. `"bawan.research"` already in `SOURCE_TAGS` (:62,
  tags `{mops, twse, tpex, sitca}`); `evals` already in `_INFRASTRUCTURE_PACKAGES` (:182), so
  `discover_tool_modules()` skips `bawan/evals/` — evals registers ZERO MCP tools, by design.
- `bawan/platform/server.py` — NO edits. `build_server()` already: registers all tools →
  gap-tolerant prompt-tag loop → workflow prompts → `/health`. Research tools' source tags come
  from registry `SOURCE_TAGS`; prompt tags complete automatically when the tools register.
- Availability: base install (no `[research]` extra) → `import bawan.research` succeeds,
  `register_tools` warns once and registers ZERO research tools, server stays at **164 tools**
  (probe 2026-12-15). Extra present → **167 tools**. The extra-only names resolve lazily via
  PEP 562 `__getattr__` (`__init__.py:89-108`) with one clear ImportError naming the extra.
- pyproject: `research` extra declared in P4a (pins per impl-map R4: langchain-anthropic
  >=1.4.6, langchain-core>=1.6.3, langchain-openai>=1.3.5, langgraph>=1.2.11, exa-py>=2.13.0,
  mirroring `maverick-mcp/pyproject.toml:56-61`); `httpx>=0.28.1` + `numpy` in P4d. The
  `exa_py` find_spec probe (`tools.py:59-60`) is part of the BLOCKED ruling's scope — if the
  ruling replaces Exa, probe + extra get re-ruling; do not pre-empt.
- import-linter: NO research contracts until the provider files exist (maverick's layers
  contract at `maverick-mcp/pyproject.toml:296-316` references `agents | providers`); the
  existing 8 bawan contracts must stay "0 broken" throughout.

## §5 Test policy

- Placement: `bawan-mcp/tests/research/` ← `maverick-mcp/tests/research/` (16 test files +
  `_fakes.py` + `conftest.py`); `bawan-mcp/tests/evals/` ← `maverick-mcp/tests/evals/`
  (7 test files). Per-domain test dirs follow the `tests/{backtest,portfolio,screening}/`
  precedent. Imports → `bawan.*` only.
- ALL tests stay offline (fakes, `httpx.MockTransport`, deterministic fake chat models,
  `importorskip("langgraph")` where needed). No live API, no live Jev (`TYPESAFE_API_KEY`
  tests must not require it).
- Phase→test mapping: P4a — test_types, test_config, test_tools, test_tools_availability,
  test_init (both availability tiers). P4b — test_agents_{analyzer,graph,subagents,synthesis},
  test_scoring. Deferred with §7 — test_providers, test_searxng, test_service, test_evidence,
  test_layers. P4c — new test_sentiment_index, test_synthesis_report (synthetic ingredients).
  P4d — all 7 tests/evals files.
- Contract-authored tests (P4c/P4d harness) assert the contract's operations and invariants
  (I1–I5), including the degradation paths (missing component listed, uncited claim dropped).

## §6 Gates (worker runs each task, reports output tails)

```
cd /mnt/md0/raid0_home/sensei/works/stock/bawan-mcp
uv run pytest tests/research tests/evals -q        # scoped to the task's dirs
uv run lint-imports                                # 0 broken, always
uv run pytest -q                                   # full suite, 0 failed
uv run ruff check bawan/<new files>                # scoped; fix introduced, tolerate inherited
uv run python -c "from bawan.platform.server import build_server; import asyncio; \
mcp=build_server(); print(len(asyncio.run(mcp.list_tools())))"
# P4a/P4b/P4c: expect 164 (extra absent) / 167 (after `uv sync --extra research`)
# P4d: expect 164 — and discover_tool_modules() must NOT contain bawan.evals
```

Fidelity self-check for every verbatim port: `diff <(sed -n '<start>,<end>p' <reference>)`
against the copied lines — identical modulo §1/§2 adaptations. Report the diff outputs.

## §7 BLOCKED / PENDING — provider ruling (HOLD)

**The research provider bodies are PENDING USER RULING. Workers must NOT port
`providers/base.py`, `providers/exa.py`, `providers/searxng.py` (nor `service.py`, which
imports them at module scope, service.py:110-112) until the ruling arrives.**

The tension: `bawan/FEATURE-MAP.md:124`（決策#2）says providers were swapped to 台股專屬
（「FinMind＋TWSE 官方＋Anue/CMoney 輔助」, also :110）, and `bawan/docs/node-inventory.md:344`
records exa/searxng as 「replaced per 決策#2 … derives-from adaptation」— yet the confirmed spec
node bodies for `bawan.research.provider-exa` / `bawan.research.provider-searxng` describe
maverick's Exa/SearXNG behavior VERBATIM. Store notes were added 2026-12-15 by the
orchestrator to both nodes: ruling needed — (a) verbatim port maverick Exa/SearXNG, or
(b) rewrite as TW-specific providers (nodes then need re-authoring). 「在裁決前此節點暂缓实作」.
Note: store notes exist only on the two concrete provider nodes; `providers-base.py` is held by
this contract's directive (its ABC defines the provider interface the ruling would redefine),
and `service.py` is held by import dependency.

**RULING OUTCOME (2026-12-15, as amended same day):** §7 HOLD is lifted for
`providers/searxng.py` (verbatim port, P4e) and remains in force for `providers/exa.py`
(stays cancelled). `providers/base.py` and `service.py` are ported in P4e with wiring to the
amended provider set (SearXNG keyless＋FinMind token via `FINMIND_API_TOKEN` env, never
hard-coded＋Anue public JSON). See the AMENDMENT block at the top of this contract and
`bawan/2026-12-15-bawan-p4e-design.md`.

Until the ruling: P4b's non-provider files (agents/*, scoring) MAY proceed — they are
independent (agents receive `search_clients` via DI, `agents/graph.py:133-149`; no agent module
imports `providers`). Everything in the hold list above is STOP.

Additional PENDING items (write back to store / ask — do not guess):

1. **P4c news corpus source**: contracts name「FinMind / TWSE / Anue / CMoney」; no FinMind
   source exists in bawan (verified zero hits). Realized TW news source = MOPS 重大訊息
   (`bawan/sources/mops/major_news.py`). Deviating from the contract's named sources needs a
   ruling.
2. **P4c tool surfacing**: node `bawan.research.tools` fixes exactly 3 tools; contracts add 5
   ops. Default = wire into the existing surface; new MCP tools only with explicit approval.
3. **Deferred after ruling**: research import-linter contracts (impl-map R5), tests
   test_providers/test_searxng/test_service/test_evidence/test_layers, and the
   `register_tools` configure block (§1 DI row).

## §8 Trace

| spec node | reference | landing | phase |
|---|---|---|---|
| bawan.research.research-root | maverick-mcp/maverick/research/__init__.py:89-108 | bawan/research/__init__.py | P4a |
| bawan.research.config | …/research/config.py:110-116 | bawan/research/config.py | P4a |
| bawan.research.service-support | …/research/service_support.py:127-173, 201-228, 245-277 | bawan/research/service_support.py | P4a |
| bawan.research.tools | …/research/tools.py:75-104, 107-130, 133-154, 164-175 | bawan/research/tools.py | P4a |
| bawan.research.analyzer | …/research/agents/analyzer.py:48-59, 89-157, 159-204, 206-266 | bawan/research/agents/analyzer.py | P4b |
| bawan.research.graph | …/research/agents/graph.py (14 ranges) | bawan/research/agents/graph.py | P4b |
| bawan.research.subagents | …/research/agents/subagents.py (10 ranges) | bawan/research/agents/subagents.py | P4b |
| bawan.research.synthesis | …/research/agents/synthesis.py (12 ranges) | bawan/research/agents/synthesis.py | P4b |
| bawan.research.scoring | …/research/providers/scoring.py:98-100, 103-154 | bawan/research/providers/scoring.py | P4b |
| bawan.research.providers-base | …/research/providers/base.py (7 ranges) | BLOCKED §7 | — |
| bawan.research.provider-exa | …/research/providers/exa.py (6 ranges) | BLOCKED §7 | — |
| bawan.research.provider-searxng | …/research/providers/searxng.py:103-154, 156-207 | P4e verbatim (REVIVED 2026-12-15) | — |
| bawan.research.service | …/research/service.py:196-217, 224-300, 302-376, 378-444 | BLOCKED §7 | — |
| bawan.research.sentiment-index | bawan/docs/contracts/sentiment-index.md | bawan/research/sentiment_index.py | P4c |
| bawan.research.synthesis-report | bawan/docs/contracts/synthesis-report.md | bawan/research/synthesis_report.py | P4c |
| bawan.evals.interface | bawan/2026-12-12-bawan-spec-design.md:131-136 | — (design-decision) | P4d |
| bawan.evals.harness | bawan/docs/contracts/evals-harness.md | bawan/evals/harness.py | P4d |
| bawan.evals.seed | maverick-mcp/evals/tool_surface/seed.py:133-152, 155-158 | bawan/evals/tool_surface/seed.py | P4d |
| bawan.evals.agent-trace | …/evals/tool_surface/agent_trace.py:43-135, 138-148, 159-192 | bawan/evals/tool_surface/agent_trace.py | P4d |
| bawan.evals.agent-server | …/evals/tool_surface/agent_server.py:26-33, 36-63 | bawan/evals/tool_surface/agent_server.py | P4d |
| bawan.evals.jev | …/evals/tool_surface/jev.py:70-81, 97-147 | bawan/evals/tool_surface/jev.py | P4d |
| bawan.evals.judge | …/evals/tool_surface/judge.py:72-95, 98-113, 116-132, 135-164 | bawan/evals/tool_surface/judge.py | P4d |
| bawan.evals.review-server | …/evals/review/server.py (16 ranges) | bawan/evals/review/server.py | P4d |