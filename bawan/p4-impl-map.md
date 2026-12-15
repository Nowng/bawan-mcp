# P4 impl-map — research（15 nodes）＋ evals（8 nodes）

Companion to `p4-porting-contract.md` (§0 fidelity, §1 import table, §2 header rule, §3 node
table, §4 wiring, §5 tests, §6 gates, §7 BLOCKED/PENDING). Design roadmap:
`bawan/2026-12-12-bawan-implementation-design.md:91` — P4 = research（15）＋evals（8）,
deliverables「自建情緒指數＋綜合報告合成＋evals 界面」.

**Scope correction (recon report, 2026-12-15, authoritative):** TWSEMCPServer has NO
research/evals modules. Every P4 reference source lives in **maverick-mcp**
(`maverick-mcp/maverick/research/*` — 18 files, 4,237 lines; `maverick-mcp/evals/*` — 9 files,
1,303 lines + assets). The node counts are spec-node counts, not tool counts: research exposes
**3 MCP tools** (`research_run_comprehensive`, `research_analyze_company`,
`research_analyze_sentiment` — `maverick/research/tools.py:75-154`, registered `:164-175`);
evals exposes **0 tools** (CLI/dev tooling, never imported by the server). All 23 nodes are
`status: confirmed` in the store (`.wagui/stores/bawan/specs/`). Current server probe
(2026-12-15): **164 tools**.

## Rulings

### R1 — Scope: exactly the 23 P4 nodes, sources in maverick-mcp only

Port/build **only** the 23 nodes in §2. Nothing in `TWSEMCPServer/` is a P4 reference. The
maverick `research/` tree carries more surface than the nodes cite (e.g. `providers/base.py`
web-content extraction); the node-cited ranges in §3 (digest-verified in the store) are the
scope, same discipline as P3e R1.

### R2 — Module layout; support files without dedicated nodes

| bawan target | reference source | note |
|---|---|---|
| `bawan/research/__init__.py` | `maverick/research/__init__.py` (152L) | verbatim + §1 (module-path strings, `register_tools` shim R3) |
| `bawan/research/types.py` | `maverick/research/types.py` (319L) | **no dedicated node** — support file, ported with the domain |
| `bawan/research/config.py` | `maverick/research/config.py` (170L) | node cites only `:110-116`; whole file ports |
| `bawan/research/service_support.py` | `maverick/research/service_support.py` (284L) | node `bawan.research.service-support` |
| `bawan/research/tools.py` | `maverick/research/tools.py` (175L) | node `bawan.research.tools` |
| `bawan/research/agents/*.py` (7 files) | `maverick/research/agents/*.py` | nodes analyzer/graph/subagents/synthesis; `__init__`/`constants`/`state` support |
| `bawan/research/providers/*.py` | `maverick/research/providers/*.py` | nodes providers-base/provider-exa/provider-searxng/scoring — **exa/searxng/base BLOCKED (R5)** |
| `bawan/research/service.py` | `maverick/research/service.py` (444L) | node `bawan.research.service` — **BLOCKED with providers (R5)** |
| `bawan/research/sentiment_index.py`, `synthesis_report.py` | — (self-built) | NEW nodes per contracts (R6) |
| `bawan/evals/**` | `maverick-mcp/evals/**` + assets | nodes below; harness self-built (R6) |

Support files (`types.py`, `agents/{__init__,constants,state}.py`, `providers/__init__.py`,
evals `__init__.py`s, `app.html`, cases JSON) are ported verbatim as domain structure even
though no spec node cites them individually — they are the import targets the cited ranges
reference. Do not invent nodes for them; do not skip them.

### R3 — Wiring: registry is pre-staged; one shim needed

- `bawan/platform/registry.py:62` — `"bawan.research": frozenset({"mops", "twse", "tpex",
  "sitca"})` is ALREADY in `SOURCE_TAGS`. No registry edit.
- `bawan/platform/registry.py:182` — `_INFRASTRUCTURE_PACKAGES` already contains `evals` →
  `discover_tool_modules()` skips `bawan/evals/` even after creation. No registry edit. (If
  evals ever exposes an MCP tool, that entry must be removed — not in P4.)
- `register_all_tools(mcp, client)` (`registry.py:207`) auto-discovers `bawan/<domain>/`
  packages and **fails fast** unless the package exposes `register_tools(mcp, client)`.
  maverick's research package exposes `tools.register(mcp)` / `tools.configure(service)`
  instead. Adaptation: `bawan/research/__init__.py` gains a thin shim
  `def register_tools(mcp, client=None): tools.register(mcp)` (client unused by research)
  — the only new code in the ported package. maverick's `server/assembly.py:88-92` does the
  `ResearchService()` DI (`research_tools.configure(...)`) at assembly time; bawan has NO
  per-domain DI step in `build_server()` (`server.py:25-60`), so the configure block lands
  inside the research package's `register_tools`, mirroring assembly's no-arg
  `ResearchService()` construction — **but only once `service.py` is unblocked (R5)**.
- Availability contract: `tools._research_extra_available()` (`tools.py:56-61`) probes
  `find_spec("langgraph")` + `find_spec("exa_py")`; `register` warns and registers ZERO tools
  when the extra is absent (`tools.py:167`). Base install keeps working: `import
  bawan.research` must always succeed (PEP 562 `__getattr__`, `__init__.py:89-108`).
  Probe expectations: extra absent → **164 tools** + one warning line; extra present →
  **167 tools**. `bawan/platform/llm.py:152,168` already promise `uv sync --extra research`.

### R4 — Dependencies (pyproject additions)

Add to `bawan-mcp/pyproject.toml` when the consuming task lands:

1. **`research` extra** (P4a declares, P4b installs for tests) — maverick pins,
   `maverick-mcp/pyproject.toml:56-61`: `langchain-anthropic>=1.4.6`,
   `langchain-core>=1.6.3`, `langchain-openai>=1.3.5`, `langgraph>=1.2.11`,
   `exa-py>=2.13.0`. NOTE: `exa_py` is part of the availability probe; if the R5 ruling
   replaces the Exa provider, the probe and extra list get re-ruling — do not pre-empt.
2. **`httpx>=0.28.1`** (maverick core pin, `maverick-mcp/pyproject.toml:13`) — needed by
   `providers/searxng.py` (BLOCKED) and `evals/tool_surface/jev.py` (P4d). bawan core uses
   `requests`; httpx is additive, lands with P4d at the latest (earlier if searxng unblocks).
3. **`numpy`** — declared explicitly in P4d for `evals/review/server.py:26` (currently only
   transitive via pandas/sklearn in uv.lock). Do not rely on the transitive presence.

No other deps: python-dotenv, pydantic, sqlalchemy, fastmcp already present.

### R5 — BLOCKED: provider bodies + service await user ruling

`providers/exa.py`, `providers/searxng.py`, `providers-base.py` are **PENDING USER RULING** —
workers must NOT port them until the ruling arrives (full text in contract §7). Consequence:
`service.py` is blocked with them (module-scope provider imports at `service.py:110-112`), and
the research import-linter contracts (maverick `pyproject.toml:296-316`) are DEFERRED until the
provider files exist (layers contract references `agents | providers`). P4b's non-provider files
(agents, scoring) proceed only if independent — they are (R2 note: agents take `search_clients`
via DI, `graph.py:133-149`; no agent module imports `providers`).

### R6 — NEW nodes are authored against contracts, NOT verbatim ports

Four NEW nodes have no maverick source: `bawan.research.sentiment-index` →
`bawan/docs/contracts/sentiment-index.md` (98L), `bawan.research.synthesis-report` →
`bawan/docs/contracts/synthesis-report.md` (94L), `bawan.evals.harness` →
`bawan/docs/contracts/evals-harness.md` (87L), and `bawan.evals.interface` (design-decision,
cites `bawan/2026-12-12-bawan-spec-design.md:131-136`, no code target — the contract target is
the design itself). Implement exactly the contract operations/invariants; header comment per
contract §2 (contract-authored form, not the verbatim form).

### R7 — Tests: mirror maverick layout, all offline

`maverick-mcp/tests/research/` (16 test files + `_fakes.py` + `conftest.py`, ≈3.8K lines) →
`bawan-mcp/tests/research/`; `maverick-mcp/tests/evals/` (7 test files, ≈990 lines) →
`bawan-mcp/tests/evals/`. Both are fully offline (fakes, `httpx.MockTransport`, deterministic
fake chat models, `importorskip("langgraph")` where needed) — keep that property; bawan's suite
must stay runnable without the research extra. Placement follows the existing per-domain test
dirs (`tests/backtest/`, `tests/portfolio/`, `tests/screening/` precedent).

### R8 — One task, one commit; sub-phase order

P4a → P4b → P4c → P4d, each one commit (`P4a: …`, `P4b: …`, …). P4c depends on P4b's service/
LLM plumbing where it touches research service; P4d is independent of research (infra package)
and may run any time after P3e's tool surface is stable (agent_server/agent_trace exercise the
full tool surface).

## Node map (23 nodes — full ranges + digests in the spec store)

### research (15) — source root `maverick-mcp/maverick/research/`

| spec node | reference ranges | bawan landing | sub-phase |
|---|---|---|---|
| bawan.research.research-root | `__init__.py:89-108` | `bawan/research/__init__.py` | P4a |
| bawan.research.config | `config.py:110-116` (whole file ports) | `bawan/research/config.py` | P4a |
| bawan.research.service-support | `service_support.py:127-173, 201-228, 245-277` | `bawan/research/service_support.py` | P4a |
| bawan.research.tools | `tools.py:75-104, 107-130, 133-154, 164-175` | `bawan/research/tools.py` | P4a |
| — (support, no node) | `types.py` (319L) | `bawan/research/types.py` | P4a |
| bawan.research.analyzer | `agents/analyzer.py:48-59, 89-157, 159-204, 206-266` | `bawan/research/agents/analyzer.py` | P4b |
| bawan.research.graph | `agents/graph.py` — 14 ranges (cited incl. `:155-189, 300-310, 316-324, 337-372, 374-391, 488-498`; full list in store) | `bawan/research/agents/graph.py` | P4b |
| bawan.research.subagents | `agents/subagents.py` — 10 ranges (cited incl. `:102-120, 187-223, 226-250, 353-368, 389-404, 407-422`) | `bawan/research/agents/subagents.py` | P4b |
| bawan.research.synthesis | `agents/synthesis.py` — 12 ranges (cited incl. `:94-124, 131-136, 139-171, 182-223, 271-290, 313-332`) | `bawan/research/agents/synthesis.py` | P4b |
| bawan.research.scoring | `providers/scoring.py:98-100, 103-154` | `bawan/research/providers/scoring.py` | P4b |
| bawan.research.providers-base | `providers/base.py:71-96, 98-123, 125-133, 139-143, 145-147, 149-174, 176-192` | `bawan/research/providers/base.py` | **BLOCKED (R5)** |
| bawan.research.provider-exa | `providers/exa.py:129-135, 137-154, 156-222, 224-253, 255-301, 303-321` | `bawan/research/providers/exa.py` | **BLOCKED (R5)** |
| bawan.research.provider-searxng | `providers/searxng.py:103-154, 156-207` | `bawan/research/providers/searxng.py` | **BLOCKED (R5)** |
| bawan.research.service | `service.py:196-217, 224-300, 302-376, 378-444` | `bawan/research/service.py` | **BLOCKED (R5)** |
| bawan.research.sentiment-index | NEW → `bawan/docs/contracts/sentiment-index.md` | `bawan/research/sentiment_index.py` (self-built) | P4c |
| bawan.research.synthesis-report | NEW → `bawan/docs/contracts/synthesis-report.md` | `bawan/research/synthesis_report.py` (self-built) | P4c |

### evals (8) — source root `maverick-mcp/evals/`

| spec node | reference ranges | bawan landing | sub-phase |
|---|---|---|---|
| bawan.evals.interface | NEW design-decision → `bawan/2026-12-12-bawan-spec-design.md:131-136` | — (contract target, no code) | P4d |
| bawan.evals.harness | NEW → `bawan/docs/contracts/evals-harness.md` | `bawan/evals/harness.py` (self-built) | P4d |
| bawan.evals.seed | `tool_surface/seed.py:133-152, 155-158` | `bawan/evals/tool_surface/seed.py` | P4d |
| bawan.evals.agent-trace | `tool_surface/agent_trace.py:43-135, 138-148, 159-192` | `bawan/evals/tool_surface/agent_trace.py` | P4d |
| bawan.evals.agent-server | `tool_surface/agent_server.py:26-33, 36-63` | `bawan/evals/tool_surface/agent_server.py` | P4d |
| bawan.evals.jev | `tool_surface/jev.py:70-81, 97-147` | `bawan/evals/tool_surface/jev.py` | P4d |
| bawan.evals.judge | `tool_surface/judge.py:72-95, 98-113, 116-132, 135-164` | `bawan/evals/tool_surface/judge.py` | P4d |
| bawan.evals.review-server | `review/server.py` — 16 ranges (cited incl. `:166-179, 313-348, 351-385, 462-467, 469-487, 489-526`) | `bawan/evals/review/server.py` (+ `app.html` asset) | P4d |

Evals assets ride along: `cases.json`, `cases_batch2.json`, `cases_batch3.json`,
`cases_correctness.json`, `failure_modes.md`, `README.md` (maverick `evals/tool_surface/`),
`review/app.html`. Do NOT copy maverick's `runs/`/`judges/` result artifacts (excluded there at
`maverick-mcp/pyproject.toml:75-76,109`).

## Dependency analysis

| dep | status in bawan | needed by | lands in |
|---|---|---|---|
| `research` extra (langchain-anthropic/core/openai, langgraph, exa-py) | ABSENT — `platform/llm.py:152,168` already promises it | `agents/analyzer.py` (langchain_core module scope `:36-37`), `agents/graph.py` (`:90-93`), `agents/subagents.py`, `service.py` | P4a declares; P4b installs for tests |
| `httpx>=0.28.1` | ABSENT (bawan core = requests) | `providers/searxng.py` (BLOCKED), `evals/tool_surface/jev.py` | P4d (earlier only if searxng unblocks) |
| `numpy` | transitive only (uv.lock via pandas/sklearn) | `evals/review/server.py:26` (`CLUSTERS=4` `:51`) | P4d, declared explicitly |
| python-dotenv / pydantic / sqlalchemy / fastmcp | present ✓ | research config/types, evals seed | — |

Cross-domain couplings: research core has NONE (maverick contract forbids domain imports; only
`platform.llm` + `platform.config` — both exist in bawan ✓; `config.py` imports
`_clean_env/_env_float/_env_int/_env_str` — all four verified in `bawan/platform/config.py`
`:12/:21/:27/:51`, including `_env_str`). `evals/tool_surface/seed.py` →
`market_data.data`, `portfolio.{data,journal,watchlist,ledger,service_journal,
service_watchlist}`, `screening.data`, `platform.{config,db}` — all exist in bawan (P2a/P3b/P3c
done), pure import adaptation. P4c self-built nodes couple to chips（融資融券/三大法人/當沖 —
`bawan/chips/` ✓）, derivatives（TAIFEX P/C — `bawan/derivatives/taifex/put_call_ratio.py` ✓）,
market_data（MOPS 重大訊息/財報/法人說明會 — `bawan/sources/mops/{major_news,
financial_statements,investor_conference}.py` ✓）+ `platform.llm`. H3 consumes H2's output →
**order H2 before H3 inside P4c**.

## Sub-phase task split

### P4a — research foundation + tool surface (no extra required)

Files: `bawan/research/{__init__,types,config,service_support,tools}.py` (incl. the R3
`register_tools` shim); pyproject `research` extra declaration; `tests/research/` —
`test_types.py`, `test_config.py`, `test_tools.py`, `test_tools_availability.py`, `test_init.py`
(+ `conftest.py`/`_fakes.py` only if the ported tests need them).
Nodes: research-root, config, service-support, tools.
Gates: scoped pytest green (both availability tiers via monkeypatch, no extra needed) →
`lint-imports` 0 broken (no research contracts yet — R5) → full suite green → probe:
`build_server()` = **164 tools** + exactly one research-unavailable warning → ruff scoped.
Commit `P4a: research foundation + tool surface (4 nodes + types support)`.

### P4b — agents + scoring (provider-independent subset)

Files: `bawan/research/agents/{__init__,constants,state,analyzer,graph,subagents,synthesis}.py`,
`bawan/research/providers/{__init__,scoring}.py`; `tests/research/` — `test_agents_analyzer.py`,
`test_agents_graph.py`, `test_agents_subagents.py`, `test_agents_synthesis.py`,
`test_scoring.py`.
Nodes: analyzer, graph, subagents, synthesis, scoring.
NOT in P4b (R5): providers base/exa/searxng, service.py, `test_providers.py`, `test_searxng.py`,
`test_service.py`, `test_evidence.py`, `test_layers.py`, research import-linter contracts.
Gates: `uv sync --extra research` once in dev, then scoped pytest green (without the extra the
langgraph-dependent tests skip via `importorskip` — record skip count in the report) →
`lint-imports` 0 broken → full suite green → probe still 164 (agents register no tools).
Commit `P4b: research agents + scoring (5 nodes; providers/service pending ruling)`.

### P4c — self-built sentiment-index (H2) + synthesis-report (H3)

Files: `bawan/research/sentiment_index.py`, `bawan/research/synthesis_report.py`;
`tests/research/test_sentiment_index.py`, `test_synthesis_report.py` (synthetic ingredients,
offline). Order: H2 first (H3 consumes its composite as sentiment context).
Nodes: sentiment-index, synthesis-report — authored against
`bawan/docs/contracts/{sentiment-index,synthesis-report}.md` (R6), header per contract §2.
Open decisions BEFORE implementation (write back to store, do not guess):
1. **News corpus source** — contracts §3 name「FinMind / TWSE / Anue / CMoney」but no FinMind
   source exists in bawan (verified: zero hits); the realized TW news source is MOPS 重大訊息
   (`bawan/sources/mops/major_news.py` + `tests/contract/test_mops_major_news.py`). Using MOPS
   instead is a contract deviation → needs human ruling or store write-back.
2. **Tool surfacing** — node `bawan.research.tools` fixes exactly 3 tools; the contracts add 5
   ops. Default: wire H2/H3 into the existing surface where natural (`research_analyze_sentiment`
   ← H2 composite; `research_run_comprehensive` ← H3 sections); NEW MCP tools only with explicit
   user approval.
Gates: scoped pytest green → full suite green → probe 164 (no new tools under the default).
Commit `P4c: self-built sentiment-index + synthesis-report (H2/H3, per contracts)`.

### P4d — evals interface (8 nodes, infra package, 0 MCP tools)

Files: `bawan/evals/` tree — `harness.py` (self-built per `evals-harness.md`, R6),
`tool_surface/{__init__,seed,agent_trace,agent_server,jev,judge}.py`,
`review/{__init__,server.py,app.html}`, cases/README/failure_modes assets; pyproject: `numpy`
+ `httpx` (R4); `tests/evals/` — all 7 ported test files.
Nodes: interface (design-decision — no code), harness, seed, agent-trace, agent-server, jev,
judge, review-server.
Gates: `pytest tests/evals -q` green offline → probe: `discover_tool_modules()` does NOT
contain `bawan.evals` and `build_server()` stays **164 tools** → `lint-imports` 0 broken →
full suite green. Commit `P4d: evals interface — harness + tool_surface + review (8 nodes)`.

Follow-up (ledger, NOT P4): provider ruling execution (R5) → unblock providers-base/exa/
searxng + service + the deferred tests and import-linter contracts.