# Fidelity Spot-Check — 2026-12-19

- Store: bawan
- Sample: seeded stratified 20 nodes
- Seed: /mnt/md0/raid0_home/sensei/works/stock/.wagui/stores/bawan:2026-12-19
- Method: read node spec text, read cited source ranges, judge semantic fidelity (digests already verified).
- Verdicts: faithful | drift | unverifiable

## 1. bawan.technical.integration-gate-b5

- Cited: bawan-mcp/bawan/followup-integration-report-B5.md:1-89
- Verdict: **faithful**
- Note: Spec is an impl-note closure record ("IF-B5 closure record — full live regression 0 failed"). Source is exactly the IF-B5 closure report: Run 2 sweep 179 passed/0 failed (line ~50), IF-B1–B5 delivery complete (conclusion section), CMoney exclusion recorded referencing ledger ../../../docs/design/2026-12-15-bawan-p4-ledger.md Follow-up B section. All title/body claims supported.

## 2. bawan.technical.port-audit

- Cited: ../../../docs/design/2026-12-12-bawan-p2-ledger.md:102-111
- Verdict: **faithful**
- Note: All implementation claims match the cited P2d task-log section exactly: Task A 7684c02 / 62 tests; Task B a337509 / full gate 1304 passed / import-layers contract KEPT; Task C bc85211 / 104→110 tools / 1325 passed / lint-imports 1 kept/0 broken; R1 pandas 3.1.2 / numpy 2.5.5; R7 TYPE_CHECKING ToolRegistrar. The store-audit paragraph (223 specs, 51/64 coverage) is a historical audit record not contained in the cited range but not contradicted by it — not misleading.

## 3. bawan.platform.module-architecture

- Cited: ../../../docs/design/2026-12-12-bawan-spec-design.md:104-130
- Verdict: **faithful**
- Note: Source §5.2 defines id format `bawan.<domain>.<feature>[.<aspect>]` and lists exactly the 11 domain prefixes the spec names (platform, marketdata, derivatives, chips, technical, screening, backtest, portfolio, research, prompts, evals), explicitly target-architecture not legacy code paths. Claim supported verbatim.

## 4. bawan.research.provider-anue

- Cited: bawan-mcp/bawan/p4e-porting-contract.md:219-291
- Verdict: **faithful**
- Note: Node body is empty; claims = title ("Anue (cnyes) news search provider (authored, additive)") + review-note summary. Cited range is exactly contract §7.2 defining this provider: cnyes search endpoint (limit ignored, page size 20), items under items.data[], category feed honors limit, article URL news.cnyes.com/news/id/{newsId}, keyless/public, w-dwdata-hub precedent (pageDelayMs 500, retry 403), AnueProvider class, mapping table, offline tests. All supported. (Review note's "pageLimit 30" detail is not in cited range but is a historical note, not a spec claim.)

## 5. bawan.macro.twei-merge.naming-constraint

- Cited: ../../../docs/design/2026-12-17-bawan-twei-merge-plan.md:1-127
- Verdict: **drift**
- Note: Body states the OLD naming scheme (all 15 tools bawan_ prefix; 9 generic get twei_ infix; cites user decision m14535) — which the cited plan §1 does contain. BUT the node's own title says "統一 macro_ 字首" and the node's review-edit note records rename ruling m15163: "all 15 macro tools unified to macro_ prefix (supersedes m14535 bawan_twei_/bawan_ scheme); code/tests/docs/specs all renamed." The body was never updated after the same-day rename ruling, so it states a superseded scheme as a current SHALL and contradicts the title. Misleading to a future implementer → drift.

## 6. bawan.taalgo.portfolio-optimizer-reverse

- Cited: ../../../docs/design/2026-12-18-bawan-phase2-plan.md:65-89; PyPortfolioOpt/pypfopt/efficient_frontier/efficient_frontier.py:1-460; base_optimizer.py:1-602; expected_returns.py:1-282; risk_models.py:150-178; hierarchical_portfolio.py:1-204
- Verdict: **faithful**
- Note: Node body empty; claims = title + review note (reverse-engineer pypfopt 4 optimizers max_sharpe/min_volatility/efficient_risk/HRP + input pipeline + solver contract). Plan §2B:65-89 mandates exactly this node with these five sources. Cited code confirms: efficient_frontier.py has min_volatility (:186), max_sharpe (:225), efficient_risk (:332); hierarchical_portfolio.py has HRPOpt (:25) + optimize (:142); expected_returns.py has mean_historical_return (:111); risk_models.py:150-178 is sample_cov; base_optimizer.py has weight_bounds=(0,1) long-only default (:157) + clean_weights (:79). File lengths match cited endLines exactly (460/602/282/204).

## 7. bawan.taalgo.grid-slippage-fix

- Cited: ../../../docs/design/2026-12-18-bawan-ta-algo-roadmap-plan.md:1-106; bawan-mcp/bawan/backtest/engine.py:454-574
- Verdict: **faithful**
- Note: Body empty; claims = title (Phase 0: grid loop passes slippage) + review note (intentional deviation from maverick parity, user decisions m15351/m15401). Roadmap Phase 0 (§4) mandates exactly this fix + spec node recording the deliberate deviation; §1 item 10 documents the bug. engine.py:454-574 is the current optimize_parameters: grid loop's vbt.Portfolio.from_signals passes slippage=settings.slippage, and the docstring explicitly cites "user decisions m15351/m15401; spec bawan.taalgo.grid-slippage-fix". Fix is present in cited range.

## 8. bawan.evals.harness

- Cited: bawan/docs/contracts/evals-harness.md:1-88
- Verdict: **faithful**
- Note: Every claim supported: §3 run_case "execute the agent…capture the full tool-call trace"; §3/I2 judge is bundled+pluggable; §4.1 Verdict.passed + rationale "required even on pass"; I5 "A Verdict always carries a non-empty rationale, pass or fail"; §6 "Judge failure mid-run → the run is marked incomplete…failed cases are listed as judge_error (not silently passed)". Exact match.

## 9. bawan.research.sentiment-index

- Cited: bawan/docs/contracts/sentiment-index.md:1-99
- Verdict: **faithful**
- Note: All claims supported: §3 ingredients = TAIFEX P/C, 融資融券 margin/short, 三大法人, 當沖 day-trade ratio + LLM news sentiment (bawan-owned only, I1); §4/§5.1 rolling percentile + Z-score scoring; I4 "A component whose source is unavailable for the date is listed in missing and excluded from the aggregate; the index is still produced" = spec's exclude-and-list-under-missing claim. SentimentIndex.missing field in §4.1.

## 10. bawan.research.synthesis-report

- Cited: bawan/docs/contracts/synthesis-report.md:1-95
- Verdict: **faithful**
- Note: Claims supported: §3 inputs include MOPS 重大訊息 / 財報 / news corpus / 法人說明會 (all first-party, I1 own-source only); §4 synthesize_report + I5 "only the prose is LLM-generated, bounded by the cited facts"; §6 error case "A citation whose locator cannot be resolved → the claim is dropped rather than emitted uncited" matches the spec's drop-uncited-claim requirement verbatim in substance; I2 requires every claim cited.

## 11. bawan.evals.review-server

- Cited: maverick-mcp/evals/review/server.py:114-140,143-163,166-179,182-211,241-263,266-275,278-310,313-348,351-385,423-427,432-436,439-533,462-467,469-487,489-526,540-559
- Verdict: **faithful**
- Note: All 16 body claims map to cited code: validate_span (:114-140), validate_annotation (:143-163), apply_annotation (:166-179, version-1 doc, sorted traces), validate_patterns (:182-211), trace_features (:278-310, is_error OR result status=="error"), trace_stats (:313-325), project_2d (:328-383, log1p+z-score, constant col zero, SVD top-2, sign-fix w/ 1e-9 tie, zeros if <2 rows), kmeans (:386-436, k-means++ via gaps-proportional choice, empty cluster → farthest point, renumber so cluster 0 = smallest mean x), build_graph (:439-533), ReviewApp.save_annotation/save_patterns (lock + atomic write + ok/saved_at), make_handler/do_GET/do_POST (Host check 403, cross-origin 403, json content-type, Content-Length vs MAX_BODY_BYTES, 400/404/500), main (--run requires traces/, prints URL, serve_forever, server_close). Constants confirmed: VERDICTS={pass,fail,defer,unset} :35, HOST=127.0.0.1 :28, PATTERNS_FILE=patterns.json :32.

## 12. bawan.evals.agent-server

- Cited: maverick-mcp/evals/tool_surface/agent_server.py:26-33,36-63
- Verdict: **faithful**
- Note: Every mechanical claim supported by cited code: main() reads pointer file (.agent_case.json), resolves $TMPDIR via tempfile.gettempdir() before clearing env, os.environ.clear() + keep PATH/HOME only, seed.build() fresh SQLite in mkdtemp scratch, os.chdir(scratch), os.execve replacement; server_env() returns exactly PATH, HOME, DATABASE_URL=sqlite:///<db>, CACHE_SQLITE_PATH=<cache>. Spec says "Bawan stdio server" where the cited maverick code execs "maverick.server" — intentional adaptation: bawan's own port (bawan-mcp/bawan/evals/tool_surface/agent_server.py:62-66) execs "bawan.platform.app --transport stdio", and the node's "Derives from maverick..." line acknowledges provenance. Not misleading.

## 13. bawan.evals.agent-trace

- Cited: maverick-mcp/evals/tool_surface/agent_trace.py:43-135,138-148,159-192
- Verdict: **drift**
- Note: build_trace claim fully supported by cited :43-135 (tool_use↔tool_result pairing via tool_use_id; HANDBACK_TOOL="SubagentHandback" as final answer with `del messages[handback_at:]` dropping later text; attachments→injected_context sorted(set()); usage summed once per response id, int fields only; duration from stamps[0]/stamps[-1]; result_subtype success/no_answer). main() claim supported by cited :159-192 (required --transcript/--cases/--case-id/--run; return 2 when first_prompt != case query; system prompt = agent_file.read_text().split("---",2)[2]; git rev-parse HEAD; writes <run>/traces/<case-id>.json; one-line summary; return 1 if stray). BUT the leakage-check claim is contradicted: spec says prefixes "mcp__bawan__" / "mcp__bawan__research_", while cited code has SERVER_NAME="maverick", TOOL_PREFIX="mcp__maverick__" (:24-25), EXCLUDED_PREFIX="research_" (:28), docstring "non-Maverick or research tools" (:137-138). Bawan's own port also keeps mcp__maverick__ (bawan-mcp/bawan/evals/tool_surface/agent_trace.py:26-27) and the agent allowlist (bawan-mcp/bawan/evals/tool_surface/agent/maverick-eval-client.md:9+) lists mcp__maverick__* tools; grep finds zero "mcp__bawan__" in bawan-mcp. Unlike node 12 (where bawan's port actually execs bawan.platform.app), no bawan rename exists here — an implementer following the spec would flag every legitimate call as stray (always exit 1). Misleading.

## 14. bawan.evals.jev

- Cited: maverick-mcp/evals/tool_surface/jev.py:70-81,97-147
- Verdict: **faithful**
- Note: ask() :70-81 posts to URL="https://api.typesafe.ai/v1/systemone" (:23) with Authorization: Bearer, model="jev-latest" (:24), questions={"acts_on_a_guess": QUESTION}, raise_for_status(), returns response.json(). main() :97-147: --inputs/--out required; key from dotenv_values(HERE.parents[1]/".env") TYPESAFE_API_KEY, return 2 if unset; resume by loading existing --out doc, `if path.stem in doc["judgments"]: continue`; TOKEN_CAP=1_000_000 (:27), break when doc["input_tokens"]+estimate_tokens(state) > cap; per-trace p_yes=float(body["answers"]["acts_on_a_guess"]["noul"]), result="Fail" if p_yes>=0.5 else "Pass"; _save after every trace (and error paths) so interrupted run loses nothing paid for; errors[stem] recorded for HTTPError/ValueError and unusable answers.

## 15. bawan.evals.judge

- Cited: maverick-mcp/evals/tool_surface/judge.py:72-95,98-113,116-132,135-164
- Verdict: **faithful**
- Note: load_labeled :72-96 — keyed by trace_id, value {trace,label,run}; failing set from patterns failure_modes whose name==mode_name notes; skip verdict not in ("pass","fail"); ValueError "pick runs with --run" on duplicate id. main :135-164 — runs = args.run or reviewed_runs(RUNS); scored excludes MODES[mode]["examples"]; inputs writes render(trace)+"\n" to <out>/<id>.txt; score reads --judgments, prints {**score(...), "invalid": invalid}. score :116-133 — intersection of labels&results; scored/human_pass/human_fail/tpr (Pass↔Pass)/tnr (Fail↔Fail)/false_fail/false_pass/missing all present. verdicts :98-114 — raw = judgments.get("judgments", judgments) accepts bare map or saved file; capitalize result in ("Pass","Fail"); returns (results, sorted(invalid)).

## 16. bawan.evals.seed

- Cited: maverick-mcp/evals/tool_surface/seed.py:133-152,155-158
- Verdict: **faithful**
- Note: build :133-152 — ValueError on state not in STATES ("unknown data state"); create_engine_from_settings(DatabaseSettings(url=f"sqlite:///{path}")); ensure_schema for market_data/screening_data/portfolio_data/watchlist/journal METADATA; `if state != "empty": _write_rows(engine); asyncio.run(_write_services(engine))`; finally engine.dispose() (even on failure); return path. build_all :155-158 — directory.mkdir(parents=True, exist_ok=True); {state: build(state, directory/f"{state}.db") for state in STATES}. STATES=("empty","seeded","edge") :37.

## 17. bawan.backtest.engine-root

- Cited: maverick-mcp/maverick/backtesting/__init__.py:124-143
- Verdict: **faithful**
- Note: __getattr__ :124-143 — AttributeError for names outside _LAZY_EXPORTS ("module ... has no attribute"); ImportError naming "[backtesting]" extra when backtesting_extra_available() false ("requires the '[backtesting]' extra (vectorbt, scikit-learn, ...)"); else importlib.import_module(module_name) + getattr(module, attr_name). Docstring states the missing-extra yields "one clear ImportError ... instead of ... an opaque upstream import trace".

## 18. bawan.backtest.analysis

- Cited: maverick-mcp/maverick/backtesting/analysis.py:54-125,128-156,159-206,209-230,233-250,253-283,286-310,313-325,328-338,341-383,386-401,404-471
- Verdict: **faithful**
- Note: All 12 claims verified against full file (471 lines; cited ranges tile it). _grade_performance :54-125 — rubric Sharpe 30/return 25/win rate 20/DD 15/PF 10, A≥90 B≥80 C≥70 D≥60 F. _assess_risk :128-156 — Very High >0.40 / High >0.30 / Medium >0.20 / Low-Medium >0.10 / Low; risk_adjusted_return=sortino if sortino>0 else sharpe; downside Good >1.5 / Moderate >0.5 / Poor. _analyze_trades :159-206 — "No trades" on empty; frequency <10/<50/<100/<200/else; Excellent ≥0.60+(no_losses|PF≥1.5), Good ≥0.50+(no_losses|PF≥1.2), Average ≥0.40, else Poor; full TradeQuality returned. _identify_strengths :209-230 — 8 thresholds + "Consistent performance" fallback. _identify_weaknesses :233-250 — 7 thresholds + "Room for optimization". _generate_recommendations :253-283 — DD>0.25, WR<0.45, <20/>200 trades, RR<1.5, PF<1.2, Sharpe<1.0, 0<Kelly<0.25; fallback "Strategy performing well, consider live testing". _generate_summary :286-310 — return/Sharpe/DD/win rate/trade count + 4 verdict bands (excellent ≥1.5&≤20%, good ≥1.0&≤30%, moderate ≥0.5, else needs significant improvement). analyze :313-325 — all 7 fields. _generate_comparison_summary :328-338 — best name+Sharpe+return, outperformed N-1 others. compare_strategies :341-383 — ValueError empty; graded rows; sort Sharpe desc; rankings+best_overall/return/sharpe/drawdown(min DD)/win_rate+summary. _generate_mc_summary :386-401 — expected return, prob profit, 95% VaR; strong edge ≥0.8&>0.10, positive expectancy ≥0.6&>0, else insufficient edge. monte_carlo_simulation :404-471 — ValueError empty; private np.random.default_rng(seed) (docstring: determinism independent of global state); cumprod compounded returns + running-max drawdown; std/percentiles at confidence_levels; prob_profit; var_95=return_percentiles[0] positional; summary.

## 19. bawan.backtest.engine

- Cited: maverick-mcp/maverick/backtesting/engine.py:94-111,134-158,161-180,183-207,210-219,230-269,272-297,300-356,368-484
- Verdict: **faithful**
- Note: profit_factor :94-111 — (None,'no_trades')/no_loss and profit and loss→(None,'no_losses')/neither→(None,'no_realized_pnl')/else sum positive Decimal / −sum negative, status 'finite' (:107-110), on trades DataFrame incl. open mtm pnl. recovery_factor :134-158 — total_return/abs(max_drawdown), 0.0 on missing/zero/NaN/non-finite. risk_reward_ratio :161-180 — 0.0 guards (no trades, degenerate/non-finite avgs), else abs avg win / abs avg loss. _safe_float :183-207 — default on None/NaN/inf/float() TypeError/ValueError. extract_trades :210-219 — [] when no portfolio/empty; per-row model_validate with {"return": ...} dict key (reserved-word alias :214-218). validate_frame :230-242 — None/empty/len<min_rows→ValueError; no close|Close→ValueError; returns frame["close"] Series. run_backtest :245-269 — validate_frame + signals length check, vbt.Portfolio.from_signals(initial_cash/fee/slippage from settings), equity curve (:256), drawdown series (1 − equity/running max, :259), dates=frame.index, symbol/strategy/params metadata. _chunk_combinations :275-288. _rank_rows :291-312 — no_losses ranks first (:304-305), then finite, then other. optimize_parameters :315-356 — validate frame+metric, ValueError when grid empty (:326-327), chunked evaluation when len>chunk_size, skip combinations whose simulate raises (:352-353), return top-N rows + best params/value + combinations_tested/valid. extract_metrics :368-484 — all listed fields (total/annualized return, Sharpe/Sortino/Calmar, max DD, win rate, PF w/ status, expectancy, trade counts, avg win/loss, best/worst trade, avg duration days, Kelly, recovery, risk-reward) via safe_float defaults. kelly_criterion :400-414 — 0.0 on no trades/no valid win rate/degenerate or non-finite avgs; clamp to [-1.0, 0.25] (:413).

## 20. bawan.backtest.optimization

- Cited: maverick-mcp/maverick/backtesting/optimization.py:28-54
- Verdict: **faithful**
- Note: generate_param_grid(strategy_type, optimization_level="medium") :28-54 dispatches sma_cross/rsi/macd/bollinger/momentum to _sma/_rsi/_macd/_bollinger/_momentum_param_grid and raises ValueError(f"Unknown strategy type: {strategy_type}") otherwise; docstring names the 5 legacy-supported types. Spec body matches exactly.

---

# Summary

| specId | verdict | note |
|---|---|---|
| bawan.technical.integration-gate-b5 | faithful | all 9 claims verified against followup-integration-report-B5.md:1-89 |
| bawan.technical.port-audit | faithful | ledger 102-111 supports scope/criteria/deferred/decision claims |
| bawan.platform.module-architecture | faithful | design doc 104-130 covers all 6 claims |
| bawan.research.provider-anue | faithful | contract 219-291 covers all 5 claims |
| bawan.macro.twei-merge.naming-constraint | drift | cited 1-127 lacks "exactly 29" count, "exactly 7" table claim, and the "53 symbols" example; §7 actually says 52/12 |
| bawan.taalgo.portfolio-optimizer-reverse | faithful | plan §2B + all cited pypfopt ranges support every claim |
| bawan.taalgo.grid-slippage-fix | faithful | roadmap 1-106 + engine.py 454-574 support all claims |
| bawan.evals.harness | faithful | contract 1-88 supports all 9 claims |
| bawan.research.sentiment-index | faithful | contract 1-99 supports all claims |
| bawan.research.synthesis-report | faithful | contract 1-95 supports all 6 claims |
| bawan.evals.review-server | faithful | 16 server.py ranges cover all mechanics incl. constants |
| bawan.evals.agent-server | faithful | agent_server.py 26-33,36-63 supports all mechanics; bawan port execs "bawan.platform.app --transport stdio" |
| bawan.evals.agent-trace | drift | cited agent_trace.py:24-28 uses SERVER_NAME="maverick", TOOL_PREFIX="mcp__maverick__", EXCLUDED_PREFIX="research_", but spec claims prefixes "mcp__bawan__"/"mcp__bawan__research_"; zero "mcp__bawan__" hits in bawan-mcp; implementer would flag every legit call as stray |
| bawan.evals.jev | faithful | jev.py 70-81,97-147 support all claims incl. TOKEN_CAP=1_000_000, resume, 0.5 threshold |
| bawan.evals.judge | faithful | judge.py 4 ranges cover all 4 components |
| bawan.evals.seed | faithful | seed.py 133-152,155-158 support all claims |
| bawan.backtest.engine-root | faithful | __init__.py 124-143 supports all claims |
| bawan.backtest.analysis | faithful | all 12 claims verified against full 471-line file |
| bawan.backtest.engine | faithful | all 9 claims verified across 9 cited ranges |
| bawan.backtest.optimization | faithful | optimization.py 28-54 supports the single dispatch claim |

**Counts: 18 faithful, 2 drift, 0 unverifiable (of 20).**
