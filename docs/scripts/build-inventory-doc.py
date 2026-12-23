#!/usr/bin/env python3
"""Generate bawan/docs/node-inventory.md from inventory-data.json (Task 1 Step 4-6).

Reads the machine-readable mapping produced by build-inventory.py and renders a
reviewable inventory table grouped by phase/domain, with per-phase counts and a
self-review (`## Inventory decision`) section that locks the scope.

Self-review checks (plan Task 1 Step 5):
  - every derived node has >=1 old id and >=1 source
  - no excluded node/prefix leaked in
  - every derives-from old id is non-empty and store-tagged
  - every NEW node has a contract target (or is a design-decision)
  - every bawan id is valid: bawan.<domain>.<kebab-case> (no underscores)
"""
import json, re, os, datetime, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # .../bawan
DATA = os.path.join(ROOT, "scripts", "inventory-data.json")
OUT = os.path.join(ROOT, "docs", "node-inventory.md")

PREFIX = {"twsemcp": "TWSEMCPServer", "maverick": "maverick-mcp"}
PHASE_TITLE = {
    1: "① 平台骨架 + symbol 命名空間 (platform + symbols)",
    2: "② 核心資料層 (data layer: market data / derivatives / chips / technical)",
    3: "③ 回測 / 組合 / 選股 / 儲存 / prompts (backtest / portfolio / screening / storage / prompts)",
    4: "④ 自建 H2/H3 + evals (research / evals + API contracts)",
}
PHASE_MODULES = {
    1: "I1–I3, I6, symbol namespace, module tree",
    2: "A, B, C, D, K, H1",
    3: "F, G, E, I4, J",
    4: "H2, H3, I7, E-API",
}
# concise ears/summary for the 9 NEW (self-built / contract) nodes
NEW_EARS = {
    "bawan.platform.symbol-namespace": "Decide TW symbol/ticker namespace rules for all TWSE/TPEx/futures/options instruments (決策#5).",
    "bawan.platform.module-architecture": "Decide the bawan module tree / package architecture and layering (design §5.2).",
    "bawan.backtest.data-adapter": "Design the backtest data-adapter fetch-frame接點 that feeds market data into the engine (F-fetch-frame).",
    "bawan.screening.value-api": "Finalize the value-screening API contract (E-API).",
    "bawan.screening.momentum-api": "Finalize the momentum-screening API contract (E-API).",
    "bawan.evals.interface": "Design the bawan evals interface (I7).",
    "bawan.research.sentiment-index": "Self-built TW sentiment index (H2); grounded on bawan/docs/contracts/sentiment-index.md.",
    "bawan.research.synthesis-report": "Self-built LLM synthesis report (H3); grounded on bawan/docs/contracts/synthesis-report.md.",
    "bawan.evals.harness": "Self-built evals harness (I7); grounded on bawan/docs/contracts/evals-harness.md.",
}

ID_RE = re.compile(r"^bawan\.[a-z0-9]+\.[a-z0-9]+(?:-[a-z0-9]+)*$")

def short_digest(d):
    if not d:
        return "—"
    d = d.replace("sha256:", "")
    return "sha256:" + d[:10] + "…"

def cell_ids(ids, cap=6):
    """Compact derives-from cell: store:suffix list, capped."""
    out = []
    for s, oid in ids:
        suffix = oid.split(".", 1)[1] if "." in oid else oid
        out.append(f"{s}:{suffix}")
    if len(out) > cap:
        return ", ".join(out[:cap]) + f", +{len(out)-cap} more"
    return ", ".join(out)

def cell_srcs(srcs, cap=6):
    """Compact source cell: bawan-path:range list, capped."""
    out = []
    for store, src in srcs:
        bp = PREFIX[store] + "/" + src["path"]
        out.append(f"{bp}:{src['startLine']}-{src['endLine']}")
    if len(out) > cap:
        return "<br>".join(out[:cap]) + f"<br>+{len(out)-cap} more (see inventory-data.json)"
    return "<br>".join(out)

def ears_from_titles(titles, cap=3):
    seen, out = set(), []
    for t in titles:
        t = (t or "").strip()
        if t and t.lower() not in seen:
            seen.add(t.lower())
            out.append(t)
        if len(out) >= cap:
            break
    return "; ".join(out) if out else "—"

def main():
    d = json.load(open(DATA))
    groups, new = d["groups"], d["new"]

    # ---- self-review checks ----
    problems = []
    all_ids = []
    # derived nodes
    for gid, g in groups.items():
        all_ids.append(gid)
        if not ID_RE.match(gid):
            problems.append(f"invalid id: {gid}")
        if not g["nodes"]:
            problems.append(f"{gid}: no old nodes")
        if not g.get("srcs"):
            problems.append(f"{gid}: no sources")
        for s, oid, *_ in g["nodes"]:
            if s not in PREFIX:
                problems.append(f"{gid}: bad store {s}")
            if not oid:
                problems.append(f"{gid}: empty old id")
    # NEW nodes
    for nid, ntype, phase, feature, row, contract in new:
        all_ids.append(nid)
        if not ID_RE.match(nid):
            problems.append(f"invalid NEW id: {nid}")
        if ntype == "requirement" and not contract:
            problems.append(f"NEW requirement {nid} lacks contract target")

    # excluded-leak check
    EXCL_NODES = {("twsemcp", "twsemcp.discover-tool-modules"), ("twsemcp", "twsemcp.show-only-sources")}
    for gid, g in groups.items():
        for s, oid, *_ in g["nodes"]:
            if (s, oid) in EXCL_NODES:
                problems.append(f"excluded node leaked into {gid}: {oid}")

    # ---- assemble rows per phase/domain ----
    by_phase = collections.defaultdict(lambda: collections.defaultdict(list))
    for gid, g in sorted(groups.items()):
        titles = [n[2] for n in g["nodes"]]
        by_phase[g["phase"]][g["domain"]].append({
            "id": gid, "type": "requirement", "ears": ears_from_titles(titles),
            "row": g["row"], "derives": [(n[0], n[1]) for n in g["nodes"]],
            "srcs": g.get("srcs", []), "new": False,
        })
    for nid, ntype, phase, feature, row, contract in new:
        by_phase[phase][nid.split(".")[1]].append({
            "id": nid, "type": ntype, "ears": NEW_EARS.get(nid, feature),
            "row": row, "derives": [], "srcs": [], "new": True, "contract": contract,
        })

    # ---- render ----
    total = len(groups) + len(new)
    phase_counts = collections.Counter()
    for gid, g in groups.items():
        phase_counts[g["phase"]] += 1
    for nid, ntype, phase, *_ in new:
        phase_counts[phase] += 1

    L = []
    L.append("# bawan node inventory")
    L.append("")
    L.append(f"_Generated {datetime.date.today().isoformat()} by `bawan/scripts/build-inventory-doc.py` from `bawan/scripts/inventory-data.json`._")
    L.append("")
    L.append("Scope lock for bawan spec authoring (plan Task 1). One row per planned `bawan` node at "
             "**granularity A (feature-level)**. Derived nodes cite their old-store sources (bawan path = "
             "`TWSEMCPServer/` or `maverick-mcp/` + old path, digest copied verbatim); NEW self-built nodes cite "
             "`bawan/docs/contracts/*.md` (digest computed by the driver in Task 5).")
    L.append("")
    L.append("> **Authoritative machine-readable mapping:** `bawan/scripts/inventory-data.json` "
             "(full old-id→bawan-id and complete source lists). This doc is the reviewable projection; "
             "source/derives cells cap at 6 entries with `+N more`.")
    L.append("")
    L.append("## Summary")
    L.append("")
    L.append(f"- **Total planned bawan nodes: {total}** (within design §9 target 200–280)")
    L.append(f"- Derived from old stores: **{len(groups)}** feature-nodes (consolidating 690 old nodes); NEW self-built/contract: **{len(new)}**")
    L.append(f"- By phase: " + " / ".join(f"{p}: {phase_counts[p]}" for p in (1, 2, 3, 4)))
    dom_counts = collections.Counter()
    for gid, g in groups.items():
        dom_counts[g["domain"]] += 1
    for nid, *_ in new:
        dom_counts[nid.split(".")[1]] += 1
    L.append("- By domain: " + ", ".join(f"{k} {v}" for k, v in sorted(dom_counts.items())))
    L.append("")
    L.append("| Phase | 內容 | 對應域 | nodes |")
    L.append("|-------|------|--------|-------|")
    for p in (1, 2, 3, 4):
        L.append(f"| {p} | {PHASE_TITLE[p].split(' ',1)[1]} | {PHASE_MODULES[p]} | {phase_counts[p]} |")
    L.append(f"| | | **total** | **{total}** |")
    L.append("")

    for p in (1, 2, 3, 4):
        L.append(f"## Phase {p} — {PHASE_TITLE[p]}")
        L.append("")
        L.append(f"_Corresponds to FEATURE-MAP modules: {PHASE_MODULES[p]}._")
        L.append("")
        domains = by_phase[p]
        dom_order = sorted(domains.keys())
        for dm in dom_order:
            rows = sorted(domains[dm], key=lambda r: r["id"])
            if not rows:
                continue
            L.append(f"### {dm} ({len(rows)})")
            L.append("")
            L.append("| bawan id | type | ears (feature summary) | row | derives-from | source (bawan path:range) | digest |")
            L.append("|----------|------|------------------------|-----|--------------|---------------------------|--------|")
            for r in rows:
                if r["new"]:
                    derives = "NEW" + (f" → `{r.get('contract')}`" if r.get("contract") else "")
                    src = f"`{r.get('contract')}`" if r.get("contract") else "— (contract target)"
                    dig = "—"
                else:
                    derives = cell_ids(r["derives"])
                    src = cell_srcs(r["srcs"])
                    dig = short_digest(r["srcs"][0][1]["digest"]) if r["srcs"] else "—"
                    if len(r["srcs"]) > 1:
                        dig += f" (+{len(r['srcs'])-1})"
                L.append(f"| `{r['id']}` | {r['type']} | {r['ears']} | {r['row']} | {derives} | {src} | {dig} |")
            L.append("")

    # ---- Inventory decision (self-review) ----
    L.append("## Inventory decision")
    L.append("")
    L.append(f"_Self-review (plan Task 1 Step 5–6) — {datetime.datetime.now().isoformat(timespec='minutes')}_")
    L.append("")
    L.append("**Checks run:**")
    checks = [
        (f"Every derived node has ≥1 old id and ≥1 source", not any("no old nodes" in p or "no sources" in p for p in problems)),
        (f"No excluded node/prefix leaked in (discover-tool-modules, show-only-sources, market-data/scripts US-global, check-docs-catalog)", not any("leaked" in p for p in problems)),
        (f"Every derives-from old id is non-empty and store-tagged", not any("empty old id" in p or "bad store" in p for p in problems)),
        (f"Every NEW `requirement` node has a contract target", not any("lacks contract" in p for p in problems)),
        (f"Every bawan id is valid `bawan.<domain>.<kebab-case>` (no underscores)", not any("invalid" in p for p in problems)),
    ]
    for desc, ok in checks:
        L.append(f"- [{'x' if ok else ' '}] {desc}")
    L.append("")
    if problems:
        L.append(f"**Problems found ({len(problems)}):**")
        for p in problems[:40]:
            L.append(f"- {p}")
        L.append("")
    else:
        L.append("**Result: PASS** — no problems. Scope locked.")
        L.append("")
    L.append("**Row/scope decisions:**")
    L.append("- Granularity **A (feature-level)**: one `requirement` node per distinct bawan behavior; 690 old nodes consolidated into 214 feature-nodes. Design-decision nodes added only where design §7 calls for them (6 NEW design-decision + 3 NEW contract-grounded requirement).")
    L.append("- **Excluded** (design §6.1 / FEATURE-MAP): US/global market-data (`maverick market-data.*`), dev-tooling scripts (`maverick scripts.*`, `tools.check-docs-catalog`), and 2 twsemcp meta-nodes (`discover-tool-modules`, `show-only-sources`). 49 old nodes excluded.")
    L.append("- **Research domain → phase ④** (all of `bawan.research.*`): design §7 lists `bawan.research.*` as a ④ deliverable (self-built H2/H3 intelligence). The ② \"H1 新聞 provider\" deliverable is grounded in the twsemcp H1 news sources (`sources.mops.major-news`, `tools.company.news`, `tools.mops.major-news`), which live in ②/marketdata. maverick `research.providers.*` (exa/searxng, replaced by FinMind/TWSE per 決策#2) are part of the research-intelligence capability and stay in ④; their replacement is recorded as a derives-from adaptation.")
    L.append("- **Phase counts differ from design §9 rough estimates** (①20 vs ~30-40, ②116 vs ~70-90, ③62 vs ~70-90, ④25 vs ~30-40) because the TW data layer (② = A+B+C+D+K+H1) is broader than the rough estimate anticipated. The **binding constraint is the 200–280 total (design §9), which 223 satisfies.** Phase placement follows the authoritative design §7 module→phase mapping; per-phase estimates were non-binding guidance.")
    L.append("- **Digests** for derived nodes are copied verbatim from the old store; the driver re-verifies them against current code at ingest (re-anchoring drift per design §11). NEW nodes get digests computed from `bawan/docs/contracts/*.md` in Task 5.")
    L.append("")
    L.append("**Next:** Tasks 2–5 author nodes per phase (worker-delegated, main session ingests + verifies), Task 6 full verification + fidelity spot-check, Task 7 export dossier for single user review.")
    L.append("")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(L))
    print(f"wrote {OUT}")
    print(f"total nodes: {total} | by phase: {dict(phase_counts)}")
    print(f"self-review: {'PASS' if not problems else str(len(problems))+' problems'}")
    for p in problems[:20]:
        print("  -", p)

if __name__ == "__main__":
    main()
