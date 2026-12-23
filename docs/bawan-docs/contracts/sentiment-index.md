# TW Market Sentiment Index — API Contract

> Contract artifact for spec node `bawan.research.sentiment-index`.
> Grounding policy: design doc §10 decision #7 (2026-12-12) — **self-built**
> (`自建`), because no TW-specific external sentiment API exists. The maverick
> `research.sentiment` architecture is retained; only the data sources are
> swapped to bawan-owned TW data.

## 1. Purpose

Compute a **Taiwan market sentiment index** from data bawan already owns, so
callers get a single, normalized sentiment signal without depending on any
external sentiment vendor. There is no TW-specific external sentiment API
(FEATURE-MAP §H2); every ingredient below is already covered by bawan's own
market-data, chips, and derivatives specs plus the H1 news provider.

## 2. Scope

- **In:** composite sentiment index per trading date (and per-stock where the
  ingredient is stock-level), per-indicator values with percentile / Z-score,
  and LLM news-sentiment scoring.
- **Out:** price prediction, trade signals, any external sentiment feed,
  intraday tick sentiment. The index is a *descriptive* sentiment read, not a
  forecast.

## 3. Ingredients (bawan-owned sources only)

| Component | Source spec family | Raw signal |
|-----------|--------------------|------------|
| Options put/call ratio | `bawan.derivatives.*` (TAIFEX P/C) | put/call volume & OI ratio |
| Margin / short balances | `bawan.chips.*` (融資融券) | margin buy, short sell balances & change |
| Three major institutions | `bawan.chips.*` (三大法人) | foreign / trust / dealer net buy |
| Day-trade volume ratio | `bawan.chips.*` (當沖) | day-trade volume / total volume |
| News sentiment | H1 news provider (FinMind / TWSE / Anue / CMoney) | LLM sentiment label per article |

## 4. Operations

- `compute_sentiment_index(as_of: date, scope: "market" | stock_id) -> SentimentIndex`
  Aggregate the available components for the date into a composite index.
- `get_sentiment_components(as_of: date, scope) -> list[ComponentReading]`
  Per-indicator raw value plus its rolling percentile and Z-score.
- `score_news_sentiment(text: str, locale: "zh" | "en") -> NewsSentiment`
  LLM-based sentiment label (`bullish` / `neutral` / `bearish`) and a score in
  `[-1, +1]` for a single article or headline.

### 4.1 Output shape

```
SentimentIndex {
  as_of: date
  scope: "market" | stock_id
  composite: float          # normalized, see invariant I3
  band: "extreme-bearish" | "bearish" | "neutral" | "bullish" | "extreme-bullish"
  components: [ComponentReading]
  missing: [component_name] # components excluded from the aggregate
}
ComponentReading {
  name: string              # one of the ingredients in §3
  raw: float
  percentile: float         # 0..100, rolling window
  zscore: float
}
```

## 5. Scoring method

1. Each component is converted to a directional score via its rolling
   **percentile** and **Z-score** (window length is a named constant, not a
   magic number).
2. Component scores are combined with fixed, documented weights into
   `composite`.
3. `composite` is mapped to a `band`.

## 6. Invariants

- **I1 — Own-source only.** The index reads only bawan-owned sources listed in
  §3; it never calls an external sentiment API.
- **I2 — Deterministic.** Given the same inputs and window, the composite,
  percentile, Z-score, and band are reproducible.
- **I3 — Normalized composite.** `composite` is normalized to a fixed range and
  the mapping to `band` is total (every value falls in exactly one band).
- **I4 — Graceful degradation.** A component whose source is unavailable for the
  date is listed in `missing` and excluded from the aggregate; the index is
  still produced from the remaining components.
- **I5 — As-of semantics.** All ingredient values are as of the requested
  `as_of` date; no future data leaks into a past reading.

## 7. Error cases

- `as_of` before the earliest available ingredient data → error naming the
  earliest supported date.
- All components missing for a date → error (no aggregate possible), distinct
  from the partial-missing case in I4.

## 8. Non-goals

- No sentiment for markets outside TW.
- No storage of the news text itself; only the derived sentiment score is kept.
