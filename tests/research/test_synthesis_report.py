"""Contract tests for the report-synthesis module (bawan/docs/contracts/synthesis-report.md).

House style (tests/research/test_sentiment_index.py): every external seam is monkeypatched
on the module under test, so no test touches the network (I1) or an LLM provider (I5).
The ``world`` fixture stubs the five §3 sources; ``_ScriptedWriter`` injects deterministic
prose — including scripts that violate I2/I3 on purpose.
"""
from __future__ import annotations

import re
from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from bawan.research import synthesis_report as sr
from bawan.research.sentiment_index import (
    AllComponentsMissingError,
    ComponentReading,
    NewsArticle,  # H1 seam payload
    SentimentIndex,
)
from bawan.sources.mops.financial_statements import FinancialStatement, StatementLine
from bawan.sources.mops.investor_conference import Conference
from bawan.sources.mops.major_news import Announcement, CompanyNews

AS_OF = date(2025, 9, 15)
CODE = "2330"


class _StubClient:
    """Sentinel: every source function is patched, so the client is never touched."""


def _announcement(subject: str, day: str = "115/09/10", time: str = "14:16:41") -> Announcement:
    return Announcement(code=CODE, name="台積電", date=day, time=time, subject=subject, link=None)


def _statement() -> FinancialStatement:
    return FinancialStatement(
        name="台積電",
        report_type="合併",
        columns=("114年第4季 金額", "114年第4季 %"),
        lines=[
            StatementLine(item="營業收入淨額", level=0, values=(Decimal(759693), None)),
            StatementLine(item="營業毛利", level=0, values=(Decimal(482119), None)),
            StatementLine(item="營業費用", level=0, values=(None, None)),
            StatementLine(item="營業利益", level=0, values=(Decimal(344871), None)),
            StatementLine(item="稅後純益", level=0, values=(Decimal(311662), None)),
            StatementLine(item="每股盈餘（元）", level=0, values=(Decimal("40.3"), None)),
        ],
    )


def _index(composite: float = 0.42, band: str = "中性") -> SentimentIndex:
    return SentimentIndex(
        as_of=AS_OF,
        scope=CODE,
        composite=composite,
        band=band,
        components=(
            ComponentReading(name="news", raw=0.6, percentile=85.0, zscore=1.2),
            ComponentReading(name="price", raw=0.2, percentile=50.0, zscore=0.0),
        ),
        missing=(),
    )


class _ScriptedWriter:
    """Fake ReportWriter: scripts keyed by a prompt substring; default cites every id.

    The default body restates nothing but citation markers — it carries no numbers, so it
    passes the I3 number check for every section.
    """

    def __init__(self, scripts: dict[str, object] | None = None) -> None:
        self.scripts: dict[str, object] = scripts or {}
        self.prompts: list[str] = []

    def invoke(self, prompt: str) -> str:
        self.prompts.append(prompt)
        for key, script in self.scripts.items():
            if key in prompt:
                return script(prompt) if callable(script) else script
        return self._cited_body(prompt)

    @staticmethod
    def _cited_body(prompt: str) -> str:
        ids = re.findall(r"\[cite:([a-z0-9]+)\]", prompt)
        return "".join(f"依據引用事實敘述，支持結論 [cite:{cid}]。" for cid in ids)


@pytest.fixture
def world(monkeypatch):
    """Full-stub world: every §3 source returns data; news corpus absent (P4e lands it)."""
    w = SimpleNamespace(
        client=_StubClient(),
        quotes=[SimpleNamespace(market="上市")],
        statement=_statement(),
        announcements=[_announcement("本公司114年第4季合併營業收入報告")],
        conferences=[
            Conference(
                code=CODE, name="台積電", date="115/01/08", time="14:00", place="台北市",
                summary="法人說明會擇要", file_zh="", file_en="", website="", video="", other="",
            )
        ],
        index=_index(),
        corpus=None,
        calls=[],
    )

    def quotes(client, codes):
        w.calls.append(("quotes", tuple(codes)))
        return w.quotes

    def statement(client, kind, code, roc_year=None, season=None):
        w.calls.append(("statement", kind, code))
        return w.statement

    def news(client, code, roc_year):
        w.calls.append(("news", code, roc_year))
        return CompanyNews(name="台積電", announcements=list(w.announcements))

    def conferences(client, market, roc_year, month=None, code=""):
        w.calls.append(("conferences", market, code))
        return list(w.conferences)

    def sentiment(as_of, scope, *, client=None, news_corpus=None, llm=None):
        w.calls.append(("sentiment", scope))
        return w.index

    monkeypatch.setattr(sr, "realtime_quotes", quotes)
    monkeypatch.setattr(sr, "financial_statement", statement)
    monkeypatch.setattr(sr, "company_news", news)
    monkeypatch.setattr(sr, "investor_conferences", conferences)
    monkeypatch.setattr(sr, "compute_sentiment_index", sentiment)
    return w


def _run(world, scope=sr.ALL_SECTIONS, writer=None, stock_id=CODE):
    writer = writer if writer is not None else _ScriptedWriter()
    report = sr.synthesize_report(
        stock_id, AS_OF, scope,
        client=world.client, news_corpus=world.corpus, llm=writer,
    )
    return report, writer


def test_full_report_sections_in_order(world):
    world.corpus = [NewsArticle(text="法說會聚焦先进制程", as_of=AS_OF, url="https://example.com/a1")]
    report, writer = _run(world)
    assert [s.heading for s in report.sections] == list(sr.SECTION_ORDER)
    assert report.missing_sources == ()
    assert report.stock_id == CODE
    assert report.as_of == AS_OF
    assert CODE in report.summary and AS_OF.isoformat() in report.summary
    # every section with facts went through exactly one writer prompt — except risks,
    # which used the deterministic no-signal fallback (ruling in the module docstring)
    assert len(writer.prompts) == sum(1 for s in report.sections if s.heading != "risks")
    assert all("[cite:c" in s.body for s in report.sections if s.refs)


def test_unknown_stock_raises_and_names_stock(world):
    world.quotes = []
    with pytest.raises(sr.UnknownStockError, match="9999"):
        sr.synthesize_report(
            "9999", AS_OF, client=world.client, news_corpus=None, llm=_ScriptedWriter()
        )


def test_scope_subset_and_invalid_members(world):
    world.corpus = [NewsArticle(text="新聞", url="https://example.com/a1")]
    report, _ = _run(world, scope=("sentiment", "risks"))
    assert [s.heading for s in report.sections] == ["sentiment", "risks"]
    with pytest.raises(sr.SynthesisError, match="nope"):
        _run(world, scope=("sentiment", "nope"))
    with pytest.raises(sr.SynthesisError):
        _run(world, scope=())
    with pytest.raises(sr.SynthesisError, match="'all' nor"):
        sr.synthesize_report(
            CODE, AS_OF, "everything", client=world.client, llm=_ScriptedWriter()
        )


def test_news_none_degrades_per_i4(world):
    report, _ = _run(world)  # corpus stays None (P4e provider seam)
    assert "news-timeline" not in [s.heading for s in report.sections]
    assert report.missing_sources == ("news",)
    assert "fundamentals" in [s.heading for s in report.sections]


def test_all_sources_empty_raises_nosources(world, monkeypatch):
    world.statement = None
    world.announcements = []
    world.conferences = []

    def dead_sentiment(as_of, scope, *, client=None, news_corpus=None, llm=None):
        raise AllComponentsMissingError("nothing readable")

    monkeypatch.setattr(sr, "compute_sentiment_index", dead_sentiment)
    with pytest.raises(sr.NoSourcesError):
        _run(world)


def test_fabricated_number_raises(world):
    writer = _ScriptedWriter(
        {"fundamentals": lambda prompt: "營收 999999 元，寫下 [cite:c1]。"}
    )
    with pytest.raises(sr.FabricatedContentError, match="999999"):
        _run(world, writer=writer)


def test_uncited_body_raises(world):
    writer = _ScriptedWriter({"fundamentals": "完全沒有引用的內容。"})
    with pytest.raises(sr.SynthesisError, match="no cited sentence"):
        _run(world, writer=writer)


def test_uncited_sentence_dropped(world):
    writer = _ScriptedWriter(
        {"fundamentals": "有引用的句子 [cite:c1]。沒有引用的句子 [cite:c99]。"}
    )
    report, _ = _run(world, writer=writer)
    section = next(s for s in report.sections if s.heading == "fundamentals")
    assert section.body == "有引用的句子 [cite:c1]。"
    assert section.refs == ("c1",)


def test_missing_statement_degrades_per_i4(world):
    world.statement = None
    report, _ = _run(world)
    assert "財報" in report.missing_sources
    assert "fundamentals" not in [s.heading for s in report.sections]
    assert "sentiment" in [s.heading for s in report.sections]


def test_sentiment_missing_degrades_per_i4(world, monkeypatch):
    def dead_sentiment(as_of, scope, *, client=None, news_corpus=None, llm=None):
        raise AllComponentsMissingError("nothing readable")

    monkeypatch.setattr(sr, "compute_sentiment_index", dead_sentiment)
    report, _ = _run(world)
    assert "sentiment-index" in report.missing_sources
    assert "sentiment" not in [s.heading for s in report.sections]
    assert "fundamentals" in [s.heading for s in report.sections]


def test_risk_facts_from_keyword_announcements(world):
    world.announcements = [_announcement("本公司銀行授信額度停止往來")]
    report, _ = _run(world)
    risks = next(s for s in report.sections if s.heading == "risks")
    assert risks.refs  # the risk fact reuses the 重大訊息 citation
    material = next(s for s in report.sections if s.heading == "material-news")
    assert set(risks.refs) <= set(material.refs)


def test_risk_facts_from_bearish_composite(world):
    world.index = _index(composite=-0.5, band="恐慌")
    report, _ = _run(world)
    risks = next(s for s in report.sections if s.heading == "risks")
    assert risks.refs
    senti_cites = {c.citation_id for c in report.citations if c.source == "sentiment-index"}
    assert risks.refs and set(risks.refs) & senti_cites


def test_risks_fallback_body_when_no_signal(world, writer=None):
    report, _ = _run(world)  # default world has no risk keyword, composite > threshold
    risks = next(s for s in report.sections if s.heading == "risks")
    assert risks.refs == ()
    assert "未偵測到顯著風險訊號" in risks.body


def test_conference_market_mapping_and_date_filter(world):
    _run(world)
    assert ("conferences", "sii", CODE) in world.calls
    world.quotes = [SimpleNamespace(market="上櫃")]
    _run(world)
    assert ("conferences", "otc", CODE) in world.calls
    # a conference dated after as_of is excluded
    world.conferences = [
        Conference(
            code=CODE, name="台積電", date="115/12/01", time="14:00", place="台北市",
            summary="未來場次", file_zh="", file_en="", website="", video="", other="",
        )
    ]
    report, _ = _run(world)
    material = next(s for s in report.sections if s.heading == "material-news")
    assert "法人說明會" not in "".join(
        c.locator for c in report.citations if c.source == "法人說明會"
    )
    assert material.body  # announcements still carry the section


def test_citations_deduplicated(world):
    world.announcements = [
        _announcement("主旨甲", day="115/09/10", time="14:16:41"),
        _announcement("主旨乙", day="115/09/10", time="14:16:41"),  # same locator
    ]
    report, _ = _run(world)
    ids = [c.citation_id for c in report.citations]
    assert len(ids) == len(set(ids))
    assert sr.citations(report) == list(report.citations)


def test_no_llm_configured_raises(world, monkeypatch):
    def boom():
        raise ValueError("no provider configured")

    monkeypatch.setattr(sr, "get_llm", boom)
    with pytest.raises(sr.SynthesisError, match="no LLM configured"):
        sr.synthesize_report(
            CODE, AS_OF, client=world.client, news_corpus=None, llm=None
        )


def test_report_is_frozen(world):
    report, _ = _run(world)
    with pytest.raises(AttributeError):
        report.stock_id = "2317"  # type: ignore[misc]
