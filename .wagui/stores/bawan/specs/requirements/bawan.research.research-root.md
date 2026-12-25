---
id: bawan.research.research-root
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Lazily resolve extra-only research names
sources:
  - path: bawan-mcp/bawan/research/__init__.py
    startLine: 90
    endLine: 109
    digest: sha256:3f6f2bf5ef9a58e067e4433dbff4ea9f75f7bb56b5e9d56d0d3987f0c0bc3834
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
---

WHEN an attribute is accessed on the research package, THE RESEARCH PACKAGE SHALL raise AttributeError for names outside the lazy-export table, raise an ImportError naming the '[research]' extra when the extra is not installed, and otherwise import the target module and return the requested name, so a missing extra surfaces one clear error instead of an opaque upstream import trace.

Derives from maverick.research.getattr