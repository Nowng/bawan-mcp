#!/usr/bin/env python3
"""Mechanically adapt skeleton old-EARS bodies into first-draft bawan bodies.

This is the AUTHOR's drafting tool — it produces a first draft that the main
session reviews and hand-refines; it is not a blind transcriber. Rules:

  * subject re-cast: "THE TWSE MCP SERVER" / "THE MAVERICK MCP SERVER"
    -> "THE BAWAN SERVER". Generic component names (THE <X> SERVICE/SOURCE/
    MIDDLEWARE/BUILDER/FACTORY/...) are kept verbatim — they are valid bawan
    components because bawan reuses the twsemcp/maverick architecture.
  * single-node feature -> the (re-cast) old body verbatim.
  * multi-node feature  -> the re-cast old EARS sentences merged into ONE
    sentence: trailing periods stripped, joined with "; ", final "." added.
    Flagged for hand review (merge may need weaving).
  * new-design-decision / new-contract features -> NOT adapted (placeholder);
    the main session hand-authors them from _basis/_contract.

Emits <out>.json = { id: {title, body_ears, _auto, _review} } and prints a
per-phase summary of auto vs needs-review counts.
"""
import json, re, sys, argparse

RECAST = [
    # server subject (catches "THE/THE" + lowercase "the" prefixes)
    ("TWSE MCP SERVER", "BAWAN SERVER"),
    ("MAVERICK MCP SERVER", "BAWAN SERVER"),
    # prompt tool-set reference
    ("TWSE MCP tool", "bawan tool"),
    # project-specific API-client class name -> generic (bawan class name unknown;
    # preserves the injected-vs-singleton behaviour, drops the twsemcp literal)
    ("the TWSEAPIClient singleton", "a singleton API client"),
    # telemetry root-logger name
    ('"maverick" logger', '"bawan" logger'),
    # eval tool-call prefix literal (mcp__<server>__)
    ("mcp__maverick__", "mcp__bawan__"),
    # eval proper-noun references (Maverick stdio server / non-Maverick tools)
    ("Maverick", "Bawan"),
]

def recast(text):
    for a, b in RECAST:
        text = text.replace(a, b)
    return text

def strip_period(s):
    s = s.rstrip()
    if s.endswith("."):
        s = s[:-1].rstrip()
    return s

def merge(bodies):
    # bodies: list of re-cast old EARS sentences -> one sentence
    parts = [strip_period(recast(b)) for b in bodies]
    return "; ".join(parts) + "."

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", type=int)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    sk = json.load(open(f"/tmp/bawan-phase{a.phase}.skeleton.json", encoding="utf-8"))
    out = {}
    auto = review = new = 0
    for n in sk:
        kind = n.get("_kind", "?")
        nid = n["id"]
        if kind != "derived":
            # new-design-decision / new-contract: hand-authored later
            out[nid] = {"title": n.get("title", ""), "body_ears": "",
                        "_auto": False, "_review": True, "_kind": kind}
            new += 1
            continue
        olds = n["_old_nodes"]
        bodies = [o["body"] for o in olds]
        if len(bodies) == 1:
            body = recast(bodies[0]).rstrip()
            if not body.endswith("."):
                body += "."
            need_review = "TWSE MCP SERVER" in bodies[0] or "MAVERICK MCP SERVER" in bodies[0]
            # single generic-subject node: pure reuse, no review needed
            out[nid] = {"title": n.get("title", ""), "body_ears": body,
                        "_auto": True, "_review": need_review}
            auto += 1
            if need_review:
                review += 1
        else:
            body = merge(bodies)
            out[nid] = {"title": n.get("title", ""), "body_ears": body,
                        "_auto": True, "_review": True}  # multi-node always reviewed
            auto += 1
            review += 1

    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"phase {a.phase}: {len(sk)} features -> {auto} auto-drafted "
          f"({review} flagged for review), {new} new (hand-author)")

if __name__ == "__main__":
    main()
