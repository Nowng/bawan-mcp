---
id: bawan.research.synthesis-report
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: LLM research-report synthesis
sources:
  - path: bawan/docs/contracts/synthesis-report.md
    startLine: 1
    endLine: 94
    digest: sha256:b7c0cb21a1a156e9f0d8cc6629d7c435c9410b6a38124e9c855ca464bb2a9997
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
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: P4c decisions（2026-12-15，orchestrator）：(1) 输入採用既有
      bawan/sources/mops/*（major_news、financial_statements、investor_conference）；news
      corpus 缺口依契约 I4 降級 missing_sources。(2) Sentiment context 依赖同階段 P4c 的
      sentiment_index。(3) Tool wiring 延後至 service 子階段（P4e）— P4c 仅交付
      modules＋tests，probe 不變（164/167）。
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: "P4c implemented (2026-12-15, commit d5f947a):
      bawan-mcp/bawan/research/synthesis_report.py +
      tests/research/test_synthesis_report.py (17 tests). Contract-built per
      synthesis-report.md I1–I5; deterministic fact assembly (MOPS 財報/重大訊息/法人說明會
      + news corpus seam + sentiment-index) + LLM prose bounded by cited facts
      (I2 uncited-sentence drop, I3 number-pool FabricatedContentError, I4
      per-source degradation, I5 deterministic section order). Tool wiring
      deferred to P4e per prior note. Gates: 17/17 scoped, full suite 2620
      passed/2 skipped/8 deselected/1 xfailed, lint-imports 8 kept/0 broken."
---

WHEN a caller requests a comprehensive research report for a stock, THE SYNTHESIS SERVICE SHALL generate the report with an LLM from bawan-owned sources — MOPS material disclosures, financial statements, the H1 news corpus, and investor-conference materials; WHEN a factual claim's citation cannot be resolved to one of those sources, THE SYNTHESIS SERVICE SHALL drop the claim rather than emit it uncited.