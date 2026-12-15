"""TW market sentiment index — contract-authored, self-built (spec node bawan.research.sentiment-index).

Contract: ``bawan/docs/contracts/sentiment-index.md``. The maverick
``research.sentiment`` architecture is retained; every ingredient is read from
bawan-owned TW sources (design doc §10 decision #7, 2026-12-12 — no TW-specific
external sentiment API exists, FEATURE-MAP §H2):

- ``put_call_ratio``   TAIFEX 選擇權 Put/Call — ``sources/taifex/put_call_ratio.py``
- ``margin_short``     融資融券餘額增減 — ``sources/twse/mi_margn.py``
- ``institutional``    三大法人 net buy — market scope: BFI82U 合計 amounts;
                       stock scope: T86 買賣超 shares — ``sources/twse/bfi82u.py``,
                       ``sources/twse/t86.py``
- ``day_trade``        當沖 volume share — ``sources/twse/twtb4u.py``
- ``news_sentiment``   LLM-scored news corpus (H1 provider lands at P4e; until
                       then the component degrades to ``missing`` per I4)

Scoring (contract §5, every constant named below): each component becomes a
directional score from its rolling percentile and Z-score over a
``ROLLING_WINDOW_DAYS`` window ending at ``as_of`` (I5); fixed
``COMPONENT_WEIGHTS`` combine them into a composite normalized to [-1, +1]
(I3), mapped through a total band mapping. Unavailable components are listed
in ``missing`` and excluded, weights renormalized over what remains (I4).

P4c rulings (contract silent; recorded for the spec store):
- ``EARLIEST_SUPPORTED_DATE`` = 2012-05-02 — T86's documented history start
  (``sources/twse/t86.py``), the oldest availability guarantee among §3 sources.
- ``day_trade`` direction is -1: a high 當沖 share is speculative froth, read
  contrarian-bearish.
- institutional raw = BFI82U "合計" net (market scope) / T86 ``total_net``
  (stock scope).
- No H1 news provider until P4e: ``news_corpus`` is an injectable seam; with
  no corpus the news component is always ``missing`` and never raises (I4).
"""
# P4c built per bawan/docs/contracts/sentiment-index.md (spec node bawan.research.sentiment-index).
# Contract-authored build — NOT a verbatim port; the maverick research.sentiment architecture is
# retained, data sources swapped to bawan-owned TW data (design doc §10 decision #7).

from __future__ import annotations

import math
import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Protocol

from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.llm import get_llm
from bawan.sources.taifex.put_call_ratio import put_call_ratios
from bawan.sources.twse.bfi82u import institutional_amounts
from bawan.sources.twse.mi_margn import margin_balances
from bawan.sources.twse.t86 import t86_flows
from bawan.sources.twse.twtb4u import day_trading

MARKET = "market"
"""Reserved ``scope`` value for the whole-market reading; any other scope is read as a stock id."""

EARLIEST_SUPPORTED_DATE = date(2012, 5, 2)
"""Earliest ``as_of`` the index can answer for (contract §7, first error case).

T86 三大法人 history starts 2012-05-02 (``sources/twse/t86.py``) — the oldest availability
guarantee among the §3 ingredient sources. P4c ruling: the contract names the error but not
the date; derived from source docstrings.
"""

ROLLING_WINDOW_DAYS = 60
"""Rolling window length in calendar days, ending at ``as_of`` (contract §5.1 — a named
constant, not a magic number; I5 forbids reading past ``as_of``)."""

MAX_BACKTRACK_DAYS = 7
"""A component reading must come from a day within this many days of ``as_of``
(holiday/stale-source guard). Precedent: ``chips/margin_balance.py``'s 7-day backtrack."""

PC_CHUNK_DAYS = 30
"""TAIFEX serves the P/C ratio in ≤30-calendar-day spans (the derivatives tool wrapper's
``MAX_SPAN_DAYS``); the window is fetched in chunks."""

COMPONENT_WEIGHTS: dict[str, float] = {
    "put_call_ratio": 0.20,
    "margin_short": 0.25,
    "institutional": 0.25,
    "day_trade": 0.10,
    "news_sentiment": 0.20,
}
"""Fixed documented weights (contract §5.2), summing to 1.0. Rationale: chip flows (margin,
institutions) carry the most signal; day-trade is the noisiest. Renormalized over available
components when some are missing (I4)."""

COMPONENT_DIRECTION: dict[str, float] = {
    "put_call_ratio": -1.0,  # high P/C = fear (bawan's own tool: PCR>1.5 過度悲觀)
    "margin_short": 1.0,  # Δ融資 − Δ融券: margin up / short down = bullish
    "institutional": 1.0,  # 三大法人 net buying = bullish
    "day_trade": -1.0,  # high 當沖 share = speculative froth (P4c ruling)
    "news_sentiment": 1.0,  # corpus mean score in [-1, +1]
}
"""Direction per component: +1 = higher raw is more bullish, -1 = more bearish."""

BAND_BULLISH = 0.15
BAND_EXTREME = 0.50
"""Band thresholds on the normalized composite (contract §5.3). Total mapping:
>= 0.50 extreme-bullish | >= 0.15 bullish | > -0.15 neutral | > -0.50 bearish |
else extreme-bearish. Boundary values fall in the stronger band."""

Z_CLAMP = 2.0
"""Z-scores are clamped at ±2σ before blending (named constant, contract §5.1)."""

PCT_BLEND = 0.5
"""Component score = direction × (PCT_BLEND × percentile_term + (1−PCT_BLEND) × z_term);
percentile_term = (percentile − 50)/50, z_term = clamp(z / Z_CLAMP, ±1)."""


class SentimentIndexError(Exception):
    """Base error of the sentiment index module (contract §7)."""


class AsOfTooEarlyError(SentimentIndexError):
    """``as_of`` precedes the earliest date any ingredient can exist (§7, first case)."""


class AllComponentsMissingError(SentimentIndexError):
    """Every component is missing for the date — no aggregate possible (§7, second case)."""


class NewsSentimentError(SentimentIndexError):
    """``score_news_sentiment`` could not produce a label/score (LLM unset or unparseable)."""


@dataclass(frozen=True)
class ComponentReading:
    """One ingredient's reading (contract §4.1)."""

    name: str  # one of COMPONENT_WEIGHTS keys (§3 ingredients)
    raw: float  # the ingredient's raw signal on the reading day
    percentile: float  # 0..100, rolling window (share of window values <= raw, inclusive)
    zscore: float  # (raw − mean) / population stdev; 0.0 when stdev is 0


@dataclass(frozen=True)
class SentimentIndex:
    """The aggregate (contract §4.1)."""

    as_of: date
    scope: str  # "market" or a stock id
    composite: float  # normalized to [-1, +1] (I3)
    band: str  # one of the five bands
    components: tuple[ComponentReading, ...]
    missing: tuple[str, ...]  # components excluded from the aggregate (I4)


@dataclass(frozen=True)
class NewsSentiment:
    """LLM sentiment for one article/headline (contract §4)."""

    label: str  # "bullish" | "neutral" | "bearish"
    score: float  # [-1, +1]


@dataclass(frozen=True)
class NewsArticle:
    """One corpus article for the news-sentiment component (H1 seam; P4e wires providers).

    ``as_of=None`` attributes the article to the reading date. Contract §8: the index does
    not store the article text itself — only the derived score is kept.
    """

    text: str
    as_of: date | None = None
    url: str = ""


class SentimentScorer(Protocol):
    """The injectable LLM seam: anything whose ``invoke(prompt)`` yields text.

    ``langchain_core`` chat models qualify (their ``invoke`` returns a message with
    ``.content``, which ``_invoke_scorer`` unwraps).
    """

    def invoke(self, prompt: str) -> object: ...


_NEWS_PROMPT = {
    "zh": (
        "你是金融新聞情緒分析器。只輸出一行，格式為 LABEL|SCORE："
        "LABEL 必為 bullish、neutral、bearish 之一；SCORE 為 [-1, +1] 之間的數值"
        "（看多為正、看空為負）。新聞全文：\n{text}"
    ),
    "en": (
        "You are a financial-news sentiment analyzer. Reply with exactly one line: "
        "LABEL|SCORE. LABEL must be one of bullish, neutral, bearish; SCORE is a number "
        "in [-1, +1] (positive = bullish, negative = bearish). News text:\n{text}"
    ),
}

_LABEL_FALLBACK_SCORE = {"bullish": 0.5, "neutral": 0.0, "bearish": -0.5}
_LABEL_RE = re.compile(r"bullish|neutral|bearish", re.IGNORECASE)
_SCORE_RE = re.compile(r"[-+]?\d+(?:\.\d+)?")


def score_news_sentiment(
    text: str,
    locale: str = "zh",
    *,
    llm: SentimentScorer | None = None,
) -> NewsSentiment:
    """Score one article/headline (contract §4, third operation).

    Deterministic parse of the LLM reply: a label is required, a score is optional
    (falls back to the label's canonical midpoint). Raises ``NewsSentimentError`` when no
    LLM is configured or the reply is unparseable — inside ``compute_sentiment_index`` that
    failure degrades the news component to ``missing`` instead (I4).
    """
    if locale not in _NEWS_PROMPT:
        raise ValueError(f"locale must be 'zh' or 'en', got {locale!r}")
    scorer = llm if llm is not None else _default_scorer()
    try:
        reply = _invoke_scorer(scorer, _NEWS_PROMPT[locale].format(text=text))
    except NewsSentimentError:
        raise
    except Exception as exc:
        raise NewsSentimentError(f"news sentiment LLM call failed: {exc}") from exc
    return _parse_news_reply(reply)


def _default_scorer() -> SentimentScorer:
    try:
        return get_llm()
    except ValueError as exc:
        raise NewsSentimentError(
            "no LLM configured for news sentiment (set LLM_PROVIDER / LLM_API_KEY / LLM_MODEL, "
            "or inject `llm`); see bawan.platform.llm"
        ) from exc


def _invoke_scorer(scorer: SentimentScorer, prompt: str) -> str:
    result = scorer.invoke(prompt)
    if isinstance(result, str):
        return result
    content = getattr(result, "content", None)
    if isinstance(content, str):
        return content
    raise NewsSentimentError(f"LLM reply is neither str nor carries .content: {result!r}")


def _parse_news_reply(reply: str) -> NewsSentiment:
    label_match = _LABEL_RE.search(reply)
    if label_match is None:
        raise NewsSentimentError(f"LLM reply carries no sentiment label: {reply[:120]!r}")
    label = label_match.group(0).lower()
    score_match = _SCORE_RE.search(reply, label_match.end()) or _SCORE_RE.search(reply)
    if score_match is None:
        score = _LABEL_FALLBACK_SCORE[label]
    else:
        score = max(-1.0, min(1.0, float(score_match.group(0))))
    return NewsSentiment(label=label, score=score)


def _window_days(as_of: date) -> list[date]:
    """The ROLLING_WINDOW_DAYS calendar days ending at ``as_of`` (I5: never beyond)."""
    start = as_of - timedelta(days=ROLLING_WINDOW_DAYS - 1)
    return [start + timedelta(days=i) for i in range(ROLLING_WINDOW_DAYS)]


def _put_call_series(client: TWSEAPIClient, days: list[date]) -> dict[date, float]:
    """TAIFEX P/C volume ratio per day, fetched in ≤PC_CHUNK_DAYS spans (server cap)."""
    values: dict[date, float] = {}
    chunk_start = days[0]
    while chunk_start <= days[-1]:
        chunk_end = min(chunk_start + timedelta(days=PC_CHUNK_DAYS - 1), days[-1])
        try:
            rows = put_call_ratios(client, chunk_start, chunk_end)
        except Exception:  # noqa: BLE001 — a failed chunk simply lacks values (I4)
            rows = None
        for row in rows or []:
            if row.volume_ratio is not None:
                values[row.day] = float(row.volume_ratio)
        chunk_start = chunk_end + timedelta(days=1)
    return values


def _credit_delta(today: int | None, previous: int | None) -> float | None:
    if today is None or previous is None:
        return None
    return float(today - previous)


def _credit_total(totals, kind: str):
    """The 交易單位 row for 融資 or 融券 (unit = trading shares, not NT$ amounts)."""
    for total in totals:
        item = str(total.item)
        if item.startswith(kind) and "交易單位" in item:
            return total
    return None


def _margin_series(client: TWSEAPIClient, days: list[date], scope: str) -> dict[date, float]:
    """Raw = Δ融資餘額 − Δ融券餘額 (今日 − 前日); market totals or one stock's rows."""
    values: dict[date, float] = {}
    for day in days:
        try:
            report = margin_balances(client, f"{day:%Y%m%d}")
        except Exception:  # noqa: BLE001, S112 — I4: an unavailable day degrades, never crashes
            continue
        if report is None:
            continue
        if scope == MARKET:
            margin_row = _credit_total(report.totals, "融資")
            short_row = _credit_total(report.totals, "融券")
            if margin_row is None or short_row is None:
                continue
            margin_today, margin_prev = margin_row.today, margin_row.previous
            short_today, short_prev = short_row.today, short_row.previous
        else:
            row = next((b for b in report.balances if b.code == scope), None)
            if row is None:
                continue
            margin_today, margin_prev = row.margin.today, row.margin.previous
            short_today, short_prev = row.short.today, row.short.previous
        delta = _credit_delta(margin_today, margin_prev)
        short_delta = _credit_delta(short_today, short_prev)
        if delta is None or short_delta is None:
            continue
        values[day] = delta - short_delta
    return values


def _institutional_series(client: TWSEAPIClient, days: list[date], scope: str) -> dict[date, float]:
    """Market scope: BFI82U 三大法人 "合計" 買賣差額 (NT$). Stock scope: T86 三大法人買賣超 (shares)."""
    values: dict[date, float] = {}
    for day in days:
        ymd = f"{day:%Y%m%d}"
        try:
            if scope == MARKET:
                report = institutional_amounts(client, "day", ymd)
                if report is None:
                    continue
                total = next((a for a in report.amounts if a.name == "合計"), None)
                if total is None or total.net is None:
                    continue
                values[day] = float(total.net)
            else:
                flows = t86_flows(client, "ALLBUT0999", ymd)
                if flows is None:
                    continue
                flow = next((f for f in flows.flows if f.code == scope), None)
                if flow is None:
                    continue
                values[day] = float(flow.total_net)
        except Exception:  # noqa: BLE001, S112 — I4: an unavailable day degrades, never crashes
            continue
    return values


def _day_trade_series(client: TWSEAPIClient, days: list[date]) -> dict[date, float]:
    """Raw = 當沖成交量占市場比重 % (TWTB4U summary); absent until the day's figures publish."""
    values: dict[date, float] = {}
    for day in days:
        try:
            report = day_trading(client, f"{day:%Y%m%d}")
        except Exception:  # noqa: BLE001, S112 — I4: an unavailable day degrades, never crashes
            continue
        if report is None or report.summary is None or report.summary.volume_pct is None:
            continue
        values[day] = float(report.summary.volume_pct)
    return values


def _news_series(
    corpus: Sequence[NewsArticle] | None,
    as_of: date,
    llm: SentimentScorer | None,
) -> dict[date, float]:
    """Mean LLM score per attributed day, restricted to the window.

    Strict (P4c ruling): any scoring failure raises ``NewsSentimentError``, which the caller
    turns into a missing component — no silent partial scores biasing the composite.
    """
    if not corpus:
        return {}
    per_day: dict[date, list[float]] = {}
    for article in corpus:
        sentiment = score_news_sentiment(article.text, "zh", llm=llm)
        per_day.setdefault(article.as_of or as_of, []).append(sentiment.score)
    window = set(_window_days(as_of))
    return {day: sum(scores) / len(scores) for day, scores in per_day.items() if day in window}


def _reading(name: str, series: dict[date, float], as_of: date) -> ComponentReading | None:
    """Percentile/Z-score reading for one component, or None when unavailable (I4).

    The current raw is the latest window value within MAX_BACKTRACK_DAYS of ``as_of``;
    percentile/z-score are computed over the whole window series (never past ``as_of`` —
    I5). A single-point window degenerates cleanly: percentile 100.0 (inclusive rank),
    z-score 0.0 (zero stdev).
    """
    if not series:
        return None
    horizon = as_of - timedelta(days=MAX_BACKTRACK_DAYS)
    recent = {day: value for day, value in series.items() if day >= horizon}
    if not recent:
        return None
    raw = recent[max(recent)]
    values = sorted(series.values())
    percentile = 100.0 * sum(1 for value in values if value <= raw) / len(values)
    mean = sum(values) / len(values)
    variance = sum((value - mean) ** 2 for value in values) / len(values)
    stdev = math.sqrt(variance)
    zscore = (raw - mean) / stdev if stdev > 0 else 0.0
    return ComponentReading(name=name, raw=raw, percentile=percentile, zscore=zscore)


def _component_score(reading: ComponentReading) -> float:
    """Directional score in [-1, +1] (contract §5.1). Both blend terms are bounded, so the
    result needs no further clamp."""
    percentile_term = (reading.percentile - 50.0) / 50.0
    z_term = max(-1.0, min(1.0, reading.zscore / Z_CLAMP))
    return COMPONENT_DIRECTION[reading.name] * (
        PCT_BLEND * percentile_term + (1.0 - PCT_BLEND) * z_term
    )


def _band(composite: float) -> str:
    """Total band mapping (contract §5.3 / I3): every composite falls in exactly one band."""
    if composite >= BAND_EXTREME:
        return "extreme-bullish"
    if composite >= BAND_BULLISH:
        return "bullish"
    if composite > -BAND_BULLISH:
        return "neutral"
    if composite > -BAND_EXTREME:
        return "bearish"
    return "extreme-bearish"


def _build_readings(
    as_of: date,
    scope: str,
    client: TWSEAPIClient,
    news_corpus: Sequence[NewsArticle] | None,
    llm: SentimentScorer | None,
) -> tuple[list[ComponentReading], list[str]]:
    """Read every component once; split into available readings and missing names (I4).

    Each source is fetched inside its own try/except so one unavailable ingredient degrades
    to ``missing`` without sinking the others. ``_news_series`` may raise ``NewsSentimentError``
    (LLM unset/unparseable), which is caught here and treated as missing news.
    """
    days = _window_days(as_of)
    readings: list[ComponentReading] = []
    missing: list[str] = []
    for name in COMPONENT_WEIGHTS:  # fixed iteration order — determinism (I2)
        try:
            if name == "put_call_ratio":
                series = _put_call_series(client, days)
            elif name == "margin_short":
                series = _margin_series(client, days, scope)
            elif name == "institutional":
                series = _institutional_series(client, days, scope)
            elif name == "day_trade":
                series = _day_trade_series(client, days)
            else:  # news_sentiment
                series = _news_series(news_corpus, as_of, llm)
        except Exception:  # noqa: BLE001 — I4: any unavailable source degrades, never crashes
            series = {}
        reading = _reading(name, series, as_of)
        if reading is None:
            missing.append(name)
        else:
            readings.append(reading)
    return readings, missing


def compute_sentiment_index(
    as_of: date,
    scope: str = MARKET,
    *,
    client: TWSEAPIClient | None = None,
    news_corpus: Sequence[NewsArticle] | None = None,
    llm: SentimentScorer | None = None,
) -> SentimentIndex:
    """Aggregate the available components for ``as_of`` into the composite (contract §4).

    ``scope`` is ``"market"`` or a stock id (reserved-word ruling: any scope other than
    ``"market"`` is read as a stock id; an unknown stock yields missing components per I4,
    not an error). ``news_corpus`` is the H1 news seam — ``None`` (the P4c default, no
    provider until P4e) leaves the news component missing. ``llm`` injects the scoring seam
    for offline tests.
    """
    _check_as_of(as_of)
    resolved = client if client is not None else TWSEAPIClient.get_instance()
    readings, missing = _build_readings(as_of, scope, resolved, news_corpus, llm)
    if not readings:
        raise AllComponentsMissingError(
            f"all sentiment components are missing for {as_of} (scope {scope!r}); "
            f"no aggregate possible — earliest supported date is {EARLIEST_SUPPORTED_DATE}"
        )
    weight_sum = sum(COMPONENT_WEIGHTS[reading.name] for reading in readings)
    composite = sum(
        COMPONENT_WEIGHTS[reading.name] * _component_score(reading) for reading in readings
    ) / weight_sum
    return SentimentIndex(
        as_of=as_of,
        scope=scope,
        composite=composite,
        band=_band(composite),
        components=tuple(readings),
        missing=tuple(missing),
    )


def get_sentiment_components(
    as_of: date,
    scope: str = MARKET,
    *,
    client: TWSEAPIClient | None = None,
    news_corpus: Sequence[NewsArticle] | None = None,
    llm: SentimentScorer | None = None,
) -> list[ComponentReading]:
    """Per-component raw + percentile + Z-score readings (contract §4).

    Raises ``AsOfTooEarlyError`` like ``compute_sentiment_index`` (the date guard is a
    precondition of any read); when every component is missing this returns ``[]`` — the §7
    "no aggregate possible" error belongs to the aggregate operation, and no aggregation is
    attempted here.
    """
    _check_as_of(as_of)
    resolved = client if client is not None else TWSEAPIClient.get_instance()
    readings, _missing = _build_readings(as_of, scope, resolved, news_corpus, llm)
    return readings


def _check_as_of(as_of: date) -> None:
    if as_of < EARLIEST_SUPPORTED_DATE:
        raise AsOfTooEarlyError(
            f"as_of {as_of} precedes the earliest supported date {EARLIEST_SUPPORTED_DATE} "
            "(T86 三大法人 history start — bawan/sources/twse/t86.py); no §3 ingredient "
            "data can exist earlier"
        )
