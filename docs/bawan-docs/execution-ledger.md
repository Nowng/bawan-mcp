# SDD ledger — plan: /mnt/md0/raid0_home/sensei/works/stock/bawan/2026-12-12-bawan-spec-authoring-plan.md

## Setup rulings (executing-plans adapted for spec-authoring, non-git workspace)
- Ruling: git worktree / BASE commits / task-done commit ranges → N/A — stock/ is NOT a git repo; the "commits" are SpecStore upserts. Cost if wrong: none (no git history to lose; the store + audit events.jsonl are the record).
- Ruling: test-driven-development RED→GREEN → N/A — this plan authorS spec nodes, no code; the proof gates are verify-store.ts (rate=1), fidelity spot-check (≥90%), coverage vs FEATURE-MAP. Cost if wrong: a malformed node could slip past a gate — mitigated by parseSpecNode+upsert (same path as MCP tool) and the per-phase verify.
- Ruling: task-start/task-done/sdd-workspace scripts → N/A (git-dependent); ledger maintained manually here. Cost if wrong: lose the git-integrated progress view — compensated by this ledger.
- Final review: WILL dispatch a fresh reviewer via acp_delegate (preferred path), not self-review.

## Task status
- Task 0 (harness) — COMPLETE
- Task 1 (inventory) — COMPLETE (223-node scope lock)
- Task 2 (phase ① platform+symbol) — COMPLETE (20 nodes, 44/44 citations)
- Task 3 (phase ② core data layer) — COMPLETE (116 nodes)
- Task 4 (phase ③ backtest/portfolio/screening/storage/prompts) — COMPLETE (62 nodes)
- Task 5 (contracts + phase ④ research/evals) — COMPLETE (25 nodes; 3 contract artifacts)
- Task 6 (verification) — COMPLETE (all 4 gates PASS)
- Task 7 (dossier export + present + record decisions) — COMPLETE: user confirmed all 223 nodes (2026-12-12)

## Task 1 — COMPLETE (2026-12-12)
- `bawan/scripts/build-inventory.py` → `bawan/scripts/inventory-data.json` (223 nodes: ①20/②116/③62/④25; 214 groups + 9 new).
- `bawan/scripts/build-inventory-doc.py` → `bawan/docs/node-inventory.md` (107KB reviewable projection). Provenance 690/690 old-node digests match current files.
- Self-review PASS (scope-lock doc; within design §9 target 200–280).

## Task 2 — COMPLETE (2026-12-12) — phase ① platform + symbol namespace (20 nodes)
- 20 nodes upserted via author-nodes.ts; `verify-store.ts` 44/44 citations passed. design-decision: module-architecture (design§5.2), symbol-namespace (決策#5).

## Tasks 3–5 — COMPLETE (2026-12-12) — phases ②③④ (203 nodes)
- `bawan/scripts/build-drafts.py` emits `/tmp/bawan-phase<N>.skeleton.json`; `bawan/scripts/adapt-bodies.py <phase>` mechanical first-draft (single→recast verbatim; multi→merge recast sentences + "Derives from" line; new→placeholder). Recast = server-name swaps only (TWSE/MAVERICK MCP SERVER→BAWAN SERVER); component actors unchanged; bare "TWSE <data>" kept.
- 7 NEW nodes hand-authored (`bawan/scripts/new-bodies.json`): backtest.data-adapter, screening.value-api, screening.momentum-api, evals.interface (design-doc grounding); research.sentiment-index, research.synthesis-report, evals.harness (contract grounding).
- 3 contract artifacts authored: `bawan/docs/contracts/{sentiment-index,synthesis-report,evals-harness}.md`.
- `bawan/scripts/build-merge.py <phase>` merges authored bodies into skeleton → `/tmp/bawan-phase<N>.json`; driver upsert 116+62+25 created, failed:[].

## Task 6 — COMPLETE (2026-12-12) — verification, all gates PASS
- Gate 1 verify-store.ts: {checked:700, passed:700, unverified:0, failed:[], rate:1.0}.
- Gate 2 wg_reverse_report: {total:223, under_review:223, unknownCount:0, passRate:223/223 rate 1.0}.
- Gate 3 fidelity: wg_verify_citations sample:20 digest 20/20 rate 1.0; semantic 7/7 FAITHFUL (4 new + backtest.engine[9-src merge] + evals.judge + backtest.service-ml).
- Gate 4 coverage: 43/43 KEPT FEATURE-MAP rows covered; F2/F6 grounded in engine/analysis/service nodes (single-primary row tags, not gaps); A8/I8 correctly 0 nodes. 0 true gaps.
- Re-anchors: none (no digest_mismatch). Housekeeping: deleted stray Task-0 probe `bawan.platform.block-trades` (exact dup of `bawan.chips.bfiauu`) → store settled at 223.
- Report: `bawan/docs/verification-report.md`.

## Task 7 — dossier exported (2026-12-12)
- `npx tsx spike/scripts/export-dossier.ts .wagui/stores/bawan --out bawan/dossier --format both`.
- Output: `bawan/dossier/index.html` (939KB self-contained; 223 nodes grouped by module; 217 distinct source paths; 1304 EARS WHEN markers) + `bawan/dossier/dossier/modules/` (41 .md) + README (Store HEAD daccea70, Items 223).
- Sanity-check PASS: spot node ids present, sources rendered, self-contained (no external refs).
- Step 3 (present to user) — DONE.
- Step 4 (record decisions through store) — DONE: user reviewed the dossier and said "already review, confirm all" (2026-12-12). Batch-confirmed via `spike/scripts/confirm-all.ts` (mirrors MCP wg_review_submit confirm path: store.transition(id,"confirmed",{by,note}), enforces verified-source gate + records audit event). Result `{confirmed:223, failed:[]}`; attributed `by:"sensei"` (matches twsemcp/maverick convention); note "user confirmed all after single review (2026-12-12)". Post-check: 223/223 nodes `status: confirmed` (217 requirements + 6 design-decisions). The agent executed the human reviewer's decision; it did not auto-confirm on its own initiative.

## Pre-flight shared-interface scan
- Task 0 → Tasks 2-5: driver author-nodes.ts <storeRoot> <repoRoot> <drafts.json> → {created,failed}. Consumers invoke identically. No conflict.
- Task 1 → Tasks 2-5: inventory table (id|type|ears|row|derives-from|path|range|digest); drafts built from rows. No conflict.
- Task 5 self-contained (contracts + phase-4 nodes). Tasks 6-7 consume complete store. Source-path prefix rule consistent across all tasks. No conflicts.
Pre-flight: interfaces line up; no rulings needed.

## Task 0 — COMPLETE (2026-12-12)
- Driver: wagui/spike/scripts/author-nodes.ts (dry-run schema-OK; real upsert created:1 failed:0).
- Probe node bawan.platform.block-trades persisted at .wagui/stores/bawan/specs/requirements/.
- Gate: verify-store.ts rate=1 (checked 1, passed 1, unverified 0, failed []). Harness PROVEN.
- Note: copied old digest sha256:c0632f70... for bfiauu.py:52-82 verified against current file (no drift) → copy-provenance path also proven.

## Task 0 amendment — directory-name ruling
- Ruling: Task 0 pre-created specs/{design-decisions,impl-notes,test-cases,constraints} — WRONG. Core store.ts:48-52 maps type→dir: requirement/constraint→requirements, design-decision→design, impl-note→impl, test-case→tests; store.ts:83 auto-creates [requirements,design,impl,tests,_meta]. Design doc §5.1 agrees. Removed the 4 wrong empty dirs; created correct design/impl/tests. Probe landed correctly in requirements/. Cost if wrong: none (dirs were empty; store auto-manages placement).
