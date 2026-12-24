"""期權組合到期損益（payoff）— 純 numpy 純函式，無 I/O、無 service 依賴。

Roadmap P1 Task 1（`docs/superpowers/plans/2026-12-24-p1-roadmap.md`）。
與 pricer.py 同源慣例：Black-76 域純 numpy 不引 scipy；本模組更簡單——只算**到期**
內在價值，不做定價、不需波動率。

腿（leg）模型：
    {type: "call"|"put"|"stock", side: "long"|"short", strike: float,
     expiry: "YYYY-MM-DD", premium?: float, quantity?: int = 1}

- call 內在價值 = max(S − K, 0)；put = max(K − S, 0)；stock = S（正股腿，
  premium 欄位＝持股成本，long 正股 pnl = quantity × (S − premium)）。
- 符號慣例（Review Focus #1）：每腿 pnl = side_sign × quantity × (intrinsic − premium)，
  side_sign = +1（long）／−1（short）。long 付權利金（扣），short 收權利金（加）。
- premium 省略＝0（純內在價值），整組回傳標 `premium_source: "intrinsic"`；
  任一腿明示 premium 則 `"user"`（裁示 1：不做理論權利金推算）。
- v1 約束（裁示 6）：所有 legs 必須同一 expiry；underlying_price 語意＝TXO 期貨價。

Grid 與極值（plan step 3 裁決落地）：
- price_grid 省略時以 strikes ±10% 展開（np.linspace，201 點；stock-only 時
  underlying_price ±10%）。
- max_profit／max_loss 直接取 grid 掃描極值（v1 不做理論未受界限極值；grid 未覆蓋
  理論極值時數字僅為 grid 內極值——docstring 對呼叫端明示）。
- breakeven：相鄰 grid 點 pnl 符號變化處線性插值；pnl 恰為 0 的 grid 點直接收錄。
"""

from __future__ import annotations

from typing import Any

import numpy as np

__all__ = ["compute_payoffs"]

_GRID_POINTS = 201
_VALID_TYPES = ("call", "put", "stock")
_VALID_SIDES = ("long", "short")
_SIDE_SIGN = {"long": 1.0, "short": -1.0}
_GRID_MARGIN = 0.10


def _validate_leg(raw: Any, index: int) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError(f"legs[{index}] must be a dict")
    for field in ("type", "side"):
        if field not in raw:
            raise ValueError(f"legs[{index}] missing required field '{field}'")
    leg_type = raw["type"]
    side = raw["side"]
    if leg_type not in _VALID_TYPES:
        raise ValueError(f"legs[{index}] unknown type '{leg_type}' (allowed: {_VALID_TYPES})")
    if side not in _VALID_SIDES:
        raise ValueError(f"legs[{index}] unknown side '{side}' (allowed: {_VALID_SIDES})")
    strike = float(raw.get("strike", 0.0))
    if leg_type != "stock" and "strike" not in raw:
        raise ValueError(f"legs[{index}] missing required field 'strike'")
    if leg_type != "stock" and strike <= 0.0:
        raise ValueError(f"legs[{index}] strike must be positive, got {strike}")
    quantity = int(raw.get("quantity", 1))
    if quantity <= 0:
        raise ValueError(f"legs[{index}] quantity must be positive, got {quantity}")
    premium = float(raw.get("premium", 0.0))
    if premium < 0.0:
        raise ValueError(f"legs[{index}] premium must be non-negative, got {premium}")
    expiry = str(raw.get("expiry", ""))
    if leg_type != "stock" and not expiry:
        raise ValueError(f"legs[{index}] missing required field 'expiry'")
    return {
        "type": leg_type,
        "side": side,
        "strike": strike,
        "expiry": expiry,
        "premium": premium,
        "quantity": quantity,
        "premium_provided": "premium" in raw,
    }


def _intrinsic(legs: list[dict[str, Any]], prices: np.ndarray) -> np.ndarray:
    pnl = np.zeros_like(prices)
    for leg in legs:
        sign = _SIDE_SIGN[leg["side"]] * leg["quantity"]
        if leg["type"] == "call":
            intrinsic = np.maximum(prices - leg["strike"], 0.0)
        elif leg["type"] == "put":
            intrinsic = np.maximum(leg["strike"] - prices, 0.0)
        else:  # stock：premium 欄位＝持股成本
            intrinsic = prices
        pnl += sign * (intrinsic - leg["premium"])
    return pnl


def compute_payoffs(
    legs: list[dict[str, Any]],
    underlying_price: float,
    price_grid: list[float] | None = None,
) -> dict[str, Any]:
    """到期損益曲線＋breakeven＋grid 極值（純函式；錯誤一律 raise ValueError）。

    legs: 非空 list[dict]（see module docstring）；所有 legs 同一 expiry（v1 裁示 6）。
    underlying_price: 標的價（TXO 期貨價語意），僅作 grid 展開備援與快照輸出。
    price_grid: 自選評估價列；省略時 strikes ±10% 展開 201 點（stock-only 時
    underlying_price ±10%）。

    回傳 {"points": [{price, pnl}...], "breakevens": [float], "max_profit": float|None,
    "max_loss": float|None, "legs_normalized": [...], "premium_source": "intrinsic"|"user",
    "underlying_price": float}。max_profit／max_loss 為 **grid 掃描極值**（見模組
    docstring），非理論未受界限極值。
    """
    if not isinstance(legs, list) or not legs:
        raise ValueError("legs must be a non-empty list")
    normalized = [_validate_leg(leg, i) for i, leg in enumerate(legs)]
    expiries = {leg["expiry"] for leg in normalized if leg["type"] != "stock"}
    if len(expiries) > 1:
        raise ValueError(f"v1 supports a single expiry per組合, got {sorted(expiries)}")
    if underlying_price <= 0.0:
        raise ValueError(f"underlying_price must be positive, got {underlying_price}")

    if price_grid is not None:
        grid = np.asarray(price_grid, dtype=float)
        if grid.ndim != 1 or grid.size < 1:
            raise ValueError("price_grid must be a 1-D sequence with at least 1 point")
    else:
        strikes = [leg["strike"] for leg in normalized if leg["type"] != "stock"]
        center = min(strikes) if strikes else underlying_price
        spread = max(strikes) if strikes else underlying_price
        lo, hi = center * (1.0 - _GRID_MARGIN), spread * (1.0 + _GRID_MARGIN)
        grid = np.linspace(lo, hi, _GRID_POINTS)

    pnl = _intrinsic(normalized, grid)
    points = [{"price": float(p), "pnl": float(v)} for p, v in zip(grid, pnl, strict=True)]

    breakevens: list[float] = []
    for i in range(len(grid) - 1):
        y0, y1 = pnl[i], pnl[i + 1]
        if y0 == 0.0:
            breakevens.append(float(grid[i]))
        elif y0 * y1 < 0.0:
            t = y0 / (y0 - y1)
            breakevens.append(float(grid[i] + t * (grid[i + 1] - grid[i])))
    if pnl[-1] == 0.0:
        breakevens.append(float(grid[-1]))

    premium_source = "user" if any(leg["premium_provided"] for leg in normalized) else "intrinsic"
    return {
        "points": points,
        "breakevens": breakevens,
        "max_profit": float(np.max(pnl)),
        "max_loss": float(np.min(pnl)),
        "legs_normalized": [
            {k: v for k, v in leg.items() if k != "premium_provided"} for leg in normalized
        ],
        "premium_source": premium_source,
        "underlying_price": float(underlying_price),
    }
