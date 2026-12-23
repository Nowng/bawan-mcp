# Module bawan/docs/contracts

<a id="bawan.evals.harness"></a>
### bawan.evals.harness — Agent-eval harness

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.9
- store path: specs/requirements/bawan.evals.harness.md
- citations:
- bawan/docs/contracts/evals-harness.md:1-88 (static) sha256:0aa6a7b8d9ef5c8e0a1978d76080047cf11d0ff19131c0b07a4c5431dd9c0ffd

WHEN an eval case is run against an agent, THE EVALS HARNESS SHALL execute the agent, capture the full tool-call trace, and judge the trace against the case rubric with the bundled pluggable judge, returning a pass/fail verdict with a non-empty rationale; WHEN the judge fails for a case, THE EVALS HARNESS SHALL mark the run incomplete and list the case as a judge error rather than silently passing it.

<a id="bawan.research.sentiment-index"></a>
### bawan.research.sentiment-index — TW market sentiment index (self-built)

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.9
- store path: specs/requirements/bawan.research.sentiment-index.md
- citations:
- bawan/docs/contracts/sentiment-index.md:1-99 (static) sha256:dead9702804063187fabd982caff85166e73e86f2dab823afc6e66e9b80d342c

WHEN a caller requests the TW market sentiment index for an as-of date, THE SENTIMENT SERVICE SHALL compute the composite index from bawan-owned ingredients only — the TAIFEX put/call ratio, margin/short balances, three-major-institutional net buying, and day-trade volume ratio — together with LLM news sentiment, scoring each ingredient by rolling percentile and Z-score; WHEN an ingredient's source has no data for that date, THE SENTIMENT SERVICE SHALL exclude it from the aggregate and list it under missing rather than failing the request.

<a id="bawan.research.synthesis-report"></a>
### bawan.research.synthesis-report — LLM research-report synthesis

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.9
- store path: specs/requirements/bawan.research.synthesis-report.md
- citations:
- bawan/docs/contracts/synthesis-report.md:1-95 (static) sha256:a2c2463bbdb3a72a376fb385f92ce89d010bc732c46d537b1189359c82855adc

WHEN a caller requests a comprehensive research report for a stock, THE SYNTHESIS SERVICE SHALL generate the report with an LLM from bawan-owned sources — MOPS material disclosures, financial statements, the H1 news corpus, and investor-conference materials; WHEN a factual claim's citation cannot be resolved to one of those sources, THE SYNTHESIS SERVICE SHALL drop the claim rather than emit it uncited.
