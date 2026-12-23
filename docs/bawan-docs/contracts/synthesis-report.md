# LLM Research-Report Synthesis — API Contract

> Contract artifact for spec node `bawan.research.synthesis-report`.
> Grounding policy: design doc §10 decision #7 (2026-12-12) — **self-built**
> (`自建`), because no TW-specific external research-report API exists. The
> maverick `research.synthesis` architecture is retained; only the data sources
> are swapped to bawan-owned TW data.

## 1. Purpose

Synthesize a **comprehensive research report** for a stock from data bawan
already owns, using an LLM over bawan's structured and textual sources, with
every factual claim traceable to a cited source. There is no TW-specific
external research API (FEATURE-MAP §H3); the inputs below are all first-party.

## 2. Scope

- **In:** a structured, cited report per stock covering fundamentals, material
  news, news timeline, sentiment, and risks, plus citation generation.
- **Out:** buy/sell recommendation, price target, valuation opinion beyond the
  cited data, and any external research-vendor feed.

## 3. Inputs (bawan-owned sources only)

| Input | Source spec family |
|-------|--------------------|
| Material disclosures (重大訊息) | `bawan.marketdata.*` (MOPS major news) |
| Financial statements (財報) | `bawan.marketdata.*` (MOPS financials: EPS, ROE, revenue, margins) |
| News corpus | H1 news provider (FinMind / TWSE / Anue / CMoney) |
| Investor-conference materials (法人說明會) | `bawan.marketdata.*` (MOPS investor conference) |
| Sentiment context | `bawan.research.sentiment-index` (H2 composite) |
| Screening / backtest context | `bawan.screening.*`, `bawan.backtest.*` (optional) |

## 4. Operations

- `synthesize_report(stock_id: str, as_of: date, scope: ReportScope) -> Report`
  Generate the report for the stock at the date, over the requested scope.
- `citations(report: Report) -> list[Citation]`
  Extract the citation list backing every factual claim in the report.

### 4.1 Output shape

```
Report {
  stock_id: str
  as_of: date
  summary: str
  sections: [Section]        # fundamentals, material-news, news-timeline,
                             # sentiment, risks (subset per scope)
  citations: [Citation]
  missing_sources: [source_name]
}
Section {
  heading: str
  body: str                  # every factual claim carries an inline citation ref
  refs: [citation_id]
}
Citation {
  citation_id: str
  source: string             # e.g. "MOPS 重大訊息", "財報", "news:<url>",
                             # "法人說明會", "sentiment-index"
  as_of: date
  locator: string            # endpoint / article id / section pointer
}
```

## 5. Invariants

- **I1 — Own-source only.** The report is built only from the §3 inputs; it
  never calls an external research-vendor API.
- **I2 — Every claim cited.** Each factual statement in a section body carries
  at least one citation ref resolving to an entry in `citations`. An uncited
  factual claim is a contract violation.
- **I3 — No fabrication.** The LLM may summarize and connect cited facts but
  must not invent numbers, events, or sources not present in the inputs.
- **I4 — Graceful degradation.** An input source that is empty or unavailable
  for the stock/date is listed in `missing_sources`; the remaining sections are
  still produced.
- **I5 — Deterministic framing.** Section structure and heading order are
  deterministic; only the prose is LLM-generated, and it is bounded by the
  cited facts.

## 6. Error cases

- Unknown `stock_id` → error naming the stock.
- All §3 sources empty for the stock/date → error (no report possible),
  distinct from the partial-missing case in I4.
- A citation whose locator cannot be resolved → the claim is dropped rather
  than emitted uncited.

## 7. Non-goals

- No real-time streaming report generation; reports are produced per request.
- No storage of raw source payloads beyond what the cited locators need.
