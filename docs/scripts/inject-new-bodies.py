#!/usr/bin/env python3
"""Inject hand-authored EARS bodies for the NEW nodes into the phase drafts.

Reads bawan/authored/new-bodies.json ({id: body_ears}) and sets `body_ears` on
the matching node in bawan/authored/phase{3,4}-draft.json (the 7 new nodes:
1 design-decision in phase 3, 3 design-decision + 3 contract in phase 4).
Phase-1's 2 design-decision nodes were already upserted (Task 2) and are not
touched. Fails loudly if an id is not found in the target draft, so a typo
can't silently leave a placeholder body in the store.
"""
import json, os, sys

STOCK = "/mnt/md0/raid0_home/sensei/works/stock"
AUTH = os.path.join(STOCK, "bawan/authored")
DRAFTS = {
    "bawan.backtest.data-adapter": "phase3-draft.json",
    "bawan.screening.value-api": "phase4-draft.json",
    "bawan.screening.momentum-api": "phase4-draft.json",
    "bawan.evals.interface": "phase4-draft.json",
    "bawan.research.sentiment-index": "phase4-draft.json",
    "bawan.research.synthesis-report": "phase4-draft.json",
    "bawan.evals.harness": "phase4-draft.json",
}

bodies = json.load(open(os.path.join(AUTH, "new-bodies.json"), encoding="utf-8"))
assert set(bodies) == set(DRAFTS), (
    f"new-bodies.json ids != expected 7: missing={set(DRAFTS)-set(bodies)} extra={set(bodies)-set(DRAFTS)}")

drafts = {ph: json.load(open(os.path.join(AUTH, f), encoding="utf-8"))
          for ph, f in (("phase3", "phase3-draft.json"), ("phase4", "phase4-draft.json"))}

filled = []
for nid, body in bodies.items():
    ph_file = DRAFTS[nid]
    ph = "phase3" if ph_file.startswith("phase3") else "phase4"
    d = drafts[ph]
    if nid not in d:
        print(f"ERROR: {nid} not in {ph_file}", file=sys.stderr)
        sys.exit(1)
    if d[nid].get("body_ears", "").strip():
        print(f"ERROR: {nid} already has a body in {ph_file} (refusing to overwrite)", file=sys.stderr)
        sys.exit(1)
    d[nid]["body_ears"] = body
    filled.append(nid)

for ph, d in drafts.items():
    path = os.path.join(AUTH, f"{ph}-draft.json")
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{ph}-draft.json: wrote {sum(1 for v in d.values() if v.get('body_ears','').strip())} bodies")

print(f"injected {len(filled)} new bodies: {filled}")
