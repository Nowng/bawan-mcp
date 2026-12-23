#!/usr/bin/env python3
"""bawan Task 2 — build per-phase SKELETON node files for authoring.

Reads scripts/inventory-data.json (Task 1) and emits one skeleton file per
phase:  /tmp/bawan-phase<N>.skeleton.json

A skeleton is an AUTHORING intermediate (not a spec-store file). It carries the
final spec fields (id/type/ears/status/nature/origin/confidence/title/sources/
edges) PLUS private metadata (`_`-prefixed) used by the merge step:
  _phase, _feature, _granularity, _derives_from, _stores, _old_nodes,
  _basis / _contract / _kind, and the `body_ears` placeholder the author fills.

Grounding (design §2.3 / §9, user decisions m01023 "引用舊 store 來源" + m01087
granularity A = feature-level):
  - Derived (group) nodes carry the group's union sources with PREFIXED paths
    (twsemcp -> TWSEMCPServer/, maverick -> maverick-mcp/) and the INHERITED
    verbatim digest (provenance verified 690/690 against current files).
  - NEW design-decision nodes cite the design doc at the recorded basis range.
  - NEW contract nodes point at bawan/docs/contracts/<file>.md (created by
    Task 5 Step 1); digest/endLine are filled at merge time.

The old EARS body of each consolidated node is embedded in `_old_nodes[].body`
so the author can synthesise a faithful consolidated sentence (fidelity gate).
"""
import hashlib, json, os, sys
from collections import Counter

STOCK = "/mnt/md0/raid0_home/sensei/works/stock"
INV = os.path.join(STOCK, "bawan/scripts/inventory-data.json")
DESIGN = "bawan/2026-12-12-bawan-spec-design.md"  # relative to stock/
PREFIX = {"twsemcp": "TWSEMCPServer/", "maverick": "maverick-mcp/"}
STORE_SPEC = os.path.join(STOCK, ".wagui/stores")

# design-decision grounding ranges (design doc, 1-based inclusive)
DESIGN_RANGES = {
    "bawan.platform.symbol-namespace":   (131, 136),  # §5.3 symbol 命名空間
    "bawan.platform.module-architecture": (104, 130),  # §5.2 id 命名空間/模組架構
    "bawan.backtest.data-adapter":       (131, 136),  # §5.3 service.fetch-frame 接點
    "bawan.screening.value-api":         (83, 84),    # §4 兩支獨立 API (決策 #3)
    "bawan.screening.momentum-api":      (83, 84),    # §4 兩支獨立 API (決策 #3)
    "bawan.evals.interface":             (131, 136),  # §5.3 evals 界面
}


def compute_digest(relpath, start, end):
    """Mirror of wagui computeDigest (packages/core/src/verify/digest.ts)."""
    text = open(os.path.join(STOCK, relpath), encoding="utf-8").read().replace("\r\n", "\n")
    lines = text.split("\n")
    if not (1 <= start and end >= start and end <= len(lines)):
        raise ValueError(f"range {start}-{end} out of bounds for {relpath} ({len(lines)} lines)")
    body = "\n".join(l.rstrip() for l in lines[start - 1:end])
    return "sha256:" + hashlib.sha256(body.encode("utf-8")).hexdigest()


_BODY_INDEX = {}


def build_body_index(store):
    """Scan a store's specs tree and map spec-id -> EARS body.

    Robust against the type->directory naming (dirs are design/impl/
    requirements/tests while node type is e.g. 'requirement'/'constraint'),
    so we key off the frontmatter `id:` line instead of guessing the path.
    """
    if store in _BODY_INDEX:
        return _BODY_INDEX[store]
    idx = {}
    root = os.path.join(STORE_SPEC, store, "specs")
    for dirpath, _dirs, files in os.walk(root):
        for f in files:
            if not f.endswith(".md"):
                continue
            raw = open(os.path.join(dirpath, f), encoding="utf-8").read()
            parts = raw.split("---", 2)
            if len(parts) < 3:
                continue
            for line in parts[1].split("\n"):
                if line.startswith("id:"):
                    idx[line[3:].strip()] = parts[2].strip()
                    break
    _BODY_INDEX[store] = idx
    return idx


def parse_old_md(store, ntype, old_id):
    """Return the EARS body text of an old .md spec node, or ''."""
    return build_body_index(store).get(old_id, "")


def majority(values, default):
    c = Counter(v for v in values if v)
    return c.most_common(1)[0][0] if c else default


def main():
    inv = json.load(open(INV, encoding="utf-8"))
    groups, new = inv["groups"], inv["new"]

    phases = {1: [], 2: [], 3: [], 4: []}

    # ---- derived (group) nodes ----
    for feat, v in groups.items():
        ph = v["phase"]
        old_nodes = []
        for store, old_id, old_title, ears, nature, ntype in v["nodes"]:
            old_nodes.append({
                "id": old_id, "title": old_title, "ears": ears,
                "nature": nature, "type": ntype, "store": store,
                "body": parse_old_md(store, ntype, old_id),
            })
        sources = []
        for store, src in v["srcs"]:
            sources.append({
                "path": PREFIX[store] + src["path"],
                "startLine": int(src["startLine"]),
                "endLine": int(src["endLine"]),
                "digest": src["digest"],
                "certainty": src.get("certainty", "static"),
            })
        phases[ph].append({
            "id": feat, "type": "requirement",
            "ears": majority([n["ears"] for n in old_nodes], "event"),
            "status": "under_review",
            "nature": majority([n["nature"] for n in old_nodes], "technical"),
            "origin": "explicit", "confidence": 0.85,
            "title": "", "sources": sources, "edges": [],
            "_phase": ph, "_feature": feat, "_granularity": "feature",
            "_kind": "derived",
            "_derives_from": [n["id"] for n in old_nodes],
            "_stores": sorted({n["store"] for n in old_nodes}),
            "_old_nodes": old_nodes,
            "body_ears": "",
        })

    # ---- NEW nodes ----
    for item in new:
        nid, ntype, ph, feature, basis, contract = item
        if ntype == "design-decision":
            lo, hi = DESIGN_RANGES[nid]
            sources = [{"path": DESIGN, "startLine": lo, "endLine": hi,
                        "digest": compute_digest(DESIGN, lo, hi), "certainty": "static"}]
            node = {
                "id": nid, "type": "design-decision", "ears": "ubiquitous",
                "status": "under_review", "nature": "technical",
                "origin": "explicit", "confidence": 0.9,
                "title": "", "sources": sources, "edges": [],
                "_phase": ph, "_feature": feature, "_granularity": "feature",
                "_kind": "new-design-decision", "_basis": basis,
                "body_ears": "",
            }
        else:  # contract requirement
            # Contract artifact exists on disk (grounding policy design §10 #3):
            # anchor the WHOLE file so the driver backfills a full-file digest.
            # Match the driver's computeDigest bounds (verify/digest.ts):
            #   lines = text.split("\n"); max endLine = len(lines).
            # certainty MUST be schema-valid ("static"|"proved"); "inferred"
            # would fail parseSpecNode (SourceSchema.certainty enum).
            contract_abs = os.path.join(STOCK, contract)
            if os.path.exists(contract_abs):
                _lines = (open(contract_abs, encoding="utf-8")
                          .read().replace("\r\n", "\n").split("\n"))
                c_end = len(_lines)
            else:
                c_end = 1
            node = {
                "id": nid, "type": "requirement", "ears": "event",
                "status": "under_review", "nature": "technical",
                "origin": "explicit", "confidence": 0.9,
                "title": "", "edges": [],
                "sources": [{"path": contract, "startLine": 1, "endLine": c_end,
                             "digest": "", "certainty": "static"}],
                "_phase": ph, "_feature": feature, "_granularity": "feature",
                "_kind": "new-contract", "_contract": contract,
                "body_ears": "",
            }
        phases[ph].append(node)

    # ---- emit ----
    total = 0
    for ph in (1, 2, 3, 4):
        out = f"/tmp/bawan-phase{ph}.skeleton.json"
        json.dump(phases[ph], open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        kinds = Counter(n["_kind"] for n in phases[ph])
        print(f"phase {ph}: {len(phases[ph])} nodes -> {out}  {dict(kinds)}")
        total += len(phases[ph])
    print(f"TOTAL: {total} skeleton nodes")
    assert total == 223, f"expected 223, got {total}"


if __name__ == "__main__":
    main()