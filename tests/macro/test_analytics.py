"""Batch-1 analysis tools: unit tests over synthetic fixtures (req.mcp.investment-signals).

No network, no live DB — every scenario is built directly with db.upsert_indicator +
db.insert_obs so the analytics math (yoy, rolling sums, phase rules, flags) is pinned.
"""

from __future__ import annotations

import pytest

from bawan.macro import analytics, db

# --------------------------------------------------------------- helpers ----


def _months(start_y: int, start_m: int, n: int) -> list[str]:
    out, y, m = [], start_y, start_m
    for _ in range(n):
        out.append(f"{y:04d}-{m:02d}-01")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def _add(conn, source, code, *, unit=None, dims=None) -> int:
    return db.upsert_indicator(conn, source, code, code, unit=unit, frequency="M", dims=dims)


def _obs(conn, iid, dates, values, *, raw=None, dim_values=()):
    dims = tuple(list(dim_values) + [None] * (4 - len(dim_values)))
    for d, v in zip(dates, values, strict=False):
        r = raw(d, v) if callable(raw) else raw
        db.insert_obs(conn, iid, d, dims, v, r)


@pytest.fixture
def conn(tmp_path):
    c = db.connect(tmp_path / "t.db")
    yield c
    c.close()


# ------------------------------------------------------------ date helpers --


def test_months_ago_crosses_year():
    assert analytics._months_ago("2026-01-15", 12) == "2025-01-15"
    assert analytics._months_ago("2026-03-01", 2) == "2026-01-01"


def test_months_ago_clamps_day():
    assert analytics._months_ago("2026-03-31", 1) == "2026-02-28"
    assert analytics._months_ago("2024-03-31", 1) == "2024-02-29"  # leap


def test_yoy_and_abs():
    series = [("2025-06-01", 100.0), ("2026-06-01", 110.0)]
    assert analytics._yoy(series) == pytest.approx(10.0)
    assert analytics._yoy_abs(series) == pytest.approx(10.0)
    # missing year-ago → None, no crash
    assert analytics._yoy([("2026-06-01", 110.0)]) is None


def test_pct_change_zero_guard():
    assert analytics._pct_change(0, 5) is None
    assert analytics._pct_change(10, 15) == pytest.approx(50.0)


# --------------------------------------------------------- business cycle --

NDC = "景氣指標與燈號:"
LIGHT, SCORE = NDC + "景氣對策信號", NDC + "景氣對策信號綜合分數"
LEADING, COINCIDENT, LAGGING = NDC + "領先指標綜合指數", NDC + "同時指標綜合指數", NDC + "落後指標綜合指數"


def _ndc_fixture(conn, *, coincident, leading, score=30.0, light="綠"):
    dates = _months(2023, 1, len(coincident))
    lid = _add(conn, "ndc", LIGHT)
    _obs(conn, lid, dates, [None] * len(dates), raw=light)
    sid = _add(conn, "ndc", SCORE)
    _obs(conn, sid, dates, [score] * len(dates))
    for code, vals in ((LEADING, leading), (COINCIDENT, coincident), (LAGGING, [90.0] * len(coincident))):
        iid = _add(conn, "ndc", code)
        _obs(conn, iid, dates, vals)


def test_business_cycle_expansion(conn):
    coinc = [100 + 0.8 * i for i in range(30)]      # steady rise → at peak
    lead = [100 + 0.5 * i for i in range(30)]       # rising → chg6 > 0
    _ndc_fixture(conn, coincident=coinc, leading=lead, score=38.0, light="紅")
    r = analytics.business_cycle(conn)
    assert r["errors"] == []
    assert r["phase"] == "expansion"
    assert any("score_hot" in s for s in r["signals"])
    assert r["light"]["latest"] == "紅"
    assert len(r["light"]["history_12m"]) == 12
    assert r["indices"]["coincident"]["yoy_pct"] is not None
    assert r["as_of"] == _months(2023, 1, 30)[-1]


def test_business_cycle_contraction(conn):
    # peak 110 at month 20 then −9% drawdown; leading declining (yoy < 0)
    coinc = [100 + 0.5 * i for i in range(20)] + [110 - 1.1 * i for i in range(1, 11)]
    lead = [105 - 0.4 * i for i in range(30)]
    _ndc_fixture(conn, coincident=coinc, leading=lead, score=20.0, light="黃藍")
    r = analytics.business_cycle(conn)
    assert r["phase"] == "contraction"
    assert any("phase=contraction" in s for s in r["signals"])
    assert r["indices"]["coincident"]["yoy_pct"] < 0


def test_business_cycle_peak_risk(conn):
    # coincident near peak (flat last months), leading 6m change negative
    coinc = [100 + 0.8 * i for i in range(24)] + [119.2, 119.5, 119.6]
    lead = [100 - 0.6 * i for i in range(30)]
    _ndc_fixture(conn, coincident=coinc, leading=lead, score=25.0)
    r = analytics.business_cycle(conn)
    assert r["phase"] == "peak_risk"


def test_business_cycle_recovery(conn):
    # drawdown > 2% but leading yoy still positive
    coinc = [100 + 0.5 * i for i in range(20)] + [110 - 1.2 * i for i in range(1, 11)]
    lead = [100 + 0.3 * i for i in range(30)]
    _ndc_fixture(conn, coincident=coinc, leading=lead, score=25.0)
    r = analytics.business_cycle(conn)
    assert r["phase"] == "recovery"


def test_business_cycle_missing_indicator(conn):
    r = analytics.business_cycle(conn)
    assert r["phase"] is None
    assert len(r["errors"]) == 4  # score/leading/coincident/lagging missing
    assert r["as_of"] is None


# --------------------------------------------------------- export momentum --


def _customs_fixture(conn):
    dates = _months(2023, 1, 30)
    exp = [1000 + 20 * i for i in range(30)]     # last months are all-time highs
    imp = [800 + 10 * i for i in range(30)]
    net = [e - i_ for e, i_ in zip(exp, imp, strict=True)]
    for code, vals in (("出口總值(新臺幣千元)", exp), ("進口總值(新臺幣千元)", imp), ("出入超(新臺幣千元)", net)):
        iid = _add(conn, "customs", code, unit="新臺幣千元")
        _obs(conn, iid, dates, [float(v) for v in vals])


def test_export_momentum(conn):
    _customs_fixture(conn)
    r = analytics.export_momentum(conn)
    assert r["errors"] == []
    ex = r["series"]["export"]
    assert ex["all_time_high"] is True
    assert ex["yoy_pct"] == pytest.approx((1000 + 20 * 29) / (1000 + 20 * 17) * 100 - 100, abs=0.01)
    assert ex["roll3m_yoy_pct"] is not None
    assert any("export_record_high" in s for s in r["signals"])
    assert r["series"]["trade_net"]["value"] > 0


def test_export_momentum_missing(conn):
    r = analytics.export_momentum(conn)
    assert len(r["errors"]) == 3
    assert r["series"] == {}


# -------------------------------------------------------- term structure --

_CURVE = (
    ("policy", "cbc", "EG2AM01", ("重貼現率",)),
    ("overnight", "cbc", "EG37M01", ("隔夜-加權平均", "原始值")),
    ("cp", "cbc", "EG41M01", ("商業本票-初級市場-31-90天",)),
    ("bank", "cbc", "EG2BM01", ("基準放款利率",)),
    ("gov10y", "cbc", "EG43M01", ("十年期政府公債次級市場利率",)),
)


def _curve_fixture(conn, *, overnight, gov10y, n=30):
    dates = _months(2023, 1, n)
    for label, source, code, dims in _CURVE:
        iid = _add(conn, source, code, unit="%", dims=list(dims))
        if label == "overnight":
            vals = overnight
        elif label == "gov10y":
            vals = gov10y
        else:
            vals = [2.0] * n
        _obs(conn, iid, dates, vals, dim_values=dims)


def test_term_structure_inverted(conn):
    # overnight climbs above 10Y → negative spread → inverted flag
    overnight = [1.5 + 0.15 * i for i in range(30)]
    gov10y = [2.0] * 30
    _curve_fixture(conn, overnight=overnight, gov10y=gov10y)
    r = analytics.term_structure(conn)
    assert r["errors"] == []
    assert len(r["curve"]) == 5
    assert r["spread"]["inverted"] is True
    assert any("spread_inverted" in s for s in r["signals"])
    assert r["spread"]["history_points"] == 30


def test_term_structure_normal(conn):
    overnight = [1.0] * 30
    gov10y = [2.0 + 0.01 * i for i in range(30)]
    _curve_fixture(conn, overnight=overnight, gov10y=gov10y)
    r = analytics.term_structure(conn)
    assert r["spread"]["inverted"] is False
    assert r["spread"]["pct_rank_in_history"] >= 90  # near historical top
    assert r["signals"] == []


def test_term_structure_insufficient_history(conn):
    _curve_fixture(conn, overnight=[1.0] * 10, gov10y=[2.0] * 10)
    r = analytics.term_structure(conn)
    assert r["spread"] is None  # < 24 aligned points → no spread stats


# ------------------------------------------------------ credit conditions --


def _credit_fixture(conn, *, loans, m2, consumer=None, construction=None, transfer=None):
    dates = _months(2023, 1, len(loans))
    iid = _add(conn, "cbc", "EG73M01", unit="%", dims=["全體貨幣機構放款與投資"])
    _obs(conn, iid, dates, loans, dim_values=("全體貨幣機構放款與投資",))
    iid = _add(conn, "cbc", "EF17M01", unit="%", dims=["Table1", "Table2"])
    _obs(conn, iid, dates, [4.0] * len(loans), dim_values=("貨幣總計數-Ｍ１Ｂ", "年增率"))
    _obs(conn, iid, dates, m2, dim_values=("貨幣總計數-Ｍ２", "年增率"))
    for code, t1, vals in (("EF99M01", "消費者貸款-小計", consumer), ("EF99M01", "建築貸款", construction)):
        if vals is None:
            continue
        iid = _add(conn, "cbc", code, unit="%", dims=["Table1", "Table2"])
        _obs(conn, iid, dates, vals, dim_values=(t1, "年增率"))
    if transfer is not None:
        iid = _add(conn, "securities", "COL04", unit="%")
        _obs(conn, iid, dates, transfer)


def test_credit_conditions_expanding_and_overheated(conn):
    loans = [4.0 + 0.35 * i for i in range(20)]   # rising, ends at ~10.65
    m2 = [5.0] * 20
    _credit_fixture(conn, loans=loans, m2=m2, consumer=[3.0] * 20, construction=[2.0] * 20, transfer=[60.0] * 20)
    r = analytics.credit_conditions(conn)
    assert r["errors"] == []
    assert r["series"]["loans_all"]["direction_3m"] == "rising"
    assert any("credit_expanding" in s for s in r["signals"])
    gap = r["series"]["loans_all"]["gap_vs_m2_pp"]
    assert gap == pytest.approx(round(loans[-1] - 5.0, 2))
    assert any("credit_overheating" in s for s in r["signals"])  # gap > 5pp
    assert r["series"]["transfer_contribution"]["value"] == pytest.approx(60.0)


def test_credit_conditions_calm(conn):
    loans = [3.0] * 20
    m2 = [4.0] * 20
    _credit_fixture(conn, loans=loans, m2=m2)
    r = analytics.credit_conditions(conn)
    assert r["signals"] == []
    assert r["series"]["loans_all"]["direction_3m"] == "flat"


def test_credit_conditions_missing(conn):
    r = analytics.credit_conditions(conn)
    assert len(r["errors"]) == 6
    assert r["series"] == {}

# ------------------------------------------------------ market valuation (b2)

GOV10Y_DIMS = ("十年期政府公債次級市場利率",)


def _gov10y_fixture(conn, n=24, start=(2020, 1), value=2.0):
    iid = _add(conn, "cbc", "EG43M01")
    _obs(conn, iid, _months(*start, n), [value] * n, dim_values=GOV10Y_DIMS)


def _valuation_fixture(conn, *, pe_last=None, erp_low=False):
    """listed 全套 legs + cbc 10Y；erp_low=True 使最新一期 ERP 為歷史最低。"""
    dates = _months(2020, 1, 24)
    pe = [15.0] * 24
    if erp_low:
        pe[-1] = 40.0
    if pe_last is not None:
        pe[-1] = pe_last
    legs = {"本益比": pe, "每股市值_元": [50.0] * 24, "每股淨值_元": [25.0] * 24,
            "市值占GDP比率": [60.0] * 24, "周轉率": [1.5] * 24}
    for code, values in legs.items():
        iid = _add(conn, "stocks", f"listed:{code}")
        _obs(conn, iid, dates, values)
    _gov10y_fixture(conn)


def test_market_valuation_erp_and_pbr(conn):
    _valuation_fixture(conn)
    r = analytics.market_valuation(conn)
    blk = r["markets"]["listed"]["series"]
    assert blk["pbr"]["value"] == pytest.approx(2.0)          # 50 / 25
    assert blk["ep_pct"]["value"] == pytest.approx(100 / 15)  # E/P
    assert blk["erp_pp"]["value"] == pytest.approx(100 / 15 - 2.0)


def test_market_valuation_pe_nonpositive_filtered(conn):
    _valuation_fixture(conn, pe_last=-5.0)  # 最新一期虧損 → 該期 E/P 失真需滤除
    r = analytics.market_valuation(conn)
    ep = r["markets"]["listed"]["series"]["ep_pct"]
    # ep_pct block 取最新 numeric；PE=-5 被滤 → 最新 E/P 仍來自前一期
    assert ep["value"] == pytest.approx(100 / 15)


def test_market_valuation_expensive_signal(conn):
    _valuation_fixture(conn, erp_low=True)  # 最新 ERP = 2.5−2.0 = 0.5，歷史最低
    r = analytics.market_valuation(conn)
    assert any("listed:valuation_expensive" in s for s in r["signals"])
    assert r["markets"]["listed"]["series"]["erp_pp"]["pct_rank"] == 0


def test_market_valuation_missing_otc_errors(conn):
    _valuation_fixture(conn)  # otc 完全無資料
    r = analytics.market_valuation(conn)
    assert len(r["errors"]) == 5  # otc 五支 legs not found（10Y 共用已存在）
    assert r["markets"]["otc"] == {"market": "otc", "series": dict.fromkeys(("pe", "pbr", "ep_pct", "erp_pp", "cap_gdp_pct", "turnover"))}


# ------------------------------------------------------ market sentiment (b2)


def _sentiment_fixture(conn):
    dates = _months(2024, 1, 14)
    fixtures = {
        "COL05": [100.0] * 11 + [101.0, 102.0, 103.0],   # 融資連續上升
        "COL06": [100.0] * 11 + [90.0, 85.0, 80.0],      # 成交连续縮减
        "COL07": [1000.0] * 13 + [1050.0],               # 股價上涨
        "COL00": [900.0] * 14,                            # 劃撥存量
        "COL01": [0.0] * 11 + [5.0, 5.0, 5.0],            # 近3月淨流入（末3期）
    }
    for code, values in fixtures.items():
        iid = _add(conn, "securities", code)
        _obs(conn, iid, dates, values)


def test_market_sentiment_signals(conn):
    _sentiment_fixture(conn)
    r = analytics.market_sentiment(conn)
    sig = " ".join(r["signals"])
    assert "margin_expanding" in sig
    assert "cash_inflow" in sig
    assert "price_volume_divergence" in sig
    assert "margin_fading" not in sig
    assert r["series"]["transfer_3m_net"]["value"] == pytest.approx(15.0)


def test_market_sentiment_margin_fading(conn):
    dates = _months(2024, 1, 14)
    fixtures = {"COL05": [103.0] * 11 + [102.0, 101.0, 100.0],  # 融資下降
                "COL06": [100.0] * 14, "COL07": [1000.0] * 14,
                "COL00": [900.0] * 14, "COL01": [0.0] * 14}
    for code, values in fixtures.items():
        iid = _add(conn, "securities", code)
        _obs(conn, iid, dates, values)
    r = analytics.market_sentiment(conn)
    assert any("margin_fading" in s for s in r["signals"])
    assert r["series"]["margin_balance"]["direction_3m"] == "falling"


def test_market_sentiment_missing(conn):
    r = analytics.market_sentiment(conn)
    assert len(r["errors"]) == 5
    assert r["series"]["margin_balance"] is None


# ---------------------------------------------------- global environment (b2)


def _global_fixture(conn):
    years = ["2023-01-01", "2024-01-01"]
    bot_legs = {
        "us:金融指標:利率(期底)聯邦資金利率目標(%)": [5.375, 4.375],
        "us:實質GDP年成長率(%)": [2.5, 2.0],
        "us:物價指數:消費者物價年增率(%)": [3.4, 2.9],
        "us:對外貿易出口年增率(%)": [3.0, 4.0],
        "euro:實質GDP年成長率(經季節調整)(%)": [0.5, 0.8],
        "euro:物價指數:消費者物價年增率(%)": [5.4, 2.4],
        "euro:對外貿易出口年增率(%)": [2.0, 3.0],
    }
    for code, values in bot_legs.items():
        iid = _add(conn, "bot", code)
        _obs(conn, iid, years, values)
    pid = _add(conn, "cbc", "EG2AM01")
    _obs(conn, pid, _months(2023, 1, 24), [2.0] * 24, dim_values=("重貼現率",))
    fid = _add(conn, "cbc", "EG51M01")
    _obs(conn, fid, _months(2024, 1, 12), [30.0] * 11 + [31.5], dim_values=("美元即期匯率-日平均",))


def test_global_environment_rate_gap_widening(conn):
    _global_fixture(conn)
    r = analytics.global_environment(conn)
    gap = r["series"]["rate_differential"]
    assert gap["latest_year"] == "2024"
    assert gap["latest_pp"] == pytest.approx(2.0 - 4.375)   # −2.375
    assert gap["prev_pp"] == pytest.approx(2.0 - 5.375)     # −3.375
    assert gap["direction"] == "widening"
    assert any("rate_gap_widening" in s for s in r["signals"])


def test_global_environment_demand_signal(conn):
    _global_fixture(conn)
    r = analytics.global_environment(conn)
    assert any("global_demand_accelerating" in s for s in r["signals"])
    fx = r["series"]["usd_twd"]
    assert fx["value"] == pytest.approx(31.5)
    assert fx["mom_pct"] == pytest.approx((31.5 - 30.0) / 30.0 * 100)


def test_global_environment_missing(conn):
    r = analytics.global_environment(conn)
    assert len(r["errors"]) == 9  # 7 bot legs + 重貼現率 + 美元匯率


# ------------------------------------------------------------------ derive ---


def _simple_series(conn, source, code, dates, values):
    iid = _add(conn, source, code)
    _obs(conn, iid, dates, values)
    return iid


def test_derive_yoy(conn):
    _simple_series(conn, "cbc", "X1", ["2023-06-01", "2024-06-01"], [100.0, 110.0])
    r = analytics.derive(conn, [{"source": "cbc", "code": "X1"}], "yoy")
    assert r["computed"]["cbc:X1"]["yoy_pct"] == pytest.approx(10.0)
    assert r["computed"]["cbc:X1"]["latest"] == {"date": "2024-06-01", "value": 110.0}


def test_derive_spread_aligned(conn):
    _simple_series(conn, "cbc", "A", ["2024-01-01", "2024-02-01", "2024-03-01"], [10.0, 12.0, 14.0])
    _simple_series(conn, "cbc", "B", ["2024-02-01", "2024-03-01"], [2.0, 4.0])
    r = analytics.derive(conn, [{"source": "cbc", "code": "A", "label": "a"},
                                {"source": "cbc", "code": "B", "label": "b"}], "spread")
    assert r["computed"]["latest"] == {"date": "2024-03-01", "value": 10.0}
    assert [p["value"] for p in r["computed"]["series"]] == [10.0, 10.0]  # 12−2, 14−4


def test_derive_composite_threshold_cross(conn):
    _simple_series(conn, "cbc", "R", _months(2023, 1, 24), [float(i + 1) for i in range(24)])
    r = analytics.derive(conn, [{"source": "cbc", "code": "R", "label": "r"}], "composite",
                         weights={"r": 1.0}, threshold=1.6)
    assert r["computed"]["threshold_cross"] == "up"  # z24≈1.66 > 1.6 ≥ z23≈1.52


def test_derive_unknown_op(conn):
    _simple_series(conn, "cbc", "X", ["2024-01-01"], [1.0])
    r = analytics.derive(conn, [{"source": "cbc", "code": "X"}], "bogus")
    assert any("unknown op" in e for e in r["errors"])


def test_derive_unknown_tool_leg(conn):
    r = analytics.derive(conn, [{"tool": "no_such_tool", "series_key": "x"}], "yoy")
    assert any("unknown tool leg" in e for e in r["errors"])
    assert r["computed"] is None


def test_derive_tool_leg_business_cycle(conn):
    _simple_series(conn, "ndc", SCORE, ["2023-06-01", "2024-06-01"], [30.0, 33.0])
    r = analytics.derive(conn, [{"tool": "business_cycle", "series_key": "score"}], "yoy")
    assert r["computed"]["business_cycle:score"]["yoy_pct"] == pytest.approx(10.0)  # 30→33


def test_derive_pct_rank_window(conn):
    _simple_series(conn, "cbc", "P", _months(2020, 1, 36), [float(i % 12) for i in range(36)])
    r = analytics.derive(conn, [{"source": "cbc", "code": "P"}], "pct_rank", window=12)
    out = r["computed"]["cbc:P"]
    assert out["window_points"] == 12
