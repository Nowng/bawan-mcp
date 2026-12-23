#!/usr/bin/env python3
"""Merge a phase skeleton + authored bodies into driver-ready drafts.

Usage: build-merge.py <phase N> <authored.json> <out drafts.json>

Reads /tmp/bawan-phase<N>.skeleton.json (from build-drafts.py) and the authored
{id: {title, body_ears}} map, and emits an ARRAY of driver-ready SpecNode
objects for wagui/spike/scripts/author-nodes.ts:
  { id, type, ears, nature, origin, confidence, title, sources, edges, status,
    body }
where body = body_ears + (for derived nodes) "\n\nDerives from <id1>, <id2>, …".

All private `_`-prefixed fields and body_ears are stripped (they are not node
fields; parseSpecNode would reject unknown keys). Sources keep their prefixed
repo-relative path + inherited digest verbatim (the driver keeps non-empty
digests, so verify-store.ts can still detect drift).
"""
import json, sys

phase = sys.argv[1]
authored_path = sys.argv[2]
out_path = sys.argv[3]
skel_path = f"/tmp/bawan-phase{phase}.skeleton.json"

skel = json.load(open(skel_path, encoding="utf-8"))
authored = json.load(open(authored_path, encoding="utf-8"))

drafts, missing = [], []
for n in skel:
    nid = n["id"]
    if nid not in authored:
        missing.append(nid)
        continue
    title = authored[nid]["title"]
    body = authored[nid]["body_ears"].strip()
    derives = n.get("_derives_from")
    if derives:
        body += "\n\nDerives from " + ", ".join(derives)
    drafts.append({
        "id": nid,
        "type": n["type"],
        "ears": n["ears"],
        "nature": n["nature"],
        "origin": n["origin"],
        "confidence": n["confidence"],
        "title": title,
        "sources": n["sources"],
        "edges": n.get("edges", []),
        "status": n.get("status", "under_review"),
        "body": body,
    })

json.dump(drafts, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"phase {phase}: {len(drafts)} drafts -> {out_path}")
if missing:
    print(f"  WARNING {len(missing)} skeleton nodes have NO authored body: {missing}", file=sys.stderr)
    sys.exit(1)
