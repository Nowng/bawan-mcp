#!/usr/bin/env python3
"""Surface skeleton features (id + old EARS bodies) for authoring, by phase/domain.

Usage: show-features.py <phase> [--domain <prefix>] [--only <id>] [--limit N] [--offset N]
Prints each feature's id, kind, #old-nodes, and each old node's id/ears/body,
plus the NEW node's basis/contract. This is the author's raw material.
"""
import json, sys, argparse

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", type=int)
    ap.add_argument("--domain", default=None, help="id prefix filter, e.g. bawan.marketdata")
    ap.add_argument("--only", default=None, help="exact feature id")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--offset", type=int, default=0)
    a = ap.parse_args()

    sk = json.load(open(f"/tmp/bawan-phase{a.phase}.skeleton.json", encoding="utf-8"))
    feats = sk
    if a.domain:
        feats = [n for n in feats if n["id"].startswith(a.domain)]
    if a.only:
        feats = [n for n in feats if n["id"] == a.only]
    total = len(feats)
    feats = feats[a.offset: a.offset + a.limit] if a.limit else feats[a.offset:]

    print(f"# phase {a.phase} — {total} features"
          + (f" (showing {a.offset}..{a.offset+len(feats)})" if (a.limit or a.offset) else "")
          + (f" domain={a.domain}" if a.domain else ""))
    for n in feats:
        kind = n.get("_kind", "?")
        print("\n" + "=" * 90)
        if kind == "derived":
            print(f"FEATURE: {n['id']}  ({len(n['_old_nodes'])} old nodes)  "
                  f"ears={n['ears']} nature={n['nature']}")
            srcs = ", ".join(f"{s['path']}:{s['startLine']}-{s['endLine']}" for s in n["sources"])
            print(f"  SRCS: {srcs}")
            for o in n["_old_nodes"]:
                print(f"  OLD [{o['store']}] {o['id']} ({o['ears']}/{o['nature']}): {o['title']}")
                print(f"    BODY: {o['body']}")
        else:
            print(f"NEW FEATURE: {n['id']}  kind={kind}  ears={n['ears']}")
            if "_basis" in n:
                print(f"  BASIS: {n['_basis']}")
            if "_contract" in n:
                print(f"  CONTRACT: {n['_contract']}")
            for s in n["sources"]:
                print(f"  SRC: {s['path']}:{s['startLine']}-{s['endLine']}")

if __name__ == "__main__":
    main()
