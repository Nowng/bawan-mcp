"""Offline tests for bawan.research.sentiment_index (contract bawan/docs/contracts/sentiment-index.md).

Every §3 gateway is monkeypatched to a fake, so no test touches the network; the LLM is
injected via the ``llm`` seam (or patched to "not configured"). Plain pytest functions with
monkeypatch + pytest.approx, matching tests/research house style.
"""

from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest

from bawan.research import sentiment_index as si


class _StubClient:
    """Sentinel client; all gateways are monkeypatched so it is never dereferenced."""


@pytest.fixture(autouse=True)
def _offline_no_sources(monkeypatch: pytest.MonkeyPatch):
    """Patch every §3 gateway to return nothing and get_llm to "not configured".

    Gives a clean all-missing baseline so each test enables only the component it studies,
    and guarantees no network access.
    """
    for name in ("put_call_ratios", "margin_balances", "institutional_amounts",
                 "t86_flows", "day_trading"):
        monkeypatch.setattr(si, name, lambda *a, **k: None)

    def _no_llm():
        raise ValueError("No LLM configured; set LLM_PROVIDER")

    monkeypatch.setattr(si, "get_llm", _no_llm)


def _as_of() -> date:
    return date(2026, 9, 30)


def _constant_margin(monkeypatch, margin_delta: float):
    """margin_balances returns a day whose 融資−融券 delta is ``margin_delta`` for any date."""
    margin_today, margin_prev = 1000, 1000 - int(margin_delta)
    short_today, short_prev = 500, 500  # 融券 delta 0
    report = SimpleNamespace(
        totals=[
            SimpleNamespace(item="融資(交易單位)", today=margin_today, previous=margin_prev),
            SimpleNamespace(item="融券(交易單位)", today=short_today, previous=short_prev),
            SimpleNamespace(item="融資金額(仟元)", today=0, previous=0),
        ],
        balances=[],
    )
    monkeypatch.setattr(si, "margin_balances", lambda client, date="": report)


def test_earliest_supported_date_guard():
    with pytest.raises(si.AsOfTooEarlyError) as exc:
        si.compute_sentiment_index(date(2012, 5, 1), client=_StubClient())
    assert "2012-05-02" in str(exc.value)
    with pytest.raises(si.AsOfTooEarlyError):
        si.get_sentiment_components(date(2010, 1, 1), client=_StubClient())


def test_all_components_missing_raises():
    # Baseline fixture patched every gateway to None and get_llm to raise.
    with pytest.raises(si.AllComponentsMissingError) as exc:
        si.compute_sentiment_index(_as_of(), client=_StubClient())
    assert "earliest supported date" in str(exc.value)
    # get_sentiment_components returns [] rather than raising (no aggregate attempted).
    assert si.get_sentiment_components(_as_of(), client=_StubClient()) == []


@pytest.mark.parametrize(
    "composite,expected",
    [
        (0.6, "extreme-bullish"),
        (0.5, "extreme-bullish"),
        (0.15, "bullish"),
        (0.0, "neutral"),
        (-0.14, "neutral"),
        (-0.15, "bearish"),
        (-0.49, "bearish"),
        (-0.5, "extreme-bearish"),
        (-0.51, "extreme-bearish"),
    ],
)
def test_band_mapping_is_total(composite, expected):
    assert si._band(composite) == expected


def test_reading_empty_and_stale_return_none():
    as_of = _as_of()
    assert si._reading("margin_short", {}, as_of) is None
    stale = {as_of - timedelta(days=20): 42.0}  # beyond MAX_BACKTRACK_DAYS = 7
    assert si._reading("margin_short", stale, as_of) is None


def test_reading_single_point_degrades_cleanly():
    as_of = _as_of()
    reading = si._reading("margin_short", {as_of - timedelta(days=2): 42.0}, as_of)
    assert reading.raw == pytest.approx(42.0)
    assert reading.percentile == pytest.approx(100.0)  # the one value <= itself
    assert reading.zscore == pytest.approx(0.0)  # zero stdev


def test_reading_percentile_and_zscore_math():
    as_of = _as_of()
    series = {
        as_of - timedelta(days=4): 30.0,
        as_of - timedelta(days=3): 10.0,
        as_of - timedelta(days=2): 20.0,
        as_of - timedelta(days=1): 25.0,
    }
    reading = si._reading("margin_short", series, as_of)
    assert reading.raw == pytest.approx(25.0)  # latest within backtrack
    assert reading.percentile == pytest.approx(75.0)  # 3 of 4 values <= 25
    mean = 21.25
    stdev = (((30 - mean) ** 2 + (10 - mean) ** 2 + (20 - mean) ** 2 + (25 - mean) ** 2) / 4) ** 0.5
    assert reading.zscore == pytest.approx((25.0 - mean) / stdev)


def test_partial_missing_renormalizes_over_available(monkeypatch):
    _constant_margin(monkeypatch, margin_delta=25.0)
    index = si.compute_sentiment_index(_as_of(), client=_StubClient())
    assert set(index.missing) == {"put_call_ratio", "institutional", "day_trade", "news_sentiment"}
    assert len(index.components) == 1
    assert index.components[0].name == "margin_short"
    # single available component → composite == its own directional score (weights renormalized)
    assert index.composite == pytest.approx(si._component_score(index.components[0]))
    assert index.band == si._band(index.composite)
    assert -1.0 <= index.composite <= 1.0  # I3 normalized range


def test_margin_stock_scope_uses_stock_row(monkeypatch):
    report = SimpleNamespace(
        totals=[],
        balances=[
            SimpleNamespace(
                code="2330", name="台積電",
                margin=SimpleNamespace(today=1200, previous=1000),
                short=SimpleNamespace(today=300, previous=350),
            ),
            SimpleNamespace(
                code="2317", name="鴻海",
                margin=SimpleNamespace(today=0, previous=0),
                short=SimpleNamespace(today=0, previous=0),
            ),
        ],
    )
    monkeypatch.setattr(si, "margin_balances", lambda client, date="": report)
    index = si.compute_sentiment_index(_as_of(), scope="2330", client=_StubClient())
    reading = next(c for c in index.components if c.name == "margin_short")
    # Δ融資 (1200-1000=200) − Δ融券 (300-350=-50) = 250
    assert reading.raw == pytest.approx(250.0)


def test_institutional_market_uses_total_row(monkeypatch):
    report = SimpleNamespace(
        amounts=[
            SimpleNamespace(name="外資及陸資(不含外資自營商)", buy=0, sell=0, net=100),
            SimpleNamespace(name="投信", buy=0, sell=0, net=200),
            SimpleNamespace(name="合計", buy=0, sell=0, net=999),
        ]
    )
    monkeypatch.setattr(si, "institutional_amounts", lambda client, period="day", date="": report)
    index = si.compute_sentiment_index(_as_of(), client=_StubClient())
    reading = next(c for c in index.components if c.name == "institutional")
    assert reading.raw == pytest.approx(999.0)  # 合計 net, component rows ignored


def test_institutional_stock_scope_uses_t86_total_net(monkeypatch):
    flows = SimpleNamespace(flows=[
        SimpleNamespace(code="2317", name="鴻海", total_net=500),
        SimpleNamespace(code="2330", name="台積電", total_net=12345),
    ])
    monkeypatch.setattr(si, "t86_flows", lambda client, select_type="ALLBUT0999", date="": flows)
    index = si.compute_sentiment_index(_as_of(), scope="2330", client=_StubClient())
    reading = next(c for c in index.components if c.name == "institutional")
    assert reading.raw == pytest.approx(12345.0)


def test_day_trade_volume_pct(monkeypatch):
    report = SimpleNamespace(summary=SimpleNamespace(volume_pct=Decimal("35.5")))
    monkeypatch.setattr(si, "day_trading", lambda client, date="": report)
    index = si.compute_sentiment_index(_as_of(), client=_StubClient())
    reading = next(c for c in index.components if c.name == "day_trade")
    assert reading.raw == pytest.approx(35.5)


def test_put_call_fetches_in_30_day_chunks(monkeypatch):
    calls = []

    def fake(client, start, end):
        calls.append((start, end))
        return []

    monkeypatch.setattr(si, "put_call_ratios", fake)
    as_of = _as_of()
    days = si._window_days(as_of)
    si._put_call_series(_StubClient(), days)
    assert len(calls) == 2  # 60-day window tiles into two ≤30-day spans
    for start, end in calls:
        assert (end - start).days <= si.PC_CHUNK_DAYS - 1
    assert calls[0][0] == days[0] == as_of - timedelta(days=si.ROLLING_WINDOW_DAYS - 1)
    assert calls[-1][1] == days[-1] == as_of


def test_no_future_data_leaks_beyond_as_of(monkeypatch):
    seen = []

    def fake_margin(client, date=""):
        seen.append(date)

    monkeypatch.setattr(si, "margin_balances", fake_margin)
    as_of = _as_of()
    with pytest.raises(si.AllComponentsMissingError):
        si.compute_sentiment_index(as_of, client=_StubClient())
    assert seen  # margin was queried across the window
    window_start = as_of - timedelta(days=si.ROLLING_WINDOW_DAYS - 1)
    for ymd in seen:
        d = date(int(ymd[:4]), int(ymd[4:6]), int(ymd[6:]))
        assert window_start <= d <= as_of  # I5: nothing past as_of, nothing before the window


class _FakeScorer:
    """Injectable LLM seam fake: ``invoke`` returns a canned reply (or raises it)."""

    def __init__(self, reply):
        self.reply = reply
        self.prompts = []

    def invoke(self, prompt):
        self.prompts.append(prompt)
        if isinstance(self.reply, Exception):
            raise self.reply
        return self.reply


@pytest.mark.parametrize(
    "reply,label,score",
    [
        ("bullish|0.6", "bullish", 0.6),
        ("bearish|-0.5", "bearish", -0.5),
        ("neutral|0", "neutral", 0.0),
        ("bullish", "bullish", 0.5),  # no score → label midpoint fallback
        ("bearish", "bearish", -0.5),
        ("SCORE: 0.8 bullish", "bullish", 0.8),  # number before the label
        ("Bullish|1.9", "bullish", 1.0),  # out-of-range score clamped to +1
    ],
)
def test_score_news_sentiment_parses(reply, label, score):
    result = si.score_news_sentiment("text", llm=_FakeScorer(reply))
    assert result.label == label
    assert result.score == pytest.approx(score)


def test_score_news_sentiment_garbage_raises():
    with pytest.raises(si.NewsSentimentError):
        si.score_news_sentiment("text", llm=_FakeScorer("I cannot help with that."))


def test_score_news_sentiment_locale_validation():
    with pytest.raises(ValueError):
        si.score_news_sentiment("text", "fr", llm=_FakeScorer("bullish|0.5"))


def test_score_news_sentiment_no_llm_raises():
    # Baseline fixture patched get_llm to raise ValueError("No LLM configured...").
    with pytest.raises(si.NewsSentimentError) as exc:
        si.score_news_sentiment("text")  # llm=None → _default_scorer → get_llm raises
    assert "LLM_PROVIDER" in str(exc.value)


def test_scorer_message_content_unwrapped():
    class _Msg:
        content = "bullish|0.7"

    result = si.score_news_sentiment("text", llm=SimpleNamespace(invoke=lambda prompt: _Msg()))
    assert result.label == "bullish"
    assert result.score == pytest.approx(0.7)


def test_news_component_uses_corpus(monkeypatch):
    scorer = _FakeScorer("bullish|0.6")
    corpus = [si.NewsArticle(text="a"), si.NewsArticle(text="b")]
    index = si.compute_sentiment_index(
        _as_of(), client=_StubClient(), news_corpus=corpus, llm=scorer
    )
    reading = next((c for c in index.components if c.name == "news_sentiment"), None)
    assert reading is not None
    assert "news_sentiment" not in index.missing
    # both undated articles attributed to as_of, both 0.6 → mean 0.6
    assert reading.raw == pytest.approx(0.6)


def test_news_scoring_failure_degrades_to_missing(monkeypatch):
    _constant_margin(monkeypatch, margin_delta=25.0)
    scorer = _FakeScorer(RuntimeError("boom"))
    corpus = [si.NewsArticle(text="a")]
    index = si.compute_sentiment_index(
        _as_of(), client=_StubClient(), news_corpus=corpus, llm=scorer
    )
    # I4: an LLM failure degrades news to missing; the index is still produced from margin.
    assert "news_sentiment" in index.missing
    assert any(c.name == "margin_short" for c in index.components)


def test_determinism(monkeypatch):
    _constant_margin(monkeypatch, margin_delta=25.0)
    scorer = _FakeScorer("neutral|0.0")
    corpus = [si.NewsArticle(text="x", as_of=_as_of())]
    kwargs = {"client": _StubClient(), "news_corpus": corpus, "llm": scorer}
    a = si.compute_sentiment_index(_as_of(), **kwargs)
    b = si.compute_sentiment_index(_as_of(), **kwargs)
    assert a.composite == b.composite
    assert a.band == b.band
    assert [(c.name, c.raw, c.percentile, c.zscore) for c in a.components] == [
        (c.name, c.raw, c.percentile, c.zscore) for c in b.components
    ]
