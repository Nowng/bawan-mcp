"""LLM research-report synthesis — contract-authored, self-built (spec node bawan.research.synthesis-report).

Contract: ``bawan/docs/contracts/synthesis-report.md``. Grounding policy: design doc §10
decision #7 (2026-12-12) — **self-built** (自建): no TW-specific external research-report API
exists (FEATURE-MAP §H3), so every input is a bawan-owned source (I1, contract §5):

- fundamentals        MOPS 財報 (income statement)      ``sources/mops/financial_statements.py``
- material-news       MOPS 重大訊息 + 法人說明會         ``sources/mops/major_news.py``,
                      ``sources/mops/investor_conference.py``
- news-timeline       H1 news corpus seam (provider lands at P4e; ``None`` degrades per I4)
- sentiment           ``bawan.research.sentiment-index`` composite + component readings
- risks               derived from the sentiment composite and 重大訊息 subjects (deterministic)

Construction is deterministic (I5): the module assembles *facts* — one cited statement per
input datum — and the LLM writes each section's prose bounded by those facts (I3). Two
enforcement layers back the invariants:

- I2 (§6): a sentence whose inline ``[cite:cN]`` ref does not resolve to a citation in the
  section is **dropped**; a prose body that ends up with no resolvable ref at all is an
  ``SynthesisError`` (uncited claims).
- I3: any number token in the prose that does not appear in the report's fact pool raises
  ``FabricatedContentError`` — the LLM may restate cited numbers, never invent them.

P4c rulings (contract silent; recorded in the P4 ledger and the spec store):

- ``ReportScope`` is a string (``"all"``) or a collection of section keys from
  ``SECTION_ORDER``; unknown members raise naming the offender and the valid keys.
- 法人說明會 facts ride in the **material-news** section (contract §3 lists the conference
  materials as an input; §4.1 has no dedicated conference section) and are keyed by the
  quote's market (上市→sii, 上櫃→otc); an unmappable market degrades the source per I4.
- ``summary`` is assembled deterministically from the report's own metadata (it is a
  statement about the report, not a data claim — I2 does not bind it).
- The risks section has no fact of its own when no signal fires; it then carries a fixed
  no-signals body (meta-text about the check, not a data claim) instead of an LLM call.
- Screening/backtest context (contract §3, optional) is not wired in this build — noted in
  the ledger; nothing in the contract requires it for a valid report.
- The optional ``llm`` seam accepts anything with ``invoke(prompt)`` whose result is a
  ``str`` or carries ``.content`` (same shape as ``sentiment_index.SentimentScorer``);
  with no LLM configured the report cannot be written per I5 and raises ``SynthesisError``.
"""
# P4c built per bawan/docs/contracts/synthesis-report.md (spec node bawan.research.synthesis-report).
# Contract-authored build — NOT a verbatim port; the maverick research.synthesis architecture is
# retained, data sources swapped to bawan-owned TW data (design doc §10 decision #7).

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Protocol

from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.llm import get_llm
from bawan.research.sentiment_index import (
    ComponentReading,
    NewsArticle,
    SentimentIndex,
    compute_sentiment_index,
)
from bawan.sources.mis.stock_info import realtime_quotes
from bawan.sources.mops.financial_statements import financial_statement
from bawan.sources.mops.investor_conference import investor_conferences
from bawan.sources.mops.major_news import company_news

SECTION_ORDER: tuple[str, ...] = (
    "fundamentals",
    "material-news",
    "news-timeline",
    "sentiment",
    "risks",
)
"""Deterministic section order (I5). Only prose within a section is LLM-generated."""

ALL_SECTIONS = frozenset(SECTION_ORDER)
"""Default ``ReportScope``: every section."""

ReportScope = str | Sequence[str] | frozenset[str]
"""``"all"``, or any collection of ``SECTION_ORDER`` keys."""

MARKET_KIND = {"上市": "sii", "上櫃": "otc"}
"""Quote market label → MOPS conference ``TYPEK`` (ruling above)."""

MAX_ANNOUNCEMENTS = 10
"""Most recent 重大訊息 folded into material-news (MOPS returns newest-first)."""

MAX_CONFERENCES = 5
"""Most recent 法人說明會 (on or before ``as_of``) folded into material-news."""

FUNDAMENTAL_ITEMS: tuple[tuple[str, str], ...] = (
    ("營業收入", "營業收入"),
    ("營業毛利", "營業毛利"),
    ("毛利率", "毛利率"),
    ("營業利益", "營業利益"),
    ("稅後純益", "稅後淨利"),
    ("每股盈餘", "每股盈餘（EPS）"),
)
"""(line-item keyword, fact label) pairs searched in the MOPS income statement, in order."""

RISK_KEYWORDS: tuple[str, ...] = (
    "停止",
    "退市",
    "下市",
    "上櫃終止",
    "虧損",
    "違約",
    "退票",
    "拒往",
    "訴訟",
    "呆帳",
)
"""重大訊息 subjects matching any of these raise a risk fact (deterministic check)."""

SENTIMENT_RISK_THRESHOLD = -0.3
"""Composite at or below this is itself a risk fact."""

_NUM_RE = re.compile(r"\d[\d,]*\.?\d*")
_CITE_RE = re.compile(r"\[cite:([a-z0-9]+)\]")


class SynthesisError(Exception):
    """Base class for every report-synthesis failure."""


class UnknownStockError(SynthesisError):
    """§6: the stock id resolves to nothing in the MIS/OTC quote lookup (names the stock)."""


class NoSourcesError(SynthesisError):
    """§6: every §3 source is empty for the stock/date — no report is possible.

    Distinct from I4: that one is the *partial* case (some sources missing, rest produced).
    """


class FabricatedContentError(SynthesisError):
    """I3: the LLM prose carries a number outside the cited fact pool."""


class ReportWriter(Protocol):
    """The injectable LLM seam: anything whose ``invoke(prompt)`` yields text."""

    def invoke(self, prompt: str) -> object: ...


@dataclass(frozen=True)
class Citation:
    """One cited source backing a factual claim (contract §4.1)."""

    citation_id: str  # report-local id referenced inline as [cite:<id>]
    source: str  # e.g. "MOPS 重大訊息", "財報", "news:<url>", "法人說明會", "sentiment-index"
    as_of: date
    locator: str  # endpoint / article id / section pointer


@dataclass(frozen=True)
class Section:
    """One report section: LLM prose bounded by cited facts (I2/I3/I5)."""

    heading: str
    body: str
    refs: tuple[str, ...]  # citation ids the body actually resolves to


@dataclass(frozen=True)
class Report:
    """The synthesized report (contract §4.1)."""

    stock_id: str
    as_of: date
    summary: str
    sections: tuple[Section, ...]
    citations: tuple[Citation, ...]
    missing_sources: tuple[str, ...]


@dataclass(frozen=True)
class _Fact:
    """One deterministic, cited statement — the only data the prose may use (I3)."""

    text: str
    citation: Citation


@dataclass
class _CitationPool:
    """Assigns report-local citation ids, deduplicating by (source, locator)."""

    as_of: date
    _by_key: dict[tuple[str, str], Citation] = field(default_factory=dict)

    def cite(self, source: str, locator: str) -> Citation:
        key = (source, locator)
        existing = self._by_key.get(key)
        if existing is not None:
            return existing
        citation = Citation(
            citation_id=f"c{len(self._by_key) + 1}",
            source=source,
            as_of=self.as_of,
            locator=locator,
        )
        self._by_key[key] = citation
        return citation

    def all(self) -> tuple[Citation, ...]:
        return tuple(self._by_key.values())


# --- section builders (each returns (facts, source_label_or_None_if_missing)) -------


def _fundamentals_facts(
    pool: _CitationPool, client: TWSEAPIClient, code: str
) -> tuple[list[_Fact], str | None]:
    stmt = financial_statement(client, "income", code)
    if stmt is None:
        return [], "財報"
    facts: list[_Fact] = []
    for keyword, label in FUNDAMENTAL_ITEMS:
        row = next(
            (r for r in stmt.lines if not r.is_heading and keyword in r.item), None
        )
        if row is None:
            continue
        index = next((i for i, v in enumerate(row.values) if v is not None), None)
        if index is None:
            continue
        value = row.values[index]
        column = stmt.columns[index] if index < len(stmt.columns) else "?"
        citation = pool.cite("財報", f"MOPS t164sb04#{row.item}")
        facts.append(
            _Fact(
                text=f"{label}：{_format_value(value)}（{column}）",
                citation=citation,
            )
        )
    if not facts:
        return [], "財報"
    return facts, None


def _format_value(value: Decimal) -> str:
    text = str(value.normalize())
    return text.rstrip("0").rstrip(".") if "." in text else text


def _material_news_facts(
    pool: _CitationPool, client: TWSEAPIClient, code: str, as_of: date, market: str
) -> tuple[list[_Fact], str | None, list]:
    """重大訊息 + 法人說明會 facts, plus the raw announcements (the risks section scans them).

    Returns ``(facts, missing_label_or_None, announcements)``; a partially-available source
    (one of the two empty) still contributes its half — only a fully empty pair degrades.
    """
    facts: list[_Fact] = []
    roc_year = as_of.year - 1911
    announcements: list = []
    news = company_news(client, code, roc_year)
    if news is not None and news.announcements:
        for announcement in news.announcements[:MAX_ANNOUNCEMENTS]:
            announcements.append(announcement)
            citation = pool.cite(
                "MOPS 重大訊息", f"{announcement.date} {announcement.time}"
            )
            subject = " ".join(announcement.subject.split())
            facts.append(
                _Fact(text=f"{announcement.date} 重大訊息：{subject}", citation=citation)
            )
    conference_facts = _conference_facts(pool, client, code, as_of, market)
    facts.extend(conference_facts)
    if not facts:
        return [], "MOPS 重大訊息/法人說明會", announcements
    return facts, None, announcements


def _conference_facts(
    pool: _CitationPool, client: TWSEAPIClient, code: str, as_of: date, market: str
) -> list[_Fact]:
    kind = MARKET_KIND.get(market)
    if kind is None:
        return []
    conferences = investor_conferences(client, kind, as_of.year - 1911, None, code)
    dated = [c for c in conferences if _roc_date(c.date) is not None and _roc_date(c.date) <= as_of]
    dated.sort(key=lambda c: _roc_date(c.date), reverse=True)
    facts = []
    for conference in dated[:MAX_CONFERENCES]:
        citation = pool.cite("法人說明會", f"MOPS t100sb02#{conference.date}")
        summary = " ".join(conference.summary.split())[:120]
        facts.append(
            _Fact(
                text=f"{conference.date} 法人說明會：{summary}",
                citation=citation,
            )
        )
    return facts


def _roc_date(text: str) -> date | None:
    """Parse an as-published ROC date ("115/09/10") to a Gregorian ``date``."""
    parts = text.strip().split("/")
    if len(parts) != 3:
        return None
    try:
        roc_year, month, day = (int(p) for p in parts)
        return date(roc_year + 1911, month, day)
    except ValueError:
        return None


def _news_facts(
    pool: _CitationPool, news_corpus: Sequence[NewsArticle] | None
) -> tuple[list[_Fact], str | None]:
    """H1 seam: no provider until P4e — ``None`` degrades to missing (I4, ruling in module 1).

    §6: an article whose locator cannot be resolved (empty ``url``) is dropped, not emitted
    uncited.
    """
    if news_corpus is None:
        return [], "news"
    facts = []
    for article in news_corpus:
        url = article.url.strip()
        if not url:
            continue  # §6: unresolvable locator → claim dropped
        when = article.as_of.isoformat() if article.as_of else ""
        head = " ".join(article.text.split())[:120]
        citation = pool.cite(f"news:{url}", url)
        facts.append(_Fact(text=f"{when} 新聞：{head}".strip(), citation=citation))
    if not facts:
        return [], "news"
    return facts, None


def _sentiment_facts(
    pool: _CitationPool, as_of: date, code: str, client: TWSEAPIClient
) -> tuple[list[_Fact], str | None, SentimentIndex | None]:
    try:
        index = compute_sentiment_index(as_of, code, client=client)
    except Exception:  # noqa: BLE001 — I4: any sentiment failure degrades, never crashes
        return [], "sentiment-index", None
    citation = pool.cite("sentiment-index", "composite")
    facts = [
        _Fact(
            text=f"市場情緒composite {index.composite:+.2f}（{index.band}）",
            citation=citation,
        )
    ]
    for reading in index.components:
        facts.append(_component_fact(pool, reading))
    return facts, None, index


def _component_fact(pool: _CitationPool, reading: ComponentReading) -> _Fact:
    citation = pool.cite("sentiment-index", f"component:{reading.name}")
    return _Fact(
        text=(
            f"情緒成分 {reading.name}：raw {reading.raw:.4g}、"
            f"percentile {reading.percentile:.0f}、z {reading.zscore:+.2f}"
        ),
        citation=citation,
    )


def _risk_facts(
    pool: _CitationPool,
    announcements: Sequence,
    sentiment: SentimentIndex | None,
) -> list[_Fact]:
    """Deterministic risk signals: risk-keyword 重大訊息 + a bearish sentiment composite.

    Every fact reuses a citation already registered by the material-news/sentiment sections
    (no new sources are invented here — I1).
    """
    facts: list[_Fact] = []
    for announcement in announcements:
        subject = " ".join(announcement.subject.split())
        if any(keyword in subject for keyword in RISK_KEYWORDS):
            citation = pool.cite("MOPS 重大訊息", f"{announcement.date} {announcement.time}")
            facts.append(
                _Fact(text=f"{announcement.date} 風險訊號（重大訊息含風險字樣）：{subject}", citation=citation)
            )
    if sentiment is not None and sentiment.composite <= SENTIMENT_RISK_THRESHOLD:
        citation = pool.cite("sentiment-index", "composite")
        facts.append(
            _Fact(
                text=(
                    f"風險訊號：情緒 composite {sentiment.composite:+.2f} 低於閾值 "
                    f"{SENTIMENT_RISK_THRESHOLD:+.2f}（{sentiment.band}）"
                ),
                citation=citation,
            )
        )
    return facts


# --- prose generation (I2/I3/I5 enforcement) ---------------------------------------


_SECTION_PROMPT = {
    "zh": (
        "你是研究報告撰寫器。只根據下列已引用事實撰寫「{heading}」一節，"
        "禁止引入任何事实、數字或來源以外的内容；引用標記 [cite:cN] 必須原樣保留在"
        "相關句子中。事實：\n{facts}\n只輸出該節內文，不要標題。"
    ),
    "en": (
        "You are a research-report writer. Write the 「{heading}」 section using ONLY the "
        "cited facts below. Never introduce facts, numbers, or sources beyond them; keep "
        "each [cite:cN] marker inline with the sentence it supports. Facts:\n{facts}\n"
        "Output only the section body, no heading."
    ),
}


def _resolve_scope(scope: ReportScope) -> frozenset[str]:
    if isinstance(scope, str):
        if scope.lower() == "all":
            return ALL_SECTIONS
        raise SynthesisError(
            f"scope {scope!r} is not 'all' nor a section key; valid sections: {list(SECTION_ORDER)}"
        )
    resolved = frozenset(scope)
    if not resolved:
        raise SynthesisError("empty scope: at least one section is required")
    unknown = sorted(resolved - ALL_SECTIONS)
    if unknown:
        raise SynthesisError(
            f"unknown section(s) {unknown}; valid sections: {list(SECTION_ORDER)}"
        )
    return resolved


def _default_writer() -> ReportWriter:
    try:
        return get_llm()
    except ValueError as exc:
        raise SynthesisError(
            "no LLM configured for report synthesis (set LLM_PROVIDER / LLM_API_KEY / "
            "LLM_MODEL, or inject `llm`); see bawan.platform.llm"
        ) from exc


def _invoke_writer(writer: ReportWriter, prompt: str) -> str:
    result = writer.invoke(prompt)
    if isinstance(result, str):
        return result
    content = getattr(result, "content", None)
    if isinstance(content, str):
        return content
    raise SynthesisError(f"LLM reply is neither str nor carries .content: {result!r}")


def _write_section(
    heading: str, facts: Sequence[_Fact], writer: ReportWriter, locale: str
) -> str:
    listing = "\n".join(f"- {fact.text} [cite:{fact.citation.citation_id}]" for fact in facts)
    prompt = _SECTION_PROMPT[locale].format(heading=heading, facts=listing)
    return _invoke_writer(writer, prompt)


def _validate_body(
    body: str, facts: Sequence[_Fact], number_pool: set[str]
) -> tuple[str, tuple[str, ...]]:
    """Enforce I2 (drop uncited sentences; none left → error) and I3 (numbers)."""
    allowed = {fact.citation.citation_id for fact in facts}
    kept: list[str] = []
    for sentence in re.split(r"(?<=[。！？\n])", body):
        refs = _CITE_RE.findall(sentence)
        if refs and any(ref in allowed for ref in refs):
            if any(ref not in allowed for ref in refs):  # §6: partial ref — strip it
                sentence = _CITE_RE.sub(
                    lambda m: "" if m.group(1) not in allowed else m.group(0), sentence
                )
            kept.append(sentence)
        # a sentence with no resolvable ref is dropped (I2), silently per §6
    cleaned = "".join(kept).strip()
    if facts and not cleaned:
        raise SynthesisError(
            f"section 「{heading_of(facts)}」 produced no cited sentence — every claim would be "
            "uncited (I2 violation); refusing to emit an uncited body"
        )
    # I3 checks the prose only — [cite:cN] markers are structural refs, not data claims.
    prose = _CITE_RE.sub("", cleaned)
    stray = {
        token.replace(",", "")
        for token in _NUM_RE.findall(prose)
        if token.replace(",", "") not in number_pool
    }
    if stray:
        raise FabricatedContentError(
            f"section prose carries numbers outside the cited fact pool: {sorted(stray)[:5]} (I3)"
        )
    refs = tuple(dict.fromkeys(_CITE_RE.findall(cleaned)))
    return cleaned, refs


def heading_of(facts: Sequence[_Fact]) -> str:
    """Best-effort section label for error messages (facts carry no heading)."""
    return facts[0].text[:20] if facts else "?"


def _number_pool(facts_by_section: dict[str, list[_Fact]]) -> set[str]:
    pool: set[str] = set()
    for facts in facts_by_section.values():
        for fact in facts:
            for token in _NUM_RE.findall(fact.text):
                pool.add(token.replace(",", ""))
    return pool


# --- public operations (§4) --------------------------------------------------------


def synthesize_report(
    stock_id: str,
    as_of: date,
    scope: ReportScope = ALL_SECTIONS,
    *,
    client: TWSEAPIClient | None = None,
    news_corpus: Sequence[NewsArticle] | None = None,
    llm: ReportWriter | None = None,
) -> Report:
    """Synthesize the cited research report for ``stock_id`` at ``as_of`` (contract §4).

    ``scope`` selects the sections (``"all"`` or a collection of ``SECTION_ORDER`` keys).
    ``news_corpus`` is the H1 news seam (``None`` until P4e — the news-timeline section
    degrades per I4); ``llm`` injects the prose writer for offline tests. Unknown
    ``stock_id`` raises ``UnknownStockError`` naming the stock; when every §3 source is
    empty, ``NoSourcesError`` (distinct from the I4 partial case).
    """
    sections = _resolve_scope(scope)
    resolved = client if client is not None else TWSEAPIClient.get_instance()
    quotes = realtime_quotes(resolved, [stock_id])
    if not quotes:
        raise UnknownStockError(
            f"unknown stock id: {stock_id!r} — the MIS/OTC quote lookup returned nothing"
        )
    market = quotes[0].market

    pool = _CitationPool(as_of)
    missing: list[str] = []
    facts_by_section: dict[str, list[_Fact]] = {name: [] for name in SECTION_ORDER}
    announcements: list = []
    sentiment: SentimentIndex | None = None

    fund_facts, fund_missing = _fundamentals_facts(pool, resolved, stock_id)
    facts_by_section["fundamentals"].extend(fund_facts)
    if fund_missing:
        missing.append(fund_missing)

    news_facts, news_missing, announcements = _material_news_facts(
        pool, resolved, stock_id, as_of, market
    )
    facts_by_section["material-news"].extend(news_facts)
    if news_missing:
        missing.append(news_missing)

    timeline_facts, timeline_missing = _news_facts(pool, news_corpus)
    facts_by_section["news-timeline"].extend(timeline_facts)
    if timeline_missing:
        missing.append(timeline_missing)

    senti_facts, senti_missing, sentiment = _sentiment_facts(pool, as_of, stock_id, resolved)
    facts_by_section["sentiment"].extend(senti_facts)
    if senti_missing:
        missing.append(senti_missing)

    facts_by_section["risks"].extend(_risk_facts(pool, announcements, sentiment))

    if not any(facts_by_section.values()):
        raise NoSourcesError(
            f"all §3 sources are empty for {stock_id} @ {as_of} "
            f"(missing: {missing}) — no report is possible"
        )

    writer = llm if llm is not None else _default_writer()
    number_pool = _number_pool(facts_by_section)
    built: list[Section] = []
    for name in SECTION_ORDER:  # I5: deterministic order
        if name not in sections:
            continue
        facts = facts_by_section[name]
        if name == "risks" and not facts:
            built.append(
                Section(
                    heading=name,
                    body=(
                        "未偵測到顯著風險訊號（檢查項目：重大訊息風險字樣、"
                        f"情緒閾值 {SENTIMENT_RISK_THRESHOLD:+.2f}）。"
                    ),
                    refs=(),
                )
            )
            continue
        if not facts:
            continue  # source missing (already in missing_sources) — I4 keeps the rest
        body, refs = _validate_body(
            _write_section(name, facts, writer, "zh"), facts, number_pool
        )
        built.append(Section(heading=name, body=body, refs=refs))

    if not built:
        raise NoSourcesError(
            f"scope {sorted(sections)} selected sections with no available data for "
            f"{stock_id} @ {as_of} — no report is possible"
        )
    band = sentiment.band if sentiment is not None else "missing"
    summary = (
        f"{stock_id} 研究報告（{as_of.isoformat()}）：{len(built)} 節、"
        f"{len(pool.all())} 個引用；市場情緒 {band}。"
    )
    return Report(
        stock_id=stock_id,
        as_of=as_of,
        summary=summary,
        sections=tuple(built),
        citations=pool.all(),
        missing_sources=tuple(dict.fromkeys(missing)),
    )


def citations(report: Report) -> list[Citation]:
    """The citation list backing every factual claim in ``report`` (contract §4).

    Deduplicated, first-appearance order — the ids ``Section.refs`` resolve against.
    """
    seen: dict[str, Citation] = {}
    for citation in report.citations:
        seen.setdefault(citation.citation_id, citation)
    return list(seen.values())
