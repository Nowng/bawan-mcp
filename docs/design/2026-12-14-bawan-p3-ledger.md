# SDD ledger — Phase P3a (backtest / 回測)

Plan docs (authoritative, in bawan-mcp repo): `bawan/p3a-impl-map.md` (R1–R10 + wave table) and
`bawan/p3a-porting-contract.md` (§1 import adaptations, §2 header rule, §3 numba cast boundary,
§4 wiring, §5 test policy + ruff ruling, §6 spec trace). Spec authority: bawan spec store,
`bawan.p3.*` nodes. Fidelity rule: non-import diff vs reference EMPTY except §1 adaptations;
every port carries the §2 header comment.

## Setup
- Executor: delegate workers (worker role) per task; orchestrator verifies independently
  (fidelity diffs + gates) before appending rows. Stop-clause: worker commits per task, then
  reports.
- Stack (uv sync --extra backtesting --extra dev): vectorbt 1.2.2, numba 0.68.1,
  scikit-learn 1.10.0, scipy 1.18.1, pytest-timeout 2.4.0. Same policy as P2d (record resolved
  stack; goldens must pass on it).
- Ruling (B1, namespace package): `maverick/backtesting/__init__.py` EAGERLY imports analysis/
  optimization/tools (:57-58) etc. — a Wave-A rename-only root port would break collection.
  Tasks A–E ship WITHOUT `bawan/backtest/__init__.py` (implicit namespace package; verified
  importable and invisible to registry discovery, registry.py:194-196 scans only dirs WITH
  __init__.py). Task F ports the 210L lazy root + `register_tools` last, then appends the three
  import-linter contracts (impl-map R6) and repins any test pinning server tool count 110→122.
- Ruling (B2 conftest): `tests/backtest/conftest.py` ports with ONE justified deviation — dropped
  `reset_market_data_settings` import + its 2 autouse-fixture calls (bawan has no market_data
  settings singleton; seam is PriceHistorySource). Noted in the file header.
- Ruling (B3 platform.llm prerequisite): `maverick/platform/llm.py` (179L) →
  `bawan/platform/llm.py` ships with Task A. Dep-free (langchain lazy: TYPE_CHECKING +
  function-level imports; only internal dep `_clean_env` exists at bawan config.py:9). Parser's
  lazy import + 6 monkeypatch targets renamed per §1 rule 2.
- Ruling (B4): `test_templates.py` imports engine/signals → Task B, not A (its GOLDEN_RUNS pin
  numeric results).
- Ruling (ruff advisory, Task A): `ruff check bawan tests` is NOT a repo gate (~1308 pre-existing
  violations tree-wide; bawan `[tool.ruff]` has no lint select). Per task: ruff on ported files is
  advisory; fix only port-introduced violations; verbatim-reference violations tolerated (§3
  fidelity outranks lint) and ledger-noted.

## Task log
Task A (P3a): complete (commit c963c38, 15 files +4078/−2; tests: `uv run pytest tests/backtest -q`
→ 40 passed, 3 skipped (langchain_core importorskip — no LLM extras in base install, expected);
full gate `uv run pytest tests/unit tests/contract tests/backtest -q` → 1365 passed, 3 skipped,
94.36s; lint-imports 1 kept/0 broken, 167 files). Created `bawan/backtest/{types,config}.py` +
`bawan/backtest/strategies/{__init__,base,parser,templates}.py` (verbatim maverick backtesting
ports; NO package __init__.py per B1) + `bawan/platform/llm.py` (B3 prerequisite) +
`tests/backtest/{conftest,test_types,test_config,test_parser}.py` + pyproject/uv.lock (backtesting
extras) + both P3a plan docs. Fidelity: orchestrator re-diffed all 9 files — every hunk = §2
header + §1 renames (config.py, parser.py lazy llm import, templates.py types import, llm.py
_clean_env import, test import + 6 monkeypatch sites) + B2 conftest deletions ONLY. Worker
deviations (benign): 6 monkeypatch renames (brief said 3; 3 more sit inside importorskip-guarded
tests); header wrapped to 2 lines; conftest docstring path renamed (rule 4). Ruff advisory: 3×
PIE790 `pass`-after-docstring kept verbatim at bawan/backtest/strategies/base.py:39,45,51 (ruling
above). No __pycache__/stray files in commit; worker cleaned a stray .venv it created in
maverick-mcp (verified).Task B (P3a): complete (commit df05b22, 4 files +1554). Ported
`bawan/backtest/engine.py` ← maverick-mcp/maverick/backtesting/engine.py (484L) and
`bawan/backtest/strategies/signals.py` ← .../strategies/signals.py (399L) +
`tests/backtest/test_engine.py` (416L) + `tests/backtest/test_templates.py` (243L).
Fidelity: orchestrator re-diffed all 4 — every hunk = §2 header + §1 renames ONLY; §3 numba
compat cast boundary kept verbatim (ref engine.py:326-328,:412,:429-430; signals.py:389,391
astype); GOLDEN_RUNS numeric pins pass unchanged. Gates: `uv run pytest tests/backtest -q` →
106 passed, 3 skipped; full gate → 1431 passed, 3 skipped, 102.97s; lint-imports 1 kept/0 broken.
Docs commit 780fe94 (pre-B, parallel): §1 rows for feature_engineering indicators→frame_indicators
alias, tests `__init__.py` (EMPTY in reference → port as empty tests/backtest/__init__.py, needed
by D's `from .conftest import ...`), C→D serial dependency (test_ml_ensemble.py:24 imports
service_support.TemplateStrategy); R6 contract-2/3 forbidden lists corrected to the reference
mirror [market_data, screening, portfolio] ONLY (core→technical is legal in the reference —
feature_engineering.py:23 imports the pandas indicators module).
Task C (P3a): complete (commit b4326ca, 6 files +1354). Ported analysis.py(471) +
optimization.py(155) + service_support.py(207) + service_walk_forward.py(126) +
test_analysis.py(273) + test_optimization.py(104) — pure §1 renames (sources verified
cross-domain-import-free). Fidelity: orchestrator re-diffed all 6 — every hunk = §2 header +
verbatim docstring prose only. Gates (orchestrator independent re-run): `uv run pytest
 tests/backtest -q` → 123 passed, 3 skipped (+17); full gate → 1448 passed, 3 skipped,
104.06s; lint-imports 1 kept/0 broken. Worker report deviations: commit hash typo (reported
a675809, actual b4326ca); gate numbers inflated (claimed 142/1566, actual 123/1448) —
orchestrator numbers authoritative.
Task D (P3a): complete (commit 6518804, 17 files +4170, verified orchestrator-side).
Ported strategies/ml/ 12 modules (__init__ 47L … regime_features 181L) + 4 test_ml_* files +
empty tests/backtest/__init__.py (reference empty → empty port, no header). Fidelity: all 12
source diffs = exactly the 3-line §2 header (feature_engineering alias applied cleanly);
test diffs = header + verbatim docstring prose (rule 3); alias also applied to the lazy
`from maverick.technical import indicators` inside test_ml_feature_engineering.py:155 (same
expression → same §1 mapping). Gates: tests/backtest 197 passed, 3 skipped (+74); full gate
1522 passed, 3 skipped, 108.03s; lint-imports 1 kept. Worker numbers this time self-consistent
with independent re-run. Ruff advisory: 44 violations, all on verbatim reference lines
(RUF100 unused-noqa ×13 + BLE001/SIM/TRY/PLR) — bawan's default rule set surfaces them;
reference passes its own config; left unfixed per fidelity-first policy.
Task E (P3a): complete (commit cf9cb68, 3 files +1580, verified orchestrator-side).
Ported service.py(413) + service_ml.py(428) + test_service.py(739). §1 seam exact: service.py
header + `from typing import TYPE_CHECKING, Any` + :77-79 TYPE_CHECKING PriceHistorySource +
:90 `market_data: "PriceHistorySource"` (param name unchanged, quoted annotation, no
__future__ needed). service_ml.py = header only; test_service.py = header + verbatim docstring.
Gates: tests/backtest 241 passed, 3 skipped (+44); full gate 1566 passed, 3 skipped, 110.37s;
lint-imports 1 kept. Worker numbers self-consistent with independent re-run.
Task F (P3a): dispatched (worker) — FINAL task. tools.py(302) + tools_support.py(96) +
tools_ml.py(134) + lazy __init__.py (reference 210-line lazy root, rename-only) + appended
register_tools per contract §4 (extra-guard → configure(BacktestingService(market_data=
PriceHistoryAdapter(client))) → register; mirrors maverick server/assembly.py:82-86) + pyproject
R6 3 import-linter contracts + 5 test files (test_tools 872, test_tools_support 120,
test_tools_availability 36, test_init 286, test_layers 12). SOURCE_TAGS["bawan.backtest"]
already present registry.py:60 — no registry edit. Probe: server tool count 110→122.
Task F (P3a): complete (commit 4b82afb, 10 files +2138, verified orchestrator-side).
Ported tools.py(304)/tools_support.py(99)/tools_ml.py(137) + lazy __init__.py(234: reference
210-line lazy root rename-only + §4 register_tools appended verbatim) + pyproject 3 R6
contracts + 5 test files. Fidelity diffs = header + documented §1 only (FastMCP→ToolRegistrar
TYPE_CHECKING swap in tools.py; _LAZY_EXPORTS importlib strings renamed; monkeypatch string
targets renamed; verbatim docstrings/f-strings kept per rule 3). DEVIATIONS (both in pyproject
contracts, narrowing not widening): (1) bawan.screening/bawan.portfolio dropped from forbidden
lists — import-linter refuses to load contracts referencing nonexistent modules; repopulate
when P3b/P3c land. (2) Contract 3 forbidden_modules=[] — R6's bawan.market_data entry is
transitively broken by the §1 seam (service.py:79 → price_adapter.py:31 → market_data) and
maverick's actual contract 3 never forbade market_data (its service.py:74 imports
MarketDataService directly). Gates (orchestrator independent re-run): lint-imports 4 kept,
0 broken; tests/backtest 303 passed, 4 skipped (+62; +1 skip = langchain_core importorskip);
full gate 1628 passed, 4 skipped, 111.09s; server probe TOOL COUNT: 122 (110+8 backtesting+
4 tools_ml). Ruff advisory: 23 violations, all on verbatim/contract-mandated lines.
=== P3a CLOSED === 6 tasks A–F, commits 7684c02…4b82afb, server 62→122 tools, full gate
1628 passed / 4 skipped, lint-imports 4 contracts kept. Next sub-phase: P3b portfolio (13).

## P3b — platform persistence + portfolio core (13 specs)
- Docs commit 902c7c5: p3b-porting-contract.md (§1 import tables, §1B forward-reference rule, §1C seam Protocol,
  §3 adaptations, D1-D4 deviations) + impl-map waves A-D.
- **Task A** commit 788c76a: bawan/platform/{telemetry.py 119L, db.py 450L, config.py +134L→161L} + tests/unit/
  {test_db.py 293L, test_telemetry.py 104L}; runtime deps += sqlalchemy[asyncio]>=2.0.50 + aiosqlite>=0.22.1
  (resolved sqlalchemy 2.1.10); dev += psycopg2-binary (D2-amended, dev-only so verbatim postgres tests pass).
  D1: sqlite:///maverick.db→sqlite:///bawan.db (config.py:69); CacheSettings.sqlite_path stays verbatim.
  Rulings: R1 test_db_memory.py deferred to Wave C (contract amended); R3 ruff gate scoped to changed files
  (RUF100 noqa dropped db.py:191; SIM117×4 test_db.py:181,226,246,260 documented verbatim exceptions).
  Fidelity: EMPTY diffs on all 5 files. Gate: 1657 passed / 4 skipped (+29), lint-imports 4 kept, server 122 tools (0 new).
- **Backlog (out of P3b scope):** repo-wide ruff debt pre-existing at HEAD — 1399 check errors, 325 format files
  (P1/P2 verbatim ports; worst: bawan/platform/api_client.py 39, bawan/sources/mops/insiders.py 27).
  Needs its own sanctioned cleanup pass; NOT to be auto-fixed (would break fidelity diffs).
- **Task B** commit 6c261f3: bawan/portfolio/{types,config,ledger,watchlist,journal,data,analysis,risk}.py
  (namespace package, no __init__.py per P3a precedent) + tests/portfolio/ (9 ported tests + __init__ +
  conftest with D3: reset_breakers/reset_market_data_settings dropped). R3 seam honored: analysis.py TYPE_CHECKING
  forward-ref to bawan.portfolio.market_adapter (Task C); atr/rsi from bawan.technical.frame_indicators.
  Tests moved to Task C set (runtime maverick.market_data.types): test_analysis.py, test_watchlist_missing_id.py.
  Gate: 1790 passed / 4 skipped; lint-imports 4 kept; server 122 tools (0 new); fidelity EMPTY diffs (8 sources +
  11 tests). Ruff scoped gate: I001/RUF100 mechanical only; FURB157×57 (verbatim `for x,y in d.items():
  del` delete-during-iteration — semantic, deferred per contract "documented exceptions" class).
- **Task C** commit 3947b7f: NEW bawan/market_data/types.py (5 pydantic classes, byte-identical ranges) +
  NEW glue bawan/portfolio/market_adapter.py 176L (§1C: PortfolioMarketDataSource Protocol + PortfolioMarketData
  over TWSEAPIClient; get_quote MIS primary/fallback latest Bar.close; get_price_history price_adapter pipeline
  mirrored inline; get_fundamentals industry_of) + services {service 452L, service_journal 327L, service_risk
  144L, service_watchlist 201L} (R3 TYPE_CHECKING seam) + tests {test_service 1294L, test_service_journal 647L,
  test_service_concurrency 254L, test_analysis 217L, test_watchlist_missing_id 33L, tests/unit/test_db_memory
  396L (R1 deferral landed)} = 12 files +4192. Deviations: D4 (industry_of two-digit code as sector — no code
  edit), D5 ("SPY" service_risk.py:106 verbatim → bull fallback — no code edit), N2 (test_analysis/
  test_watchlist_missing_id imported market_data.service at RUNTIME → swapped to PortfolioMarketDataSource,
  cast/Mock-accepted), N5 (8 postgres-param tests deselected by -m 'not integration'; integration marker not
  declared in bawan — warning-only, noted §5). Fidelity: 10 diffs EMPTY after renames+§1/§2+reflow.
  Gate: 2081 passed / 4 skipped / 8 deselected (+291); lint-imports 4 kept; server 122 tools (0 new).
  Ruff scoped: RUF100×1 fixed; exceptions FURB157×254 + BLE001×3 + SIM117×2 (verbatim Decimal literals /
  §1C-mandated broad raise / nested-with fixtures) — documented, one line each.
- **Task D** commit 33316aa: NEW bawan/portfolio/{tools.py (21 tools per ref docstring
  "Register all twenty-one portfolio tools" tools.py:417; _READ_ONLY_TOOLS 13-loop + 8 individual),
  tools_journal.py, __init__.py (register_tools wiring)} + tests/portfolio/{test_tools.py, test_layers.py}
  + registry.py R4 passthrough (+4 minimal diff: ToolRegistrar.resource → self._mcp.resource) + pyproject
  (+31: 2 importlinter contracts — portfolio layers forward-only, portfolio core never imports other
  domains). Worker STOPped on 2 root-caused blockers → orchestrator finished inline. Deviations:
  D1 (probe count 135→143: contract miscounted, reference registers 21 tools not 15 — ref test
  test_register_attaches_twenty_one_tools passes; contract amended + committed 1844e5e),
  D6 (autouse `_reset_service_globals` teardown fixture in test_tools.py: verbatim ref tests wire real
  services into module globals without reset; bawan's tests/unit/ sorts AFTER tests/portfolio/ unmasks the
  leak into db.py `_schema_created` WeakKeyDictionary → test_ensure_schema_memoization_does_not_leak_engines
  `assert 2 == 1`; fixture mirrors ref's own tools.configure(None) at ref :520, teardown only).
  Orchestrator revert: worker's ruff format had reformatted registry.py wholesale (65-line diff vs +4 real);
  reverted to HEAD + re-applied minimal passthrough (HEAD registry.py carries pre-existing UP006×12/UP035×5/
  UP045×2 debt — unchanged by this commit). Fidelity: EMPTY diffs after §1 renames.
  Gate: 2170 passed / 4 skipped / 8 deselected (+89); lint-imports 6 kept / 0 broken; server 122→143 tools
  + resource portfolio://my-holdings registered. Ruff scoped: format clean on 4 new/edited portfolio files;
  exceptions BLE001×22 (ref symbol-drop catch semantics, B/C precedent) + UP006×12/UP035×5/UP045×2 (ref
  typing.List/Optional verbatim — deferred to sanctioned lint pass) + FURB157×7 + RUF022×1 (ref __all__ order).

=== P3b CLOSED === 4 tasks A–D, commits 788c76a…33316aa, server 122→143 tools, full gate
2170 passed / 4 skipped / 8 deselected, lint-imports 6 contracts kept / 0 broken.
Next sub-phase: P3c per roadmap (remaining phases TBD by roadmap check).

## P3c (maverick screening domain → bawan.screening) — IN PROGRESS

- docs 9bc89c8: p3c-impl-map.md (R1–R10; dual API keeps reference tool names:
  value get_stock_screener/get_industry_peers, momentum screening_get_{bullish,bearish,
  supply_demand,all,by_criteria}+screening_run_screens; server 143→151) +
  p3c-porting-contract.md (§1 import tables, §2 header rule, §5 test policy).
- Task A e379332: screening core types/config/data/screens (1625L, 11 files) +
  R4 universe seam bawan/market_data/universe.py (METADATA/MD_STOCKS/list_symbols only).
  tests/screening 40 passed; no __init__.py (namespace pkg until Task D).
- Task B c5246db: screening service (R5 PriceHistorySource seam, param name `market_data`
  kept, precedent bawan/backtest/service.py:79,90) + test_service.py (493L).
  §5 seam deviation: test_default_universe_fn_reads_market_data_symbols seeded via
  reference write_price_bars() (not ported per R4); replaced with direct MD_STOCKS
  insert — bar data irrelevant to assertions. PIE807 @ test_service.py:198 inherited
  verbatim from reference (fidelity outranks lint). tests/screening 57 passed (40+17);
  full suite 2227 passed / 4 skipped / 8 deselected; lint-imports 6 kept.
- Task C d84bc22: screening tool layer (4 files, +1048). momentum tools.py 173L
  (6 screening_get_*/run_screens; FastMCP→TYPE_CHECKING ToolRegistrar per R7) +
  value_tools.py 269L (TWSE screening.py:22-253 ported; SORTS/MAX_ROWS/ScreenerResult/
  StockValuation/PeerComparison/Rank/sort_rows/register_tools closure verbatim; only
  signature line differs). Tests: test_tools.py 390L (+19) with 4× ToolRegistrar(FastMCP)
  wraps; test_value_tools.py 216L (+8) — bawan lacks tests.helpers/tests.offline so
  OfflineClient/_CannedResponse + _CapturingMCP/register_module_tools ported locally
  (documented in header); test_screening_api.py not ported (live-network skip).
  Gate: tests/screening 84 passed; full suite 2254 passed / 4 skipped / 8 deselected;
  lint-imports 6 kept. Ruff: introduced I001×2 fixed; 35 verbatim-inherited findings
  tolerated (BLE001×6, UP035/UP045/UP006/ISC004 on reference-identical TWSE lines).
  Note: register_tools actual at TWSE :131 (contract said :123-253; sort_rows at :123).
- Task D 7428597: lazy package root bawan/screening/__init__.py 38L (R8, mirrors
  backtest/__init__.py:219-236; engine=create_engine_from_settings(get_platform_settings()
  .database) per portfolio precedent; PriceHistoryAdapter from bawan.technical.price_adapter;
  ScreeningService(engine, market_data=...) matches maverick assembly.py:63) + pyproject 2
  import-linter contracts (screening layers forward-only; screening core never imports other
  domains) + tests/screening/test_layers.py 16L. Probe: 143→151 tools, 8 new names exact.
  Full gate 2255 passed / 4 skipped / 8 deselected; lint-imports 8 kept / 0 broken;
  tests/screening 85 passed.

=== P3c CLOSED === 4 tasks A–D, commits e379332…7428597 (docs 9bc89c8), server 143→151 tools,
full gate 2255 passed / 4 skipped / 8 deselected, lint-imports 8 contracts kept / 0 broken.
Next sub-phase: per roadmap — remaining phases TBD (check roadmap / user direction).

## P3d — storage＋prompts (design line 90)

- Docs dc87ad0: bawan/p3d-impl-map.md (R1–R6) + bawan/p3d-porting-contract.md (§0–§6, 12 spec
  nodes traced, all confirmed in store). R1: the 13 tool names referenced by TWSE prompt
  templates (of 80 refs) are NOT registered in bawan (151 tools) — verified P2 coverage gap
  (TWSE defines them via spec tables / plain defs), ruling: do NOT port in P3d; server wiring
  gap-tolerant (tags from resolvable refs + warning), registry verbatim. FOLLOW-UP (open):
  port the 13 TWSE tools — names in impl-map R1.
- Task A 3df7ba4: storage — serde.py 264L + cache.py 483L verbatim ports (§2 headers;
  §1 import rewrites only; filtered diff vs maverick refs EMPTY incl. lazy redis import at
  cache.py:330). pyproject: +msgpack>=1.2.1, +redis[hiredis]>=8.0.1 core deps, +redis marker;
  uv.lock +187. Tests: test_serde.py 82L + test_cache.py 208L + test_cache_redis_expiry.py 91L
  (fake redis object; clock fixture local; no conftest needed — maverick tests/platform has none).
  Gates (orchestrator re-verified independently): scoped 34 passed; full 2289 passed / 4 skipped /
  8 deselected; lint-imports 8 kept / 0 broken. Ruff: 0 introduced; 6 inherited tolerated 1:1
  (BLE001×5 + S110×1; port lines = ref lines +2). Verbatim stragglers accepted: cache.py:25
  logger name "maverick.platform.cache" — consistent with telemetry.py:97/:116 "maverick" root
  hierarchy already ported in P3b. Env lesson: `uv sync` must carry --extra backtesting --extra dev
  (plain sync strips extras; restored, full gate green).
- Task B 20531b7: prompts — bawan/prompts/ registry 75L (R2a discovery prefix
  "bawan.prompts." only change) + 9 templates byte-verbatim + bawan/platform/prompts.py
  98L (maverick server/prompts.py, §1 import → bawan.backtest.tools_support; R2b placement
  note) + server.py gap-tolerant wiring +30 (capture RegisteredTools; try prompt_tags →
  LookupError → TOOL_REFERENCE.findall fallback, tags from resolvable refs, warning w/ sorted
  missing; workflow prompts after templates). Tests: test_prompt_registration_unit.py 96L
  (1 xfail strict: pre_trade_risk_scan tag union gains tdcc in bawan because registry.py:57
  tags get_company_board_shareholdings/get_company_insider_holding_changes under bawan.chips
  {tdcc,twse,tpex,mops}, TWSE package-granular tags stay tdcc-free; taifex {taifex} and
  institutional_flow {twse,tpex,taifex,mops,tdcc} match; TWSE expectations kept per §5) +
  test_prompt_tool_references_unit.py 93L (KNOWN_GAP=13, missing ⊆ KNOWN_GAP) +
  test_platform_prompts.py 56L. ORCHESTRATOR VERIFIED: fidelity diffs CLEAN (9 templates
  header-only; registry = header + R2a line; platform/prompts.py = placement note + import
  rewrite); probe 151 tools / 12 prompts, 8 warning lines exactly per R1 counts
  (6/1/1/1/1/1/7/1, taifex silent); scoped 14 passed + 1 xfailed; lint-imports 8 kept /
  0 broken; ruff 8 findings all verbatim-inherited (registry UP035/UP006×7 = ref typing
  imports, test S102 = ref exec; worker fixed its own I001); full suite 2303 passed /
  4 skipped / 8 deselected / 1 xfailed, zero failures.

=== P3d CLOSED === 2 tasks A–B, commits 3df7ba4 + 20531b7 (docs dc87ad0/31dc766), server
151 tools / 12 prompts, full gate 2303 passed / 4 skipped / 8 deselected / 1 xfailed,
lint-imports 8 kept / 0 broken. Follow-up (open): port 13 TWSE tools missing from prompts'
reference set (impl-map R1 names) — would retire the gap warnings and complete tag unions.
Next sub-phase: P4 research＋evals per design line 91 — awaits user authorization.

## P3e — 13 prompt-referenced tools (close P2 coverage gap)

Docs: 55e10dc (impl-map R1–R6 + porting contract). Implementation commit 400c781 —
13 tools ported verbatim (gap-list only per R1, factory spec tables per R2, cross-package
tpex_flows import per R3, exright un-defer R4): company/basic_info.py ×3
(get_company_profile, get_company_eps_statistics, get_market_disposal_stocks),
company/esg.py ×1 (get_company_governance_info), company/financials.py ×3
(get_company_profitability_analysis, get_company_quarterly_audit_variance,
get_company_quarterly_earnings_forecast_achievement), trading/market.py ×4
(get_financial_program_abnormal_recommendations, get_suspended_day_trading_announcement,
get_margin_loan_restrictions_announcement, get_securities_trading_changes),
history/exright_indices.py ×1 (get_daily_day_trading_targets, P2a deferral retired),
otc/history.py ×1 (get_otc_institutional + OTC_SECTS).
Worker churn: TWO delegate runs died mid-edit (watchdog/compress); orchestrator finished
inline — fixed _CaptureRegistrar kwarg compat (3 files, _CaptureMCP precedent),
TOOL_NAMES/TOOLS/HISTORY_GROUP_TOOLS +1 each (+renames), retired KNOWN_GAP to
frozenset() with bidirectional integrity assert, fixed 當→當 comment slip + EOF newline
in exright_indices.py. ORCHESTRATOR VERIFIED: fidelity diffs CLEAN (otc verbatim; exright
verbatim after fix); probe 164 tools; lint-imports 8 kept / 0 broken; full suite
2313 passed / 4 skipped / 8 deselected / 1 xfailed, zero failures.

=== P3e CLOSED === commit 400c781 (docs 55e10dc), server 164 tools / 12 prompts,
prompt-reference gap warnings RETIRED (KNOWN_GAP empty, bidirectional test).
Next sub-phase: P4 research＋evals per design line 91 — user pre-authorized (m09166).
