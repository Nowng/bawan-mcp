"""Black-76 選擇權定價／ implied volatility／Greeks — 純 numpy，不引 scipy。

Roadmap §3c（`stock/bawan/2026-12-18-bawan-ta-algo-roadmap-plan.md`:67-69）裁定：
「Black-76 純 numpy pricer（牛頓法解 IV，不引 scipy）→ options_implied_volatility /
options_greeks / IV 曲面」。不引 scipy 的理由：延後 `[portfolio-opt]` extra 的 scipy
約束（roadmap §1 裁決 5／§6 風險列），並讓本域零重依賴。

Black-76（1976）對期貨標的定價：
    d1 = [ln(F/K) + ½σ²T] / (σ√T)，  d2 = d1 − σ√T，  disc = e^{−rT}
    call = disc·(F·N(d1) − K·N(d2))
    put  = disc·(K·N(−d2) − F·N(−d1))
N(·) 為標準常態cdf，以 `math.erf` 精確計算（非 scipy）。

IV 以牛頓法（vega 導數）求解，收斂容差 1e-8、上限 200 次；vega 過小或牛頓發散時
退到二分法保底（在 [1e-6, 10] 區間），仍不收斂則 raise ValueError。所有函式為純量、
纯函數（無 I/O、無全域狀態），便于有限差分化驗證。
"""

from __future__ import annotations

import math

__all__ = [
    "black76_price",
    "greeks",
    "implied_volatility",
    "norm_cdf",
    "norm_pdf",
    "time_to_expiry_years",
]

# 時間計價慣例：日曆日／365（v1 pricer 不計交易日曆，文件標明）。
_DAYS_PER_YEAR = 365.0
_IV_TOL = 1e-8
_IV_MAX_ITER = 200
_IV_BRACKET_LO = 1e-6
_IV_BRACKET_HI = 10.0


def norm_cdf(x: float) -> float:
    """標準常態累積分布函數 N(x)（math.erf 精確值，無 scipy）。"""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_pdf(x: float) -> float:
    """標準常態機率密度函數 n(x)。"""
    return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


def time_to_expiry_years(expiry, as_of=None) -> float:
    """到期天數 → 年化 T（日曆日／365）。expiry/as_of 可為 date 或 ISO 字串。"""
    from datetime import date as _date

    def _to_date(v):
        if isinstance(v, _date):
            return v
        return _date.fromisoformat(str(v))

    expiry_d = _to_date(expiry)
    as_of_d = _to_date(as_of) if as_of is not None else expiry_d  # 呼叫端負責傳 as_of
    days = (expiry_d - as_of_d).days
    return days / _DAYS_PER_YEAR


def _validate_inputs(
    futures_price: float, strike: float, t_years: float, rate: float, vol: float
) -> None:
    if not (futures_price > 0):
        raise ValueError(f"futures_price must be > 0, got {futures_price!r}")
    if not (strike > 0):
        raise ValueError(f"strike must be > 0, got {strike!r}")
    if not (t_years > 0):
        raise ValueError(f"t_years must be > 0, got {t_years!r}")
    if not math.isfinite(rate):
        raise ValueError(f"rate must be finite, got {rate!r}")
    if not (vol > 0):
        raise ValueError(f"vol must be > 0, got {vol!r}")


def _normalize_option_type(option_type: str) -> str:
    t = str(option_type).strip().lower()
    if t in ("call", "c"):
        return "call"
    if t in ("put", "p"):
        return "put"
    raise ValueError(f"option_type must be 'call' or 'put', got {option_type!r}")


def _d1_d2(futures_price: float, strike: float, t_years: float, vol: float):
    sqrt_t = math.sqrt(t_years)
    d1 = (math.log(futures_price / strike) + 0.5 * vol * vol * t_years) / (vol * sqrt_t)
    d2 = d1 - vol * sqrt_t
    return d1, d2


def black76_price(
    futures_price: float,
    strike: float,
    t_years: float,
    rate: float,
    vol: float,
    option_type: str = "call",
) -> float:
    """Black-76 期貨選擇權理論價（純量）。"""
    _validate_inputs(futures_price, strike, t_years, rate, vol)
    kind = _normalize_option_type(option_type)
    d1, d2 = _d1_d2(futures_price, strike, t_years, vol)
    disc = math.exp(-rate * t_years)
    if kind == "call":
        return disc * (futures_price * norm_cdf(d1) - strike * norm_cdf(d2))
    return disc * (strike * norm_cdf(-d2) - futures_price * norm_cdf(-d1))


def greeks(
    futures_price: float,
    strike: float,
    t_years: float,
    rate: float,
    vol: float,
    option_type: str = "call",
) -> dict[str, float]:
    """Black-76 解析式 Greek：delta／gamma／vega／theta（純量）。

    慣例（文件標明，供有限差分驗證）：
    - delta = ∂price/∂F（每單位期貨價）；call=disc·N(d1)，put=−disc·N(−d1)。
    - gamma = ∂²price/∂F²（call/put 同）= disc·n(d1)/(F·σ·√T)。
    - vega  = ∂price/∂σ（每 1.00 波動；換算每 1 個 vol point 請除以 100；call/put 同）
              = disc·F·n(d1)·√T。
    - theta = ∂price/∂t（年化，長部位為時間衰減＋r·price carry 項）：
              call/put 共享衰減項 −disc·F·n(d1)·σ/(2√T)，加 +r·price（put-call parity 一致）。
    """
    _validate_inputs(futures_price, strike, t_years, rate, vol)
    kind = _normalize_option_type(option_type)
    d1, _d2 = _d1_d2(futures_price, strike, t_years, vol)
    disc = math.exp(-rate * t_years)
    sqrt_t = math.sqrt(t_years)
    pdf_d1 = norm_pdf(d1)

    price = black76_price(futures_price, strike, t_years, rate, vol, kind)
    if kind == "call":
        delta = disc * norm_cdf(d1)
    else:
        delta = -disc * norm_cdf(-d1)
    gamma = disc * pdf_d1 / (futures_price * vol * sqrt_t)
    vega = disc * futures_price * pdf_d1 * sqrt_t
    decay = -disc * futures_price * pdf_d1 * vol / (2.0 * sqrt_t)
    theta = decay + rate * price
    return {"delta": delta, "gamma": gamma, "vega": vega, "theta": theta, "price": price}


def implied_volatility(
    market_price: float,
    futures_price: float,
    strike: float,
    t_years: float,
    rate: float,
    option_type: str = "call",
    *,
    tol: float = _IV_TOL,
    max_iter: int = _IV_MAX_ITER,
) -> float:
    """由市場價反解隐含波動率 σ（牛頓法＋二分法保底）。

    收斂條件 |price(σ) − market| < tol；牛頓 vega 過小或跳出區間時改二分。
    無法收斂（价格無解／超出 [1e-6, 10]）raise ValueError。
    """
    if not (market_price > 0):
        raise ValueError(f"market_price must be > 0, got {market_price!r}")
    _validate_inputs(futures_price, strike, t_years, rate, 1.0)  # 僅驗 F/K/T/r 網格
    kind = _normalize_option_type(option_type)

    def price_at(vol: float) -> float:
        return black76_price(futures_price, strike, t_years, rate, vol, kind)

    # 二分法保底區間：先確認 market_price 落在 bracket 內。
    lo_price = price_at(_IV_BRACKET_LO)
    hi_price = price_at(_IV_BRACKET_HI)
    if market_price <= lo_price or market_price >= hi_price:
        raise ValueError(
            f"no implied volatility solution: market_price {market_price} outside "
            f"bracket [{lo_price}, {hi_price}] for T={t_years}, K={strike}, F={futures_price}"
        )

    # 牛頓法初值（ATM 近似）。
    atm_vol = (
        math.sqrt(2.0 * math.pi / t_years)
        * market_price
        / (math.exp(-rate * t_years) * futures_price)
    )
    vol = min(max(atm_vol, _IV_BRACKET_LO), _IV_BRACKET_HI)
    for _ in range(max_iter):
        price = price_at(vol)
        diff = price - market_price
        if abs(diff) < tol:
            return vol
        # vega 導數（解析）。
        d1, _ = _d1_d2(futures_price, strike, t_years, vol)
        disc = math.exp(-rate * t_years)
        vega = disc * futures_price * norm_pdf(d1) * math.sqrt(t_years)
        if vega < 1e-12:
            break  # 退化 → 改二分
        step = diff / vega
        new_vol = vol - step
        if not (_IV_BRACKET_LO < new_vol < _IV_BRACKET_HI):
            break  # 跳出區間 → 改二分
        vol = new_vol

    # 二分法保底。
    lo, hi = _IV_BRACKET_LO, _IV_BRACKET_HI
    for _ in range(max_iter):
        mid = 0.5 * (lo + hi)
        diff = price_at(mid) - market_price
        if abs(diff) < tol:
            return mid
        if diff < 0:
            lo = mid
        else:
            hi = mid
    raise ValueError(
        f"implied volatility did not converge within {max_iter} iterations "
        f"(market_price={market_price})"
    )
