---
id: bawan.factor.tools.factor-turnover
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compute factor turnover from rank autocorrelation
sources:
  - path: bawan-mcp/bawan/factor/tools.py
    startLine: 75
    endLine: 84
    digest: sha256:0a42e354780e862e0559b3c3a8f6711582c9533c775d741af8d237953e1c74a6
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

WHEN a caller submits factor records, THE FACTOR TOOL MODULE SHALL compute turnover over the given number of periods as one minus the rank autocorrelation, using pure factor statistics without fetching price data, via the factor service. IF any failure occurs, THE FACTOR TOOL MODULE SHALL return the tool error contract {"status": "error", "error": str(exc)} instead of raising.