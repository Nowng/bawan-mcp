"""High-level analysis functions over the twei SQLite store (req.mcp.investment-signals).

Batch-1 tools: business_cycle / export_momentum / term_structure / credit_conditions.
Each function is a pure computation over a sqlite3 connection — no MCP, no network —
so the MCP layer (twei.server) stays a thin wrapper and everything is unit-testable
against synthetic fixtures (tests/test_analytics.py).

Design contract (design.analytics.*):
  * every result carries structured evidence: numbers + source:code + as-of date;
  * "signals" are documented heuristic flags, NOT buy/sell advice;
  * missing indicators never abort the whole dashboard — they land in "errors".
"""
# twei port: verbatim from stock twei repo twei/twei/analytics.py @ 031701e (MIT © 2026 Nowng), except import prefix twei.* → bawan.macro.* (plan: stock/bawan/2026-12-17-bawan-twei-merge-plan.md §2).

from __future__ import annotations

import sqlite3

from bawan.macro import queries

# --------------------------------------------------------------- helpers ----


def _fetch(
    conn: sqlite3.Connection,
    source: str,
    code: str,
    dims: tuple[str | None, str | None, str | None, str | None] | None = None,
) -> dict:
    """One indicator + its numeric observations. Never raises for missing data."""
    ind = queries.get_indicator(conn, source, code)
    if ind is None:
        return {"source": source, "code": code, "indicator": None, "obs": []}
    obs = list(queries.get_observations(conn, ind["id"], limit=100_000, dims=dims))
    return {"source": source, "code": code, "indicator": ind, "obs": obs}


def _numeric(obs: list[dict]) -> list[tuple[str, float]]:
    """[(date, value)] with non-null numeric values, date-ascending."""
    return [(o["date"], float(o["value"])) for o in obs if o["value"] is not None]


def _latest(series: list[tuple[str, float]]) -> dict | None:
    if not series:
        return None
    date, val = series[-1]
    return {"date": date, "value": val}


def _pct_change(prev: float | None, cur: float | None) -> float | None:
    if prev is None or cur is None or prev == 0:
        return None
    return round((cur - prev) / abs(prev) * 100, 2)


def _months_ago(date: str, n: int) -> str:
    """YYYY-MM-DD shifted back n months (day clamped to month length)."""
    import calendar

    y, m, d = (int(x) for x in date.split("-"))
    total = y * 12 + (m - 1) - n
    ty, tm = divmod(total, 12)
    return f"{ty:04d}-{tm + 1:02d}-{min(d, calendar.monthrange(ty, tm + 1)[1]):02d}"


def _yoy_at(series: list[tuple[str, float]], idx: int) -> float | None:
    """% change of series[idx] vs the same month one year earlier."""
    date, val = series[idx]
    target = _months_ago(date, 12)
    prev_val = dict(series).get(target)
    return _pct_change(prev_val, val)


def _yoy_abs(series: list[tuple[str, float]], idx: int | None = None) -> float | None:
    """Absolute change vs same month a year earlier (for rates in % units)."""
    if idx is None:
        idx = len(series) - 1
    date, val = series[idx]
    prev_val = dict(series).get(_months_ago(date, 12))
    return None if prev_val is None else round(val - prev_val, 3)


def _yoy(series: list[tuple[str, float]]) -> float | None:
    """Latest value vs the same month one year earlier (date arithmetic on YYYY-MM-DD)."""
    if len(series) < 2:
        return None
    return _yoy_at(series, len(series) - 1)


def _chg_n(series: list[tuple[str, float]], n: int) -> float | None:
    """% change over the last n monthly steps."""
    if len(series) < n + 1:
        return None
    return _pct_change(series[-n - 1][1], series[-1][1])


def _err(series: dict) -> str | None:
    """Human-readable error string when a leg has no data."""
    if series["indicator"] is None:
        return f"indicator not found: {series['source']}:{series['code']}"
    if not _numeric(series["obs"]):
        return f"no numeric observations: {series['source']}:{series['code']}"
    return None


def _direction(series: list[tuple[str, float]]) -> str | None:
    """rising / falling / flat over the last 3 monthly steps."""
    vals = [v for _, v in series[-4:]]
    if len(vals) < 4:
        return None
    if vals[-1] > vals[-2] > vals[-3]:
        return "rising"
    if vals[-1] < vals[-2] < vals[-3]:
        return "falling"
    return "flat"


def _asof(*legs: dict) -> str | None:
    dates = [o["date"] for leg in legs for o in leg["obs"] if o["date"]]
    return max(dates) if dates else None


def _result(errors: list[str], as_of: str | None, signals: list[str], **rest) -> dict:
    return {"as_of": as_of, "signals": signals, "errors": errors, **rest}


# ---------------------------------------------------- business_cycle (ndc) --

_NDC = "景氣指標與燈號:"
LIGHT = _NDC + "景氣對策信號"
SCORE = _NDC + "景氣對策信號綜合分數"
LEADING = _NDC + "領先指標綜合指數"
COINCIDENT = _NDC + "同時指標綜合指數"
LAGGING = _NDC + "落後指標綜合指數"


def business_cycle(conn: sqlite3.Connection) -> dict:
    """一鍵景氣儀表板：燈號、分數、領先/同時/落後指標＋相位判讀（design.analytics.business-cycle）。

    相位規則（文件化，非預測）：
      contraction  同時指標距 120 月高點回撤 >2% 且領先指標年增 ≤ 0
      recovery     同時指標回撤 >2% 但領先指標年增 > 0
      peak_risk    未回撤（>−2%）但領先指標 6 個月變化轉負
      expansion    其餘
    """
    errors: list[str] = []
    light_leg = _fetch(conn, "ndc", LIGHT)
    score_leg = _fetch(conn, "ndc", SCORE)
    lead_leg = _fetch(conn, "ndc", LEADING)
    coinc_leg = _fetch(conn, "ndc", COINCIDENT)
    lag_leg = _fetch(conn, "ndc", LAGGING)

    for leg in (score_leg, lead_leg, coinc_leg, lag_leg):
        e = _err(leg)
        if e:
            errors.append(e)

    light_series = [(o["date"], o["raw"]) for o in light_leg["obs"] if o["raw"]]
    light_history = [
        {"date": d, "light": r} for d, r in light_series[-12:]
    ]

    def idx_block(leg: dict) -> dict | None:
        s = _numeric(leg["obs"])
        if not s:
            return None
        last = _latest(s)
        return {
            **last,
            "name": leg["indicator"]["name"],
            "unit": leg["indicator"]["unit"],
            "mom_pct": _pct_change(s[-2][1], s[-1][1]) if len(s) >= 2 else None,
            "yoy_pct": _yoy(s),
            "chg_6m_pct": _chg_n(s, 6),
        }

    indices = {
        "score": idx_block(score_leg),
        "leading": idx_block(lead_leg),
        "coincident": idx_block(coinc_leg),
        "lagging": idx_block(lag_leg),
    }

    signals: list[str] = []
    phase: str | None = None
    coinc_s = _numeric(coinc_leg["obs"])
    lead_s = _numeric(lead_leg["obs"])
    if coinc_s and lead_s:
        recent = coinc_s[-120:]
        peak = max(v for _, v in recent)
        drawdown = recent[-1][1] / peak - 1 if peak else None
        lead_yoy = _yoy(lead_s)
        lead_chg6 = _chg_n(lead_s, 6)
        if drawdown is not None and drawdown <= -0.02:
            phase = "contraction" if (lead_yoy is not None and lead_yoy <= 0) else "recovery"
        elif drawdown is not None and lead_chg6 is not None and lead_chg6 < 0:
            phase = "peak_risk"
        else:
            phase = "expansion"
        signals.append(f"phase={phase}")
        signals.append(
            f"coincident_drawdown_from_120m_peak={round(drawdown * 100, 2)}%"
            if drawdown is not None else "coincident_drawdown=n/a"
        )

    score_val = indices["score"]["value"] if indices["score"] else None
    if score_val is not None:
        if score_val >= 32:
            signals.append("score_hot(>=32 黃紅/紅)")
        elif score_val <= 16:
            signals.append("score_cool(<=16 藍/黃藍)")

    light_now = light_history[-1]["light"] if light_history else None
    return _result(
        errors,
        _asof(light_leg, score_leg, lead_leg, coinc_leg, lag_leg),
        signals,
        phase=phase,
        light={"latest": light_now, "history_12m": light_history},
        score=score_val,
        indices=indices,
        sources={
            "light": f"ndc:{LIGHT}", "score": f"ndc:{SCORE}",
            "leading": f"ndc:{LEADING}", "coincident": f"ndc:{COINCIDENT}",
            "lagging": f"ndc:{LAGGING}",
        },
    )


# ------------------------------------------------- export_momentum (customs)

_C = "customs"
EXPORT = "出口總值(新臺幣千元)"
IMPORT = "進口總值(新臺幣千元)"
TRADE_NET = "出入超(新臺幣千元)"


def export_momentum(conn: sqlite3.Connection) -> dict:
    """出口/進口/出入超動能：年增率、3個月滾動年增、歷史新高旗標（design.analytics.export-momentum）。"""
    errors: list[str] = []
    legs = {}
    for key, code in (("export", EXPORT), ("import", IMPORT), ("trade_net", TRADE_NET)):
        legs[key] = _fetch(conn, _C, code)
        e = _err(legs[key])
        if e:
            errors.append(e)

    signals: list[str] = []
    blocks: dict[str, dict] = {}
    for key, leg in legs.items():
        s = _numeric(leg["obs"])
        if not s:
            continue
        last = _latest(s)
        yoy = _yoy(s)
        # 3-month rolling sum vs same 3 months a year earlier
        roll = roll_prev = None
        if len(s) >= 3:
            roll = sum(v for _, v in s[-3:])
            series_map = dict(s)
            last_date = s[-1][0]
            p3 = [series_map.get(_months_ago(last_date, k)) for k in (14, 13, 12)]
            if all(v is not None for v in p3):
                roll_prev = sum(p3)
        roll_yoy = _pct_change(roll_prev, roll)
        all_time_high = bool(s) and s[-1][1] >= max(v for _, v in s)
        # yoy trend: latest yoy vs the yoy 3 months ago
        yoy_trend = None
        if len(s) >= 4:
            y_now = _yoy_at(s, len(s) - 1)
            y_then = _yoy_at(s, len(s) - 4)
            if y_now is not None and y_then is not None:
                yoy_trend = "improving" if y_now > y_then else ("deteriorating" if y_now < y_then else "flat")
        blocks[key] = {
            "name": leg["indicator"]["name"],
            "unit": leg["indicator"]["unit"],
            **last,
            "yoy_pct": yoy,
            "roll3m_sum": roll,
            "roll3m_yoy_pct": roll_yoy,
            "all_time_high": all_time_high,
            "yoy_trend_3m": yoy_trend,
        }
        if all_time_high:
            signals.append(f"{key}_record_high")
        if yoy is not None:
            if yoy > 0 and yoy_trend == "improving":
                signals.append(f"{key}_expanding")
            elif yoy < 0 and yoy_trend == "deteriorating":
                signals.append(f"{key}_fading")

    return _result(
        errors,
        _asof(*legs.values()),
        signals,
        series=blocks,
        sources={k: f"{_C}:{c}" for k, c in (("export", EXPORT), ("import", IMPORT), ("trade_net", TRADE_NET))},
    )


def _mom(series: list[tuple[str, float]]) -> float | None:
    """Latest month-over-month % change; None unless last two dates are 1 month apart."""
    if len(series) < 2:
        return None
    d1, d2 = series[-2][0], series[-1][0]
    y1, m1 = int(d1[:4]), int(d1[5:7])
    y2, m2 = int(d2[:4]), int(d2[5:7])
    if (y2 * 12 + m2) - (y1 * 12 + m1) != 1:
        return None
    return _pct_change(series[-2][1], series[-1][1])


def _pct_rank(series: list[tuple[str, float]], window: int | None = None) -> tuple[float, int] | None:
    """Percentile rank (0-100) of the latest value within the lookback window."""
    vals = series[-window:] if window else series
    if len(vals) < 2:
        return None
    cur = vals[-1][1]
    below = sum(1 for _, v in vals[:-1] if v < cur)
    return round(below / (len(vals) - 1) * 100, 1), len(vals)


def _zscore(series: list[tuple[str, float]], window: int | None = None) -> float | None:
    """(latest − mean) / std over the window; None if not computable."""
    vals = series[-window:] if window else series
    if len(vals) < 2:
        return None
    xs = [v for _, v in vals]
    mean = sum(xs) / len(xs)
    var = sum((x - mean) ** 2 for x in xs) / len(xs)
    if var == 0:
        return None
    return round((xs[-1] - mean) / var ** 0.5, 2)


def _tail(series: list[tuple[str, float]], n: int = 24) -> list[dict]:
    return [{"date": d, "value": round(v, 3)} for d, v in series[-n:]]


# --------------------------------------------------- term_structure (cbc) ---

_CURVE_LEGS = (
    # (label, source, code, dims, tenor-order weight for the curve)
    ("policy_call", "cbc", "EG2AM01", ("重貼現率",), "policy"),
    ("overnight", "cbc", "EG37M01", ("隔夜-加權平均", "原始值"), "money"),
    ("cp_31_90", "cbc", "EG41M01", ("商業本票-初級市場-31-90天",), "money"),
    ("bank_lending", "cbc", "EG2BM01", ("基準放款利率",), "bank"),
    ("gov10y", "cbc", "EG43M01", ("十年期政府公債次級市場利率",), "long"),
)


def term_structure(conn: sqlite3.Connection) -> dict:
    """利率期限結構儀表板＋長短利差倒挂旗標（design.analytics.term-structure）。"""
    errors: list[str] = []
    legs = {}
    for label, source, code, dims, role in _CURVE_LEGS:
        legs[label] = {"source": source, "code": code, "dims": dims, "role": role,
                       "leg": _fetch(conn, source, code, dims)}
        e = _err(legs[label]["leg"])
        if e:
            errors.append(e)

    signals: list[str] = []
    curve = []
    for label, source, code, dims, role in _CURVE_LEGS:
        item = legs[label]
        s = _numeric(item["leg"]["obs"])
        if not s:
            continue
        last = _latest(s)
        yoy = _yoy(s)
        curve.append({
            "label": label, "role": role, "source": source, "code": code,
            "dims": list(dims), "unit": item["leg"]["indicator"]["unit"],
            **last, "yoy_pct": yoy, "yoy_change_pp": _yoy_abs(s),
        })

    # spread = long leg − money-market short leg, aligned on date
    spread: list[tuple[str, float]] = []
    long_s = _numeric(legs["gov10y"]["leg"]["obs"])
    short_s = _numeric(legs["overnight"]["leg"]["obs"])
    if long_s and short_s:
        short_map = dict(short_s)
        for date, lv in long_s:
            if date in short_map:
                spread.append((date, lv - short_map[date]))

    spread_info: dict | None = None
    if len(spread) >= 24:
        vals = [v for _, v in spread]
        cur = vals[-1]
        below = sum(1 for v in vals[:-1] if v < cur)
        pct_rank = round(below / (len(vals) - 1) * 100, 1)
        spread_info = {
            "definition": "10Y政府公債次級市場利率 − 隔夜拆款加權平均利率（百分点）",
            "latest": {"date": spread[-1][0], "value": round(cur, 3)},
            "history_points": len(vals),
            "pct_rank_in_history": pct_rank,
            "inverted": cur < 0,
            "bottom_5pct": pct_rank <= 5.0,
        }
        if cur < 0:
            signals.append("spread_inverted(衰退前兆旗標)")
        elif pct_rank <= 5.0:
            signals.append("spread_bottom_5pct(利差極度壓縮)")

    return _result(
        errors,
        _asof(*[leg["leg"] for leg in legs.values()]),
        signals,
        curve=curve,
        spread=spread_info,
        sources={label: f"{source}:{code} {dims}" for label, source, code, dims, _ in _CURVE_LEGS},
    )


# ------------------------------------------------ credit_conditions (cbc) ---

_CREDIT_LEGS = (
    # (label, source, code, dims) — values for cbc legs are already YoY growth %
    ("loans_all", "cbc", "EG73M01", ("全體貨幣機構放款與投資",)),
    ("consumer_loans", "cbc", "EF99M01", ("消費者貸款-小計", "年增率")),
    ("construction_loans", "cbc", "EF99M01", ("建築貸款", "年增率")),
    ("m1b_yoy", "cbc", "EF17M01", ("貨幣總計數-Ｍ１Ｂ", "年增率")),
    ("m2_yoy", "cbc", "EF17M01", ("貨幣總計數-Ｍ２", "年增率")),
    ("transfer_contribution", "securities", "COL04", None),
)


def credit_conditions(conn: sqlite3.Connection) -> dict:
    """信用環境儀表板：放款/消費貸/建築貸/M1B/M2 年增率＋劃撥貢獻率（design.analytics.credit-conditions）。"""
    errors: list[str] = []
    legs = {}
    for label, source, code, dims in _CREDIT_LEGS:
        legs[label] = {"source": source, "code": code, "dims": dims,
                       "leg": _fetch(conn, source, code, dims)}
        e = _err(legs[label]["leg"])
        if e:
            errors.append(e)

    signals: list[str] = []
    blocks: dict[str, dict] = {}
    for label, source, code, dims in _CREDIT_LEGS:
        item = legs[label]
        s = _numeric(item["leg"]["obs"])
        if not s:
            continue
        last = _latest(s)
        blocks[label] = {
            "label": label, "source": source, "code": code,
            "dims": list(dims) if dims else [],
            "unit": item["leg"]["indicator"]["unit"],
            **last,
            "direction_3m": _direction(s),
        }

    loans = _numeric(legs["loans_all"]["leg"]["obs"])
    m2 = _numeric(legs["m2_yoy"]["leg"]["obs"])
    if loans:
        gap = None
        if m2:
            v = dict(m2).get(loans[-1][0])
            gap = loans[-1][1] - v if v is not None else None
        if loans[-1][1] > 0 and _direction(loans) == "rising":
            signals.append("credit_expanding(放款年增為正且連續上升)")
        if gap is not None and gap > 5:
            signals.append("credit_overheating(放款年增−M2年增>5pp)")
        blocks["loans_all"]["gap_vs_m2_pp"] = round(gap, 2) if gap is not None else None

    return _result(
        errors,
        _asof(*[leg["leg"] for leg in legs.values()]),
        signals,
        series=blocks,
        sources={label: f"{source}:{code} {dims or ''}" for label, source, code, dims in _CREDIT_LEGS},
    )


# ------------------------------------------------ market_valuation (stocks) --

_MARKETS = ("listed", "otc")


def _valuation_market(conn: sqlite3.Connection, market: str) -> tuple[dict, list[str]]:
    """Per-market valuation block: PE, PBR, E/P, ERP, cap/GDP + percentile ranks."""
    errors: list[str] = []
    pe_leg = _fetch(conn, "stocks", f"{market}:本益比")
    mv_leg = _fetch(conn, "stocks", f"{market}:每股市值_元")
    nv_leg = _fetch(conn, "stocks", f"{market}:每股淨值_元")
    cap_leg = _fetch(conn, "stocks", f"{market}:市值占GDP比率")
    tr_code = "周轉率" if market == "listed" else "成交值周轉率"
    tr_leg = _fetch(conn, "stocks", f"{market}:{tr_code}")
    gov_leg = _fetch(conn, "cbc", "EG43M01", ("十年期政府公債次級市場利率",))
    for leg in (pe_leg, mv_leg, nv_leg, cap_leg, tr_leg, gov_leg):
        e = _err(leg)
        if e:
            errors.append(e)

    pe_s = _numeric(pe_leg["obs"])
    mv_s = _numeric(mv_leg["obs"])
    nv_s = _numeric(nv_leg["obs"])
    cap_s = _numeric(cap_leg["obs"])
    tr_s = _numeric(tr_leg["obs"])
    gov_s = _numeric(gov_leg["obs"])
    gov_map = dict(gov_s)

    pbr_s = ep_s = erp_s = None
    if mv_s and nv_s:
        nv_map = dict(nv_s)
        pbr_s = [(d, v / nv_map[d]) for d, v in mv_s if nv_map.get(d)]
    if pe_s:
        ep_s = [(d, 100.0 / v) for d, v in pe_s if v > 0]  # 盈餘轉虧時 E/P 失真，过滤 PE<=0
    if ep_s and gov_s:
        erp_s = [(d, v - gov_map[d]) for d, v in ep_s if d in gov_map]

    def block(s, label, **extra):
        if not s:
            return None
        last = _latest(s)
        return {"label": label, **last, **extra}

    cap_rank = _pct_rank(cap_s) if cap_s else None
    erp_rank = _pct_rank(erp_s) if erp_s else None
    block_out = {
        "pe": block(pe_s, "本益比(倍)"),
        "pbr": block(pbr_s, "PBR=每股市值/每股淨值"),
        "ep_pct": block(ep_s, "盈餘殖利率 E/P=100/PE (%)"),
        "erp_pp": block(erp_s, "ERP=E/P−10Y公債利差(百分点)",
                        pct_rank=erp_rank[0] if erp_rank else None),
        "cap_gdp_pct": block(cap_s, "市值占GDP比率(%)",
                             pct_rank=cap_rank[0] if cap_rank else None),
        "turnover": block(tr_s, tr_code),
    }
    return {"market": market, "series": block_out}, errors


def market_valuation(conn: sqlite3.Connection) -> dict:
    """股市估值儀表板：PE/PBR/E-P/ERP/市值占GDP＋歷史百分位（design.analytics.market-valuation）。

    signals（規則式旗標，非建議）：ERP 百分位 <=20 → valuation_expensive；
    >=80 → valuation_cheap；市值/GDP 百分位 >=80 → market_cap_gdp_elevated。
    """
    errors: list[str] = []
    signals: list[str] = []
    markets: dict = {}
    for market in _MARKETS:
        block_out, errs = _valuation_market(conn, market)
        markets[market] = block_out
        errors.extend(errs)
        erp = block_out["series"]["erp_pp"]
        cap = block_out["series"]["cap_gdp_pct"]
        if erp and erp.get("pct_rank") is not None:
            r = erp["pct_rank"]
            if r <= 20:
                signals.append(f"{market}:valuation_expensive(ERP百分位{r}<=20，估值偏貴旗標)")
            elif r >= 80:
                signals.append(f"{market}:valuation_cheap(ERP百分位{r}>=80，估值偏便宜旗標)")
        if cap and cap.get("pct_rank") is not None and cap["pct_rank"] >= 80:
            signals.append(f"{market}:market_cap_gdp_elevated(市值/GDP百分位{cap['pct_rank']}>=80)")

    legs = [_fetch(conn, "stocks", f"{m}:{c}") for m in _MARKETS
            for c in ("本益比", "每股市值_元", "每股淨值_元", "市值占GDP比率")]
    legs.append(_fetch(conn, "cbc", "EG43M01", ("十年期政府公債次級市場利率",)))
    return _result(
        errors,
        _asof(*legs),
        signals,
        markets=markets,
        method="PBR=市值/淨值；E/P=100/PE（PE<=0 过滤）；ERP=E/P−十年期公債利率；百分位=最新值在全部歷史中的位置",
        limitations="僅月度、僅上市+上櫃 aggregate（無產業/個股）；ERP 為純利差非風險溢酬模型；本益比可能為負或極端",
        sources={"pe": "stocks:{listed,otc}:本益比", "gov10y": "cbc:EG43M01 (十年期政府公債次級市場利率)",
                 "cap_gdp": "stocks:{listed,otc}:市值占GDP比率"},
    )


# ------------------------------------------------ market_sentiment (securities)


def market_sentiment(conn: sqlite3.Connection) -> dict:
    """股民情緒儀表板：融資水位/成交活絡/劃撥資金/股價指數（design.analytics.market-sentiment）。

    signals：margin_expanding（融資升且股價漲）、margin_fading、cash_inflow/outflow、
    price_volume_divergence（股價漲但成交縮）。
    """
    errors: list[str] = []
    legs = {}
    for label, code in (("margin", "COL05"), ("turnover", "COL06"), ("index", "COL07"),
                        ("transfer_bal", "COL00"), ("transfer_delta", "COL01")):
        legs[label] = _fetch(conn, "securities", code)
        e = _err(legs[label])
        if e:
            errors.append(e)

    signals: list[str] = []
    margin_s = _numeric(legs["margin"]["obs"])
    turnover_s = _numeric(legs["turnover"]["obs"])
    index_s = _numeric(legs["index"]["obs"])
    delta_s = _numeric(legs["transfer_delta"]["obs"])

    margin_dir = _direction(margin_s) if margin_s else None
    index_mom = _mom(index_s) if index_s else None
    turnover_chg3 = _chg_n(turnover_s, 3) if turnover_s else None
    cash_3m = sum(v for _, v in delta_s[-3:]) if len(delta_s) >= 3 else None

    if margin_s and margin_dir and index_mom is not None:
        if margin_dir == "rising" and index_mom > 0:
            signals.append("margin_expanding(融資升且股價漲，risk-on 但槓桿升高)")
        elif margin_dir == "falling":
            signals.append("margin_fading(融資連續下降，資金退潮)")
    if cash_3m is not None:
        if cash_3m > 0:
            signals.append("cash_inflow(劃撥存款近3月淨流入)")
        elif cash_3m < 0:
            signals.append("cash_outflow(劃撥存款近3月淨流出)")
    if index_mom is not None and turnover_chg3 is not None and index_mom > 0 and turnover_chg3 < 0:
        signals.append("price_volume_divergence(股價漲但成交縮，警訊)")

    def blk(label, s, **extra):
        if not s:
            return None
        return {"label": label, **_latest(s), **extra}

    return _result(
        errors,
        _asof(*legs.values()),
        signals,
        series={
            "margin_balance": blk("融資餘額月底餘額(億元)", margin_s,
                                  yoy_pct=_yoy(margin_s), direction_3m=margin_dir),
            "turnover_daily_avg": blk("成交值日平均(億元)", turnover_s, chg_3m_pct=turnover_chg3),
            "stock_index": blk("股價指數月平均", index_s, mom_pct=index_mom),
            "transfer_balance": blk("劃撥存款月底餘額(億元)", _numeric(legs["transfer_bal"]["obs"])),
            "transfer_3m_net": {"value": round(cash_3m, 1)} if cash_3m is not None else None,
        },
        method="融資/成交/指數皆 securities 月頻；劃撥淨流=COL01 近3月加總；direction_3m 為連續3月上升/下降/盤整",
        limitations=("DB 內沒有外資/投顧/自營商分層、當沖比重、董監事持股——無法計算機構/散戶結構情緒；"
                     "月頻無法做日內情緒；僅反映融資＋成交＋劃撥資金＋股價四面向"),
        sources={k: f"securities:{c}" for k, c in (("margin", "COL05"), ("turnover", "COL06"),
                 ("index", "COL07"), ("transfer", "COL00/COL01"))},
    )


# ------------------------------------------------ global_environment (bot+cbc)

_BOT_LEGS = (
    # (label, source, code) — bot codes are the full indicator name (code==name)
    ("fed_funds", "bot", "us:金融指標:利率(期底)聯邦資金利率目標(%)"),
    ("us_gdp", "bot", "us:實質GDP年成長率(%)"),
    ("us_cpi", "bot", "us:物價指數:消費者物價年增率(%)"),
    ("us_export_yoy", "bot", "us:對外貿易出口年增率(%)"),
    ("euro_gdp", "bot", "euro:實質GDP年成長率(經季節調整)(%)"),
    ("euro_cpi", "bot", "euro:物價指數:消費者物價年增率(%)"),
    ("euro_export_yoy", "bot", "euro:對外貿易出口年增率(%)"),
)


def global_environment(conn: sqlite3.Connection) -> dict:
    """全球環境儀表板：臺美利差/美歐出口需求/通膨/GDP/USD-TWD（design.analytics.global-environment）。

    signals：rate_gap_widening/narrowing、global_demand_accelerating/decelerating。
    """
    errors: list[str] = []
    legs = {}
    for label, source, code in _BOT_LEGS:
        legs[label] = _fetch(conn, source, code)
        e = _err(legs[label])
        if e:
            errors.append(e)
    policy_leg = _fetch(conn, "cbc", "EG2AM01", ("重貼現率",))
    fx_leg = _fetch(conn, "cbc", "EG51M01", ("美元即期匯率-日平均",))
    for leg in (policy_leg, fx_leg):
        e = _err(leg)
        if e:
            errors.append(e)

    signals: list[str] = []
    blocks: dict = {}
    for label, source, code in _BOT_LEGS:
        s = _numeric(legs[label]["obs"])
        if not s:
            continue
        blocks[label] = {"source": source, "code": code, **_latest(s),
                         "yoy_change_pp": _yoy_abs(s), "direction": _direction(s)}

    # 臺美利差：bot 為年頻（date=YYYY-01-01）；央行重貼現率取该年最后一个观测值对齐到年
    fed_s = _numeric(legs["fed_funds"]["obs"])
    policy_s = _numeric(policy_leg["obs"])
    rate_gap_by_year: dict[str, float] = {}
    if fed_s and policy_s:
        by_year: dict[str, float] = {}
        for d, v in policy_s:
            by_year[d[:4]] = v  # 月頻依時間序覆蓋 → 該年最後一值
        for d, fv in fed_s:
            pv = by_year.get(d[:4])
            if pv is not None:
                rate_gap_by_year[d[:4]] = round(pv - fv, 3)
    if len(rate_gap_by_year) >= 1:
        years = sorted(rate_gap_by_year)
        latest_gap = rate_gap_by_year[years[-1]]
        prev_gap = rate_gap_by_year[years[-2]] if len(years) >= 2 else None
        gap_dir = None
        if prev_gap is not None:
            if latest_gap > prev_gap:
                gap_dir = "widening"
                signals.append("rate_gap_widening(臺美利差擴大，資金流入誘因)")
            elif latest_gap < prev_gap:
                gap_dir = "narrowing"
                signals.append("rate_gap_narrowing(臺美利差收斂，資金外流壓力)")
        blocks["rate_differential"] = {
            "definition": "央行重貼現率(该年最後一值) − 美國聯邦資金利率目標(期底，區間取中點)，百分点",
            "latest_year": years[-1], "latest_pp": latest_gap,
            "prev_year": years[-2] if len(years) >= 2 else None,
            "prev_pp": prev_gap, "direction": gap_dir, "by_year": rate_gap_by_year,
        }

    us_exp = blocks.get("us_export_yoy", {}).get("value")
    euro_exp = blocks.get("euro_export_yoy", {}).get("value")
    if us_exp is not None and euro_exp is not None:
        if us_exp > 0 and euro_exp > 0:
            signals.append("global_demand_accelerating(美+歐出口年增同為正)")
        elif us_exp < 0 and euro_exp < 0:
            signals.append("global_demand_decelerating(美+歐出口年增同為負)")

    fx_s = _numeric(fx_leg["obs"])
    if fx_s:
        blocks["usd_twd"] = {"source": "cbc", "code": "EG51M01 (美元即期匯率-日平均)",
                             **_latest(fx_s), "mom_pct": _mom(fx_s), "yoy_pct": _yoy(fx_s)}

    return _result(
        errors,
        _asof(*legs.values(), policy_leg, fx_leg),
        signals,
        series=blocks,
        method="bot 年頻（僅 2022 起）只做方向性參考；利差以年对齐（央行取该年最後一值）；Fed 期底值、區間字串取中點",
        limitations=("bot 歷史短（4年）→ 不做精確迴歸或短週期判斷；DB 內沒有 DXY 美元指數，"
                     "以 USD/TWD 即期匯率作美元強弱 proxy"),
        sources={label: f"{source}:{code}" for label, source, code in _BOT_LEGS} | {
            "cbc_policy": "cbc:EG2AM01 (重貼現率)", "usd_twd": "cbc:EG51M01 (美元即期匯率-日平均)"},
    )


# ------------------------------------------------------------------ derive ----

_TOOL_LEG_REGISTRY = {
    # (tool, series_key) -> (source, code, dims) for raw series behind batch-1/2 tools
    ("business_cycle", "score"): ("ndc", SCORE, None),
    ("business_cycle", "leading"): ("ndc", LEADING, None),
    ("business_cycle", "coincident"): ("ndc", COINCIDENT, None),
    ("business_cycle", "lagging"): ("ndc", LAGGING, None),
    ("export_momentum", "export"): ("customs", EXPORT, None),
    ("export_momentum", "import"): ("customs", IMPORT, None),
    ("export_momentum", "trade_net"): ("customs", TRADE_NET, None),
}
for _label, _src, _code, _dims, _role in _CURVE_LEGS:
    _TOOL_LEG_REGISTRY[("term_structure", _label)] = (_src, _code, _dims)
for _label, _src, _code, _dims in _CREDIT_LEGS:
    _TOOL_LEG_REGISTRY.setdefault(("credit_conditions", _label), (_src, _code, _dims))


def _leg_spec(leg: dict) -> tuple[str, str, tuple | None, str]:
    """Normalize a derive leg dict → (source, code, dims_tuple, label)."""
    if "tool" in leg:
        key = (leg["tool"], leg.get("series_key", ""))
        if key not in _TOOL_LEG_REGISTRY:
            raise ValueError(f"unknown tool leg: {key[0]}/{key[1]}")
        src, code, dims = _TOOL_LEG_REGISTRY[key]
        label = leg.get("label") or f"{key[0]}:{key[1]}"
        return src, code, dims, label
    src = leg["source"]
    code = leg["code"]
    dims_dict = leg.get("dims") or {}
    dims = tuple(dims_dict.get(f"Table{i}") for i in range(1, 5))
    dims = dims if any(d is not None for d in dims) else None
    label = leg.get("label") or f"{src}:{code}"
    return src, code, dims, label


def _aligned_series(a: list[tuple[str, float]], b: list[tuple[str, float]],
                    combine) -> list[tuple[str, float]]:
    b_map = dict(b)
    return [(d, combine(v, b_map[d])) for d, v in a if d in b_map]


def derive(
    conn: sqlite3.Connection,
    legs: list[dict],
    op: str,
    window: int | None = None,
    weights: dict | None = None,
    threshold: float | None = None,
) -> dict:
    """通用衍生計算引擎（design.analytics.derive）：yoy/mom/pct_rank/zscore/spread/ratio/composite。

    legs: [{"source":..., "code":..., "dims": {"Table1": ...}, "label": ...}] 或
          [{"tool": "term_structure", "series_key": "gov10y", "label": ...}]（可混合）。
    純計算工具：無內建 signals 旗標；所有輸出附 method 與 citations。
    """
    errors: list[str] = []
    fetched: dict[str, list[tuple[str, float]]] = {}
    citations: dict[str, str] = {}
    specs: list[tuple[str, str, tuple | None, str]] = []
    for leg in legs or []:
        try:
            spec = _leg_spec(leg)
        except (KeyError, ValueError) as e:
            errors.append(str(e))
            continue
        src, code, dims, label = spec
        f = _fetch(conn, src, code, dims)
        e = _err(f)
        if e:
            errors.append(e)
            continue
        fetched[label] = _numeric(f["obs"])
        citations[label] = f"{src}:{code} {dims or ''} as_of {fetched[label][-1][0]}"
        specs.append(spec)

    if not fetched:
        return _result(errors, None, [], op=op, computed=None,
                       method=f"op={op} window={window}", citations=citations)

    as_of = _asof(*[_fetch(conn, s, c, d) for s, c, d, _ in specs])
    computed: dict = {}

    if op in ("yoy", "mom", "pct_rank", "zscore"):
        for label, s in fetched.items():
            if op == "yoy":
                computed[label] = {"latest": _latest(s), "yoy_pct": _yoy(s)}
            elif op == "mom":
                computed[label] = {"latest": _latest(s), "mom_pct": _mom(s)}
            elif op == "pct_rank":
                r = _pct_rank(s, window)
                computed[label] = {"latest": _latest(s),
                                   "pct_rank": r[0] if r else None, "window_points": r[1] if r else None}
            else:
                computed[label] = {"latest": _latest(s), "zscore": _zscore(s, window)}
    elif op in ("spread", "ratio"):
        if len(fetched) != 2:
            errors.append(f"{op} 需要恰好 2 個 legs（收到 {len(fetched)}）")
        else:
            (la, sa), (lb, sb) = fetched.items()
            combine = (lambda a, b: a - b) if op == "spread" else (lambda a, b: a / b if b else None)
            aligned = [(d, v) for d, v in _aligned_series(sa, sb, combine) if v is not None]
            computed = {"definition": f"{la} {'−' if op == 'spread' else '/'} {lb}，日期对齐相減/相除"}
            if aligned:
                computed["latest"] = {"date": aligned[-1][0], "value": round(aligned[-1][1], 3)}
                computed["series"] = _tail(aligned)
    elif op == "composite":
        weights = weights or {}
        unknown = set(weights) - set(fetched)
        if unknown:
            errors.append(f"weights 含未知 leg: {sorted(unknown)}")
        used = {k: v for k, v in weights.items() if k in fetched}
        if not used:
            errors.append("composite 需要 weights（{leg_label: weight}）")
        else:
            # 共同日期上，各 leg 用自身全歷史 z-score 正規化後加權
            common = {d for d, _ in fetched[next(iter(used))]}
            for s in list(used):
                common &= {d for d, _ in fetched[s]}
            stats = {}
            for label, s in fetched.items():
                if label not in used:
                    continue
                xs = [v for _, v in s]
                mean = sum(xs) / len(xs)
                var = sum((x - mean) ** 2 for x in xs) / len(xs) or 1.0
                stats[label] = (mean, var ** 0.5)
            comp: list[tuple[str, float]] = []
            for d in sorted(common):
                total = sum(w * ((dict(fetched[leg])[d] - stats[leg][0]) / stats[leg][1])
                            for leg, w in used.items())
                comp.append((d, total))
            computed = {"weights": used, "normalization": "z-score(各 leg 全歷史)",
                        "series": _tail(comp), "latest": _latest(comp) if comp else None}
            if threshold is not None and len(comp) >= 2:
                prev, cur = comp[-2][1], comp[-1][1]
                if prev < threshold <= cur:
                    computed["threshold_cross"] = "up"
                elif prev > threshold >= cur:
                    computed["threshold_cross"] = "down"
    else:
        errors.append(f"unknown op: {op!r}（可选 yoy/mom/pct_rank/zscore/spread/ratio/composite）")

    return _result(
        errors, as_of, [],
        op=op, computed=computed or None,
        method=f"op={op} window={window or '全歷史'} weights={weights}",
        citations=citations,
    )
