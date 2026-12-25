---
id: bawan.backtest.engine-root
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Lazily resolve extra-only backtesting names
sources:
  - path: bawan-mcp/bawan/backtest/__init__.py
    startLine: 129
    endLine: 148
    digest: sha256:3822e7fc3463e78498ef684340d42b7ff094363461ceb8d22e1f6eb6d76b7155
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

WHEN an attribute is accessed on the backtesting package, THE BACKTESTING PACKAGE SHALL raise AttributeError for names outside the lazy-export table, raise an ImportError naming the '[backtesting]' extra when the extra is not installed, and otherwise import the target module and RETURN the requested name, so a missing extra yields one clear ImportError instead of vectorbt's opaque import trace.

Derives from maverick.backtesting.getattr