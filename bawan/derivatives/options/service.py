"""§3c OptionsService：Black-76 IV／Greeks／IV 曲面 — 純計算服務。

本域為**純計算**（無 I/O、無外部資料源）：工具吃呼叫端供給的列（option quotes）
與標的期貨價，做 Black-76 反解／Greeks／曲面彙總。資料餵入沿用既有 TAIFEX／FinMind
工具（`get_daily_options_market_report`／`get_daily_futures_market_report`／FinMind
`TaiwanOptionDaily`）；live-fetch wrapper 列為 follow-up（dataprobe 已驗證 FinMind
免費層可用，見 `stock/bawan/p2e-options-dataprobe.md`）。

無風利率 r 默认 1.75%（dataprobe 未決事項 #1 建議值），可由 `rate` 參數覆蓋；
文件標明此假設。時間計價採日曆日／365（pricer.time_to_expiry_years）。
"""

from __future__ import annotations

import logging
import math
from datetime import date
from typing import Any

from bawan.derivatives.options.pricer import (
    black76_price,
    time_to_expiry_years,
)
from bawan.derivatives.options.pricer import (
    greeks as _black76_greeks,
)
from bawan.derivatives.options.pricer import (
    implied_volatility as _black76_iv,
)

logger = logging.getLogger(__name__)

# 無風利率默认值（dataprobe 未決事項 #1：建議 1.75%，可參數覆蓋）。
DEFAULT_RATE = 0.0175
# DoS 防護：单次曲面请求的列上限（比對 backtest/factor service 前例）。
MAX_SURFACE_ROWS = 5_000

__all__ = ["DEFAULT_RATE", "MAX_SURFACE_ROWS", "OptionsService"]


def _as_positive_float(value: Any, name: str) -> float:
    """Numeric + finite + strictly positive（rate 除外，走 _coerce_rate）。"""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric, got {type(value).__name__}")  # noqa: TRY004 — 服务契约：所有验证失败一律 ValueError
    f = float(value)
    if not math.isfinite(f):
        raise ValueError(f"{name} must be finite, got {value!r}")
    if not f > 0:
        raise ValueError(f"{name} must be > 0, got {value!r}")
    return f


def _as_option_type(value: Any) -> str:
    t = str(value).strip().lower()
    if t in ("call", "c"):
        return "call"
    if t in ("put", "p"):
        return "put"
    raise ValueError(f"option_type must be 'call' or 'put', got {value!r}")


class OptionsService:
    """選擇權 IV／Greeks／曲面計算服務（純計算、無資料源依賴）。"""

    # --- 公開 API ---------------------------------------------------------------

    def implied_volatility(
        self,
        market_price: Any,
        futures_price: Any,
        strike: Any,
        expiry: Any,
        rate: Any = DEFAULT_RATE,
        option_type: Any = "call",
        as_of: Any = None,
    ) -> dict[str, Any]:
        """由市場價反解隐含波動率（牛頓法＋二分保底）。

        expiry/as_of 為 date 或 ISO 字串；as_of 預設今日。回傳 implied_volatility、
        理论價核對（price_at_iv）與輸入快照。
        """
        mp = _as_positive_float(market_price, "market_price")
        f = _as_positive_float(futures_price, "futures_price")
        k = _as_positive_float(strike, "strike")
        r = self._coerce_rate(rate)
        kind = _as_option_type(option_type)
        t = self._t_years(expiry, as_of)
        iv = _black76_iv(mp, f, k, t, r, kind)
        price_at_iv = black76_price(f, k, t, r, iv, kind)
        return {
            "status": "success",
            "implied_volatility": iv,
            "price_at_iv": price_at_iv,
            "market_price": mp,
            "futures_price": f,
            "strike": k,
            "rate": r,
            "option_type": kind,
            "t_years": t,
            "expiry": str(expiry),
            "as_of": str(as_of) if as_of is not None else date.today().isoformat(),
        }

    def greeks(
        self,
        futures_price: Any,
        strike: Any,
        expiry: Any,
        volatility: Any,
        rate: Any = DEFAULT_RATE,
        option_type: Any = "call",
        as_of: Any = None,
    ) -> dict[str, Any]:
        """Black-76 解析式 Greek：delta／gamma／vega／theta（＋理論價）。

        volatility 為年化波動率（小數，0.22 = 22%）。vega 每 1.00 波動（除以 100 得
        每 vol point）；theta 年化。慣例見 pricer.greeks docstring。
        """
        f = _as_positive_float(futures_price, "futures_price")
        k = _as_positive_float(strike, "strike")
        vol = _as_positive_float(volatility, "volatility")
        r = self._coerce_rate(rate)
        kind = _as_option_type(option_type)
        t = self._t_years(expiry, as_of)
        g = _black76_greeks(f, k, t, r, vol, kind)
        return {
            "status": "success",
            **g,
            "futures_price": f,
            "strike": k,
            "volatility": vol,
            "rate": r,
            "option_type": kind,
            "t_years": t,
            "expiry": str(expiry),
            "as_of": str(as_of) if as_of is not None else date.today().isoformat(),
        }

    def iv_surface(
        self,
        rows: Any,
        futures_price: Any,
        rate: Any = DEFAULT_RATE,
        as_of: Any = None,
    ) -> dict[str, Any]:
        """单日全履约价 IV 曲面：逐列反解 IV ＋ 曲面彙總（ATM／OI 加權／均值）。

        rows: list[dict]，每筆需 strike／option_type／expiry／市場價（settlement_price
        優先、close 其次、market_price 備援）；可帶 open_interest／volume／option_id 當標籤。無法反解或
        欄位缺漏的列跳過並記於 skipped。
        """
        if not isinstance(rows, list) or not rows:
            raise ValueError("rows must be a non-empty list")
        if len(rows) > MAX_SURFACE_ROWS:
            raise ValueError(f"too many rows: {len(rows)} (max {MAX_SURFACE_ROWS})")
        f = _as_positive_float(futures_price, "futures_price")
        r = self._coerce_rate(rate)

        contracts: list[dict[str, Any]] = []
        skipped: list[dict[str, Any]] = []
        for i, row in enumerate(rows):
            try:
                if not isinstance(row, dict):
                    raise ValueError(f"row {i}: must be an object")  # noqa: TRY004 — 服务契约：所有验证失败一律 ValueError
                k = _as_positive_float(row.get("strike"), f"row {i} strike")
                kind = _as_option_type(row.get("option_type"))
                expiry = row.get("expiry")
                if expiry is None:
                    raise ValueError(f"row {i}: missing expiry")
                price = row.get("settlement_price")
                if price is None or price == 0:
                    price = row.get("close")
                if price is None or price == 0:
                    price = row.get("market_price")
                if price is None or price == 0:
                    raise ValueError(f"row {i}: no settlement_price / close / market_price")
                mp = _as_positive_float(price, f"row {i} market_price")
                t = self._t_years(expiry, as_of)
                if t <= 0:
                    raise ValueError(f"row {i}: t_years <= 0 (expiry {expiry})")
                iv = _black76_iv(mp, f, k, t, r, kind)
                oi = row.get("open_interest")
                oi = (
                    float(oi)
                    if isinstance(oi, (int, float)) and not isinstance(oi, bool) and oi > 0
                    else None
                )
                contracts.append(
                    {
                        "option_id": row.get("option_id"),
                        "strike": k,
                        "option_type": kind,
                        "expiry": str(expiry),
                        "market_price": mp,
                        "implied_volatility": iv,
                        "t_years": t,
                        "open_interest": oi,
                    }
                )
            except ValueError as exc:
                skipped.append({"row": i, "reason": str(exc)})

        if not contracts:
            raise ValueError(
                f"no contract yielded a valid IV ({len(skipped)} skipped): {skipped[:3]}"
            )

        return {
            "status": "success",
            "futures_price": f,
            "rate": r,
            "as_of": str(as_of) if as_of is not None else date.today().isoformat(),
            "contracts": contracts,
            "solved": len(contracts),
            "skipped": skipped,
            "summary": self._surface_summary(contracts, f),
        }

    # --- 内部辅助 ---------------------------------------------------------------

    @staticmethod
    def _coerce_rate(rate: Any) -> float:
        """rate: None → DEFAULT_RATE；numeric → 有限 floats（允許 0／負值）；其餘 ValueError。"""
        if rate is None:
            return DEFAULT_RATE
        if isinstance(rate, bool) or not isinstance(rate, (int, float)):
            raise ValueError(f"rate must be numeric, got {type(rate).__name__}")  # noqa: TRY004 — 服务契约：所有验证失败一律 ValueError
        f = float(rate)
        if not math.isfinite(f):
            raise ValueError(f"rate must be finite, got {rate!r}")
        return f

    @staticmethod
    def _t_years(expiry: Any, as_of: Any) -> float:
        try:
            return time_to_expiry_years(expiry, as_of if as_of is not None else date.today())
        except (ValueError, TypeError) as exc:
            raise ValueError(f"invalid expiry/as_of ({expiry!r}/{as_of!r}): {exc}") from exc

    @staticmethod
    def _surface_summary(contracts: list[dict[str, Any]], futures_price: float) -> dict[str, Any]:
        def iv_near(strike: float, kind: str) -> tuple[float | None, float | None]:
            same = [c for c in contracts if c["option_type"] == kind]
            if not same:
                return None, None
            best = min(same, key=lambda c: abs(c["strike"] - strike))
            return best["implied_volatility"], best["strike"]

        atm_call_iv, atm_call_strike = iv_near(futures_price, "call")
        atm_put_iv, atm_put_strike = iv_near(futures_price, "put")
        ivs = [c["implied_volatility"] for c in contracts]
        oi_pairs = [
            (c["implied_volatility"], c["open_interest"]) for c in contracts if c["open_interest"]
        ]
        oi_weighted = (
            sum(iv * oi for iv, oi in oi_pairs) / sum(oi for _, oi in oi_pairs)
            if oi_pairs
            else None
        )
        return {
            "atm_call_iv": atm_call_iv,
            "atm_call_strike": atm_call_strike,
            "atm_put_iv": atm_put_iv,
            "atm_put_strike": atm_put_strike,
            "mean_iv": sum(ivs) / len(ivs),
            "oi_weighted_iv": oi_weighted,
            "min_strike": min(c["strike"] for c in contracts),
            "max_strike": max(c["strike"] for c in contracts),
        }
