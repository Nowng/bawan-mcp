---
id: bawan.factor.engine.check-pair
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Reject mismatched factor and return panels
sources:
  - path: bawan-mcp/bawan/factor/engine.py
    startLine: 39
    endLine: 47
    digest: sha256:81773ccef0258dcae7322799d120dbbe2ee9d4ccccd0c2f92fccabc453249295
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
---

IF either the factor or forward-returns panel is empty, or the two panels differ in shape, index, or column list, THEN THE FACTOR ENGINE SHALL raise a ValueError rejecting the mismatched pair.