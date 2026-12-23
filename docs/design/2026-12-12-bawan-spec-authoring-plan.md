# bawan Spec-Store Authoring — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Author a complete, citation-verified `bawan` wagui spec store (TW-listed/OTC/futures/options trading + quant backtest specs) derived from the `twsemcp` and `maverick` stores, then export ONE full dossier for the user's single review.

**Architecture:** Greenfield spec store (no code built yet). Every node's `sources[]` points at a REAL file on disk under `stock/` with a matching sha256 digest, so `verify-store.ts` can pass. Provenance: derive from existing `twsemcp`/`maverick` nodes (copy their cited path+range+digest, path prefixed with the repo dir); self-built H2/H3/evals features cite NEW API-contract artifacts under `bawan/docs/contracts/` (grounding policy (b)). Ids use the `bawan.<domain>.*` namespace; the store `sourceRoot` is `stock/`.

**Tech Stack:** wagui (`/mnt/md0/raid0_home/sensei/works/wagui`, TypeScript + `tsx`), `@wagui/core` (SpecStore / parseSpecNode / computeDigest / verifySpecSources), the existing `twsemcp` + `maverick` spec stores, `bawan` feature map (`bawan/FEATURE-MAP.md`) and approved design (`../../../docs/design/2026-12-12-bawan-spec-design.md`).

**Spec (design) document:** `/mnt/md0/raid0_home/sensei/works/stock/../../../docs/design/2026-12-12-bawan-spec-design.md` (status: 已核准 2026-12-12; decisions locked in §2.3 / §8 / §10).

**Global constraints (apply to EVERY task — copy into each task's constraints block):**
- Store root: `/mnt/md0/raid0_home/sensei/works/stock/../../../.wagui/stores/bawan/`. Repo root (`sourceRoot` / `repoRoot` arg): `/mnt/md0/raid0_home/sensei/works/stock/`.
- Node `id` regex: `^[a-z][a-z0-9-]*(\.[a-z0-9-]+)*$` — lowercase letters, digits, hyphens, dots. **NO underscores.** (FEATURE-MAP row ids like `test_scoring` must be kebab-cased when used as a segment.)
- `type` ∈ `requirement | design-decision | impl-note | test-case | constraint`. `ears` ∈ `ubiquitous | event | state | unwanted | optional` (nullable). `nature` ∈ `business | presentation | technical`. `origin` ∈ `explicit | inferred`. `status`: author as `under_review` (agent NEVER auto-confirms — the user adjudicates the single review).
- `sources[].digest` MUST be non-empty. `startLine` ≤ `endLine`. Source `path` is **repo-relative WITH repo-dir prefix**: `TWSEMCPServer/<p>` for twsemcp-derived, `maverick-mcp/<p>` for maverick-derived, `bawan/docs/contracts/<f>.md` for new contract citations. Absolute paths are REJECTED.
- Cross-store edges are rejected (`unknown edge target`). Traceability to old nodes goes in the node BODY (a `Derives from <old-id>` line) and a review note — **never** as a frontmatter key (zod strips unknown keys) and never as an edge to another store.
- Author every node through `SpecStore.upsert` / `parseSpecNode` (the driver in Task 0), never by hand-writing `.md` (one malformed file breaks the whole store load).
- `stock/` is NOT a git repo → no git checkpoints. Gates are wagui tooling only (store loads, `verify-store.ts` passes, `reverse-report`, audit `events.jsonl`).
- Run wagui scripts from `/mnt/md0/raid0_home/sensei/works/wagui` via `npx tsx <script>`.

**Review Focus (single review after Task 7):** (1) feature coverage vs `bawan/FEATURE-MAP.md` — every kept row is realized by ≥1 node; (2) citation fidelity — every source points at the code it claims (verified by `verify-store.ts` + the Task 6 spot-check); (3) granularity A — feature-level nodes, not line-level.

---

### Task 0: Authoring harness (store bootstrap + driver + probe)

**Files:**
- Create: `/mnt/md0/raid0_home/sensei/works/wagui/spike/scripts/author-nodes.ts`
- Create (via driver, not hand-written): `/mnt/md0/raid0_home/sensei/works/stock/../../../.wagui/stores/bawan/specs/**`

**Interfaces:**
- Consumes: `@wagui/core` — `SpecStore.open(root, {sourceRoot})`, `parseSpecNode`, `computeDigest(absPath, startLine, endLine)` (all exported from `packages/core/src/index.ts`).
- Produces: `npx tsx spike/scripts/author-nodes.ts <storeRoot> <repoRoot> <drafts.json>` → upserts each draft, prints JSON `{created, failed:[{id, reason}]}`, exit 1 if any failed.

- [ ] **Step 1: Create the store directory tree**

Run: `mkdir -p /mnt/md0/raid0_home/sensei/works/stock/../../../.wagui/stores/bawan/specs/{requirements,design-decisions,impl-notes,test-cases,constraints}`
Expected: `ls /mnt/md0/raid0_home/sensei/works/stock/../../../.wagui/stores/bawan/specs` lists the five node-type dirs.

- [ ] **Step 2: Write the driver `author-nodes.ts`**

Behavior (exact):
```
import { SpecStore, parseSpecNode, computeDigest } from "<core index path>";
// args: storeRoot, repoRoot, draftsPath
const store = SpecStore.open(storeRoot, { sourceRoot: repoRoot });   // sourceRoot MUST be repoRoot
const drafts = JSON.parse(readFileSync(draftsPath, "utf8"));          // array of node objects
for (const d of drafts) {
  // 1. compute digest for any source whose digest is empty (contract files / re-anchored ranges)
  for (const s of d.sources ?? []) {
    if (!s.digest) s.digest = computeDigest(join(repoRoot, s.path), s.startLine, s.endLine);
  }
  // 2. upsert through the same path the MCP tool uses
  try { store.upsert(parseSpecNode(d)); created++; }
  catch (e) { failed.push({ id: d.id, reason: String(e?.message ?? e) }); }
}
console.log(JSON.stringify({ created, failed }));
process.exit(failed.length ? 1 : 0);
```
Constraints: do NOT set `review` in drafts (upsert auto-appends the audit event). Do NOT emit `derives-from` as a frontmatter key. Keep `status: "under_review"`.

- [ ] **Step 3: Author ONE probe node end-to-end (the worked example)**

Draft file `/tmp/bawan-probe.json` (one node) mirroring an existing twsemcp node so its source is guaranteed to verify. Use the block-trades node: id `bawan.platform.block-trades`, type `requirement`, ears `event`, nature `business`, title `Fetch listed block trades for a day`, body = a WHEN/THEN EARS sentence + a trailing line `Derives from twsemcp.sources.twse.bfiauu.block-trades`, sources = `[{ path: "TWSEMCPServer/sources/twse/bfiauu.py", startLine: 52, endLine: 82, digest: "sha256:c0632f7015cec4e5fb2f29da6cc8fdcb030412615533b8509cf43f19513953dc" }]`, status `under_review`, edges `[]`.

Run: `cd /mnt/md0/raid0_home/sensei/works/wagui && npx tsx spike/scripts/author-nodes.ts /mnt/md0/raid0_home/sensei/works/stock/.wagui/stores/bawan /mnt/md0/raid0_home/sensei/works/stock /tmp/bawan-probe.json`
Expected: `{"created":1,"failed":[]}`.

- [ ] **Step 4: Verify the probe's citation resolves**

Run: `cd /mnt/md0/raid0_home/sensei/works/wagui && npx tsx spike/scripts/verify-store.ts /mnt/md0/raid0_home/sensei/works/stock/.wagui/stores/bawan /mnt/md0/raid0_home/sensei/works/stock`
Expected: JSON with `checked>=1`, `failed: []`, `rate: 1`. (If `line_range`/`missing_file`, the path prefix is wrong — confirm `stock/TWSEMCPServer/sources/twse/bfiauu.py` exists and the path is `TWSEMCPServer/sources/twse/bfiauu.py`.)

- [ ] **Step 5: Confirm the probe node persisted with the right shape**

Run: `cat /mnt/md0/raid0_home/sensei/works/stock/../../../.wagui/stores/bawan/specs/requirements/bawan.platform.block-trades.md`
Expected: frontmatter has `id: bawan.platform.block-trades`, `status: under_review`, the source with the copied digest, and a `review:` entry appended by upsert (action create/edit, by agent). The body contains the `Derives from ...` line.

- [ ] **Step 6: Keep the probe node; log harness proven**

The probe is a real, useful node (block trades is a kept FEATURE-MAP row C sub-feature) — leave it in the store; do not delete or supersede it. Record in the run log that the authoring harness is proven end-to-end (upsert → verify → persisted shape).

---

### Task 1: Node inventory (FEATURE-MAP → bawan nodes)

**Files:**
- Read: `/mnt/md0/raid0_home/sensei/works/stock/bawan/FEATURE-MAP.md` (all 22 modules A–V + H1–H3, the keep/exclude decisions, the priority order ①②③④)
- Read: old stores `/mnt/md0/raid0_home/sensei/works/stock/.wagui/stores/{twsemcp,maverick}/specs/**/*.md`
- Create: `/mnt/md0/raid0_home/sensei/works/stock/bawan/docs/node-inventory.md`

**Interfaces:**
- Consumes: FEATURE-MAP rows; old-store node frontmatter (`sources[].path/startLine/endLine/digest`, `type`, `ears`, `title`).
- Produces: a reviewed inventory table — one row per planned bawan node.

- [ ] **Step 1: Enumerate candidate source nodes from both old stores**

Run a read-only pass over `.wagui/stores/twsemcp/specs/**/*.md` and `.wagui/stores/maverick/specs/**/*.md` collecting each node's id, type, ears, title, and sources. Group by FEATURE-MAP module. Record counts per module. (Use a sub-agent / researcher for this if the store is large; it is read-only.)

- [ ] **Step 2: Map each kept FEATURE-MAP row to ≥1 bawan node**

For every KEPT row in FEATURE-MAP (exclude the rows marked excluded in §6.1), decide the bawan node(s) at granularity A (feature-level): one `requirement` node per distinct behavior; add `design-decision` / `constraint` / `test-case` nodes only where the design doc calls for them. Assign each a valid `bawan.<domain>.*` id (kebab-case, no underscores). Mark which old node(s) each derives from (or `NEW` for H2/H3/evals).

- [ ] **Step 3: For each derived node, resolve the bawan source (path + digest)**

For `TWSEMCPServer`-derived: bawan path = `TWSEMCPServer/` + old path; digest = the old node's digest (copy verbatim). For `maverick-mcp`-derived: bawan path = `maverick-mcp/` + old path; digest = old digest. For `NEW` (H2/H3/evals): source = `bawan/docs/contracts/<name>.md` (created in Task 5); digest left empty for the driver to compute.

- [ ] **Step 4: Write the inventory document**

Create `bawan/docs/node-inventory.md` with a table: `bawan id | type | ears | FEATURE-MAP row | derives-from (old id) | source path | startLine-endLine | digest`. One row per node. Include a per-phase count summary (①/②/③/④) and a total.

- [ ] **Step 5: Main-session self-review (NOT a user gate — the user's single review is Task 7)**

The FEATURE-MAP scope is already approved, so the main session self-checks the inventory against it (no user round-trip): every KEPT row has ≥1 node, no excluded row leaked in, every `derives-from` old id exists, every NEW node has a contract target. Only if a genuine ambiguity is found (a row with no plausible source) escalate to the user. Keep it fast (coverage sanity, not line-level).

- [ ] **Step 6: Record the inventory decision**

Append a `## Inventory decision` section to the inventory doc (date, self-review result, any row changes). This locks the scope so authoring workers cannot invent or drop features.

---

### Task 2: Author phase ① — platform + symbols

**Files:**
- Read: `bawan/docs/node-inventory.md` (phase ① rows), old-store nodes for the derived sources
- Create (via driver): bawan store nodes for phase ①

**Interfaces:**
- Consumes: Task 0 driver, Task 1 inventory (phase ① rows).
- Produces: phase ① nodes persisted in the bawan store.

- [ ] **Step 1: Build the phase ① drafts file**

From the inventory's phase ① rows, emit `/tmp/bawan-phase1.json` — an array of node objects (id, type, ears, nature, origin, confidence, title, body with EARS + `Derives from <old-id>`, sources with prefixed path + digest, status `under_review`, edges `[]` within phase only). Body must be a real EARS sentence describing the behavior, not a copy of the title.

- [ ] **Step 2: Upsert phase ①**

Run: `cd /mnt/md0/raid0_home/sensei/works/wagui && npx tsx spike/scripts/author-nodes.ts <storeRoot> <repoRoot> /tmp/bawan-phase1.json`
Expected: `{"created":N,"failed":[]}` for N = phase ① inventory count. If any `failed`, fix the draft (bad id / missing source / unknown type) and re-run only the failed ids.

- [ ] **Step 3: Verify phase ① citations**

Run `verify-store.ts <storeRoot> <repoRoot>`. Expected: `failed: []`. For any `digest_mismatch` (file drifted since the old store), re-anchor: locate the same code in the current file, update startLine/endLine, clear that source's digest so the driver recomputes it, re-upsert the node, re-verify. Log every re-anchor.

- [ ] **Step 4: Confirm phase ① node count**

Run `reverse-report` (or count files under `specs/`) for phase ① ids. Expected: matches the inventory's phase ① count.

---

### Task 3: Author phase ② — data layer

Same structure as Task 2, scoped to inventory phase ② rows (market data: prices, quotes, ticks, fundamentals, dividends/splits, reference data). Files: `/tmp/bawan-phase2.json`. Verify with `verify-store.ts`; re-anchor on `digest_mismatch`; confirm count.

- [ ] **Step 1: Build `/tmp/bawan-phase2.json` from inventory phase ② rows** (same draft rules as Task 2 Step 1).
- [ ] **Step 2: Upsert** via `author-nodes.ts` → `{"created":N,"failed":[]}`.
- [ ] **Step 3: `verify-store.ts` → `failed: []`; re-anchor drift, log it.**
- [ ] **Step 4: Confirm phase ② count.**

---

### Task 4: Author phase ③ — backtest / portfolio / screening / storage / prompts

Same structure as Task 2, scoped to inventory phase ③ rows (backtest engine, portfolio/position, screening, storage/persistence, prompt templates). Files: `/tmp/bawan-phase3.json`. Verify; re-anchor; confirm count.

- [ ] **Step 1: Build `/tmp/bawan-phase3.json` from inventory phase ③ rows.**
- [ ] **Step 2: Upsert** → `{"created":N,"failed":[]}`.
- [ ] **Step 3: `verify-store.ts` → `failed: []`; re-anchor drift, log it.**
- [ ] **Step 4: Confirm phase ③ count.**

---

### Task 5: Contract artifacts (grounding (b)) + phase ④ — H2 / H3 / evals

**Files:**
- Create: `/mnt/md0/raid0_home/sensei/works/stock/bawan/docs/contracts/*.md` (one API-contract artifact per self-built feature: H2, H3, evals)
- Create (via driver): phase ④ nodes citing those contracts

**Interfaces:**
- Consumes: FEATURE-MAP H1–H3 + evals rows; design doc §H (web-research-derived contract requirements).
- Produces: citable contract files + phase ④ nodes whose sources resolve to them.

- [ ] **Step 1: Write the contract artifacts**

For each self-built feature (H2, H3, eval harness), create `bawan/docs/contracts/<feature>.md` defining the API contract (endpoints/operations, inputs, outputs, error cases, invariants) — enough prose+structure that a citation to a line range is meaningful. These are the grounding targets for phase ④.

- [ ] **Step 2: Build `/tmp/bawan-phase4.json`**

Phase ④ nodes: id `bawan.<domain>.*`, sources = `[{ path: "bawan/docs/contracts/<feature>.md", startLine: <s>, endLine: <e>, digest: "" }]` (driver computes digest). Body = EARS + a `Contract: bawan/docs/contracts/<feature>.md` line. Status `under_review`.

- [ ] **Step 3: Upsert phase ④** → `{"created":N,"failed":[]}`.

- [ ] **Step 4: `verify-store.ts` → `failed: []`.** Contract digests are computed from the files just written, so these must pass; if a contract file is edited later, re-run the driver for the affected nodes (driver recomputes empty digests; for non-empty, clear then re-upsert).

- [ ] **Step 5: Confirm phase ④ count.**

---

### Task 6: Full verification + fidelity spot-check

**Files:**
- Read: whole bawan store
- Create: `/mnt/md0/raid0_home/sensei/works/stock/bawan/docs/verification-report.md`

**Interfaces:**
- Consumes: complete bawan store (Tasks 0–5).
- Produces: a verification + fidelity report (the pre-delivery gate for the user's single review).

- [ ] **Step 1: Full citation verification**

Run `verify-store.ts <storeRoot> <repoRoot>`. Expected: `failed: []`, `rate: 1`. Record `checked`/`passed`/`unverified` counts.

- [ ] **Step 2: Reverse report (unknown ids / pass rate)**

Run `reverse-report <storeRoot>`. Expected: 0 unknown ids; citation pass rate = 1.

- [ ] **Step 3: Fidelity spot-check (deterministic sample)**

Run `verify-store.ts` fidelity sample OR `wg_verify_citations` with `sample: 20` (stratified, seeded). For each sampled node, read the cited source range and confirm the EARS body actually describes that code (not just that the digest matches). Record pass/fail per node. Expected: ≥ 90% faithful; investigate any failure.

- [ ] **Step 4: Coverage check vs FEATURE-MAP**

Run `coverage` (or a read-only diff): every KEPT FEATURE-MAP row is cited by ≥1 node; list any gap. Expected: no kept row uncovered (or the gap is explicitly justified).

- [ ] **Step 5: Write the verification report**

Create `bawan/docs/verification-report.md`: totals, verify results, fidelity sample results, coverage diff, and the list of any re-anchors performed. This is the evidence pack the user reviews.

---

### Task 7: Export dossier + deliver for single review

**Files:**
- Create: `/mnt/md0/raid0_home/sensei/works/stock/bawan/dossier/**` (markdown modules + `index.html`)

**Interfaces:**
- Consumes: complete, verified bawan store.
- Produces: the portable dossier for the user's single review.

- [ ] **Step 1: Export the dossier**

Run: `cd /mnt/md0/raid0_home/sensei/works/wagui && npx tsx spike/scripts/export-dossier.ts /mnt/md0/raid0_home/sensei/works/stock/.wagui/stores/bawan --out /mnt/md0/raid0_home/sensei/works/stock/bawan/dossier --format both`
Expected: `bawan/dossier/` contains markdown modules + a self-contained `index.html`. (Equivalent: MCP `wg_export_dossier` with `storeRoot`, `outDir`, `format: "both"`.)

- [ ] **Step 2: Sanity-check the dossier**

Open `bawan/dossier/index.html` (or read a rendered module). Expected: it lists all nodes grouped by module, each with its sources; node count matches the store.

- [ ] **Step 3: Present for the single review**

Summarize for the user: total nodes per phase, verification result (rate 1, fidelity ≥90%), coverage vs FEATURE-MAP, and the dossier path (`bawan/dossier/index.html`). The user adjudicates confirm/reject per node or per module; the agent does NOT auto-confirm.

- [ ] **Step 4: Record review decisions through the store**

For each user `confirm`, transition the node to `confirmed` (gated: sources must exist + digest match). For each `reject`, transition to `unknown` (rework pool) with a note. Record the human decision in the node's review notes. Do not confirm any node the user has not explicitly approved.

---

## Self-Review (completed at authoring time)

- **Spec coverage:** Every design-doc decision maps to a task — granularity A (Task 1 inventory + Task 2–5 authoring), single review after 4 phases (Task 6 verification pack + Task 7 Steps 3–4), grounding (b) (Task 5 contracts). Phases ①②③④ = Tasks 2–5. Dossier delivery = Task 7.
- **Placeholder scan:** No TBD/TODO. Tasks 2–4 are intentionally parallel-identical to Task 2 (scope differs by inventory slice); each carries its own Files/Interfaces/steps.
- **Type consistency:** `type`/`ears`/`nature`/`origin`/`status` values match `packages/core/src/models/spec.ts` enums exactly. Driver name `author-nodes.ts`, verify `verify-store.ts`, export `export-dossier.ts` are consistent across tasks. Source-path prefix rule (`TWSEMCPServer/`, `maverick-mcp/`, `bawan/docs/contracts/`) is consistent in Global constraints + Tasks 0–5.
- **Review Focus:** Task 6 Steps 3–5 + Task 7 Step 3 directly serve the two review focuses (coverage, fidelity) + granularity.
- **Proportion:** Mechanics tasks (0, 6, 7) are concrete; authoring tasks (1–5) give scope + gates + draft rules rather than transcribing ~200–280 nodes (the nodes are the workers' deliverable, per the inventory).

## Execution Handoff

Two options: (A) subagent-driven — dispatch parallel workers per phase (Tasks 2–5 are independent once the Task 1 inventory is locked); (B) inline execution in this session, task by task with checkpoints. Recommended: **subagent-driven**, because Tasks 2–5 parallelize cleanly and keep the main context as the sole writer/verifier.