# bawan spec store — verification report

_Generated 2026-12-12 by the authoring run (inline execution). Store: `.wagui/stores/bawan`, sourceRoot `stock/`._

## Scope

bawan is a **greenfield** spec store (no bawan code yet) authored from two existing spec stores —
`twsemcp` (priority reference, TW market) and `maverick` (market-agnostic adopt candidates) —
classified in `bawan/FEATURE-MAP.md` and grounded in `bawan/2026-12-12-bawan-spec-design.md`.

Every node is a **derived** node citing its old-store source files (path = `TWSEMCPServer/` or
`maverick-mcp/` + old repo path, digest copied verbatim and re-verified against the current file),
or a **NEW** self-built node citing a real contract artifact under `bawan/docs/contracts/` or a
grounding range in the design doc. Granularity A (feature-level). All nodes are `status=under_review`;
**the agent never auto-confirms** — the user adjudicates confirm/reject.

## Totals

- **223 nodes**: 217 `requirement` + 6 `design-decision` (impl-note / test-case / constraint = 0).
- **By phase**: ① platform+symbol 20 / ② core data layer 116 / ③ backtest+portfolio+screening+storage+prompts 62 / ④ research+evals+self-built 25.
- **By domain**: marketdata 66, backtest 27, chips 26, platform 26, derivatives 17, research 15, portfolio 13, prompts 11, evals 8, screening 7, technical 7.
- **Provenance**: 690 old nodes consolidated into 214 feature-nodes; 9 NEW self-built/contract nodes.

## Gate 1 — full citation verification (`spike/scripts/verify-store.ts`)

`{ checked: 700, passed: 700, unverified: 0, failed: [], rate: 1.0 }`

All 700 source citations across the 223 nodes resolve to an existing file with a matching
`sha256` digest for the cited line range. **No drift, no re-anchors needed.**

## Gate 2 — reverse report (MCP `wg_reverse_report`)

`{ total: 223, byStatus: { under_review: 223 }, unknownCount: 0, unknownIds: [], passRate: { passed: 223, total: 223, rate: 1.0 } }`

No unknown/edge-dangling ids; every node's citations pass.

## Gate 3 — fidelity spot-check (MCP `wg_verify_citations sample:20`)

Seeded stratified sample (seed `<storeRoot>:2026-12-12`), 20 nodes (evals/backtest/research-heavy):

- **Digest level: 20/20 verified, rate 1.0.**
- **Semantic level (body DESCRIBES the cited code): 7/7 FAITHFUL** on the highest-risk reads:
  - **NEW hand-authored nodes (4/4 faithful):** `bawan.evals.interface` (ubiquitous language; design §5.3),
    `bawan.evals.harness` (run_case/judge/Verdict/rationale-I5/judge_error),
    `bawan.research.sentiment-index` (TAIFEX P/C + 融資融券 + 三大法人 + 當沖 + news; percentile/Z-score; I4 degradation),
    `bawan.research.synthesis-report` (MOPS 重大訊息 + 財報 + news + 法說會; I2 every-claim-cited).
  - **`bawan.backtest.engine`** (MERGED 9-source node) faithful: body (metric-extract / extract-trades /
    kelly-clamp / profit-factor / recovery-factor / risk-reward / run-backtest / validate-frame) matches
    `maverick-mcp/maverick/backtesting/engine.py` `_extract_metrics` L230-269 + `_validate_frame` L94-111.
  - **`bawan.evals.judge`** faithful: `load_labeled` (KeyError/dup-case ValueError, skip non pass/fail) matches
    `maverick-mcp/evals/tool_surface/judge.py` L72-95.
  - **`bawan.backtest.service-ml`** faithful: `run_ml_strategy_backtest` (default 730d, len<200 ValueError,
    train<100 ValueError) matches `maverick-mcp/maverick/backtesting/service_ml.py` L65-90.

**Semantic fidelity on spot-check = 100% (gate ≥90% MET).** Derived nodes inherit fidelity from the original
reverse-run bodies (twsemcp spot-check 20/20 FAITHFUL; maverick verified) plus the mechanical recast
(server-name swaps only: TWSE/MAVERICK MCP SERVER → BAWAN SERVER; component actors unchanged). The
highest-risk merged node (engine, 9 sources) is faithful.

## Gate 4 — coverage vs FEATURE-MAP (read-only diff)

All **43 KEPT FEATURE-MAP rows** are covered by ≥1 node. Per-row node counts:

| row | nodes | row | nodes | row | nodes | row | nodes |
|-----|-------|-----|-------|-----|-------|-----|-------|
| A1 | 16 | B1 | 2 | F1 | 4 | G1 | 4 |
| A2 | 2 | B2 | 6 | F3 | 3 | G2 | 2 |
| A3 | 6 | B3 | 3 | F4 | 1 | G3 | 2 |
| A4 | 13 | B4 | 1 | F5 | 3 | G4 | 2 |
| A5 | 4 | B5 | 1 | F7 | 1 | G5 | 1 |
| A6 | 7 | B6 | 4 | F8 | 1 | G6 | 2 |
| A7 | 1 | C | 28 | F9 | 13 | H1 | 5 |
| D | 7 | E | 7 | F-fetch-frame | 1 | H2 | 2 |
| H | 8 | I1 | 5 | I2 | 7 | I3 | 3 |
| I4 | 2 | I5 | 4 | I6 | 3 | I7 | 8 |
| J | 11 | K | 13 | | | | |

- **F2 (績效指標) & F6 (蒙地卡羅) — covered, not gaps.** The inventory tags each bawan node with one
  *primary* row, so F2/F6 show no dedicated node, but their functions are grounded inside merged nodes:
  F2 (kelly / profit-factor / recovery-factor / risk-reward) → `bawan.backtest.engine` + `bawan.backtest.analysis`;
  F6 (monte-carlo-simulation) → `bawan.backtest.analysis` + `bawan.backtest.service` + `bawan.backtest.tools`.
  Verified by EARS-body + source grep. **0 true coverage gaps.**
- **A8 (美股/全球 yfinance/Finviz/VIX) & I8 (文件目錄檢查/打包 dev tools) — correctly excluded** per FEATURE-MAP
  (A8 不在 bawan 網域; I8 各自保留原樣，不納入 bawan 規格). No nodes, as intended.
- Extra structural rows `design§5.2` (module-architecture) and `決策#5` (symbol-namespace) are the two
  design-decision nodes; `F-fetch-frame` is the backtest data-adapter junction node. All intentional.

## Re-anchors

**None.** No `digest_mismatch` was encountered; all copied provenance digests matched the current files
throughout phases ①–④ (the old stores are stable; bawan cites them read-only).

## Housekeeping

- **Stray probe deleted:** Task 0's probe node `bawan.platform.block-trades` (an exact duplicate of
  `bawan.chips.bfiauu`, created to prove the harness) was removed before final verification. The store
  settled at the correct 223 (MCP reopen confirmed `specCount=223`).

## Verdict

All four gates **PASS**: citations 700/700, reverse-report 0 unknown, fidelity 20/20 digest + 7/7 semantic,
coverage 43/43 KEPT rows (0 true gaps). The store is complete and ready for the user's single review
(dossier: `bawan/dossier/index.html`). The user adjudicates confirm/reject per node; the agent does not confirm.
