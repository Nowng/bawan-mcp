"""開放選股欄位目錄＋條件評測器（純函式；P2 roadmap Task 5）。

v1  curated 20 欄（technical 13＋valuation 3＋chips 4），一層
``all``／``any`` JSON 条件。本模組零依賴——不 import 本網域其他模組，
也不碰其他網域；三來源 wiring 在 Task 6（custom_service）。

条件格式::

    {"all": [{"field": "close", "op": ">", "threshold": 100},
             {"field": "rsi_14", "op": "between", "threshold": [30, 70]}]}

``op`` 為封閉列舉（``OPS``）；``between`` 含边界；欄位值為 ``None``
（無資料）時該条件恒 False。
"""

from __future__ import annotations

from typing import Any

# -- v1 欄位目錄（20 欄） -------------------------------------------------------

FIELD_CATALOG: dict[str, dict[str, str]] = {
    # technical（13）——bawan.technical frame 指標可直接供給
    "close": {
        "label": "收盤價",
        "source": "technical",
        "unit": "元",
        "description": "最近一個交易日收盤價",
    },
    "sma_5": {
        "label": "5日均線",
        "source": "technical",
        "unit": "元",
        "description": "5 日簡單移動平均",
    },
    "sma_10": {
        "label": "10日均線",
        "source": "technical",
        "unit": "元",
        "description": "10 日簡單移動平均",
    },
    "sma_20": {
        "label": "20日均線",
        "source": "technical",
        "unit": "元",
        "description": "20 日簡單移動平均",
    },
    "sma_60": {
        "label": "60日均線",
        "source": "technical",
        "unit": "元",
        "description": "60 日簡單移動平均",
    },
    "rsi_14": {
        "label": "RSI(14)",
        "source": "technical",
        "unit": "",
        "description": "14 日相對強弱指標（0–100）",
    },
    "macd": {
        "label": "MACD",
        "source": "technical",
        "unit": "",
        "description": "MACD 線（12-26-9）",
    },
    "macd_hist": {
        "label": "MACD柱",
        "source": "technical",
        "unit": "",
        "description": "MACD 柱狀體（MACD − .signal）",
    },
    "atr_14": {
        "label": "ATR(14)",
        "source": "technical",
        "unit": "元",
        "description": "14 日平均真實波幅",
    },
    "volume": {
        "label": "成交量",
        "source": "technical",
        "unit": "股",
        "description": "最近一個交易日成交量",
    },
    "volume_ratio_5d": {
        "label": "量比(5日)",
        "source": "technical",
        "unit": "倍",
        "description": "当日成交量÷近 5 日均量",
    },
    "mom_20d": {
        "label": "20日動能",
        "source": "technical",
        "unit": "%",
        "description": "20 日漲跌百分比",
    },
    "mom_60d": {
        "label": "60日動能",
        "source": "technical",
        "unit": "%",
        "description": "60 日漲跌百分比",
    },
    # valuation（3）——BWIBBU_d 月財報口徑
    "per": {
        "label": "本益比",
        "source": "valuation",
        "unit": "倍",
        "description": "Price/Earnings（月財報 EPS 口徑）",
    },
    "pbr": {
        "label": "股價淨值比",
        "source": "valuation",
        "unit": "倍",
        "description": "Price/Book（月財報 equity 口徑）",
    },
    "dividend_yield": {
        "label": "股息率",
        "source": "valuation",
        "unit": "%",
        "description": "近年度現金股息÷價格",
    },
    # chips（4）——三大法人近 5 個交易日累計（張）
    "foreign_net_5d": {
        "label": "外資5日淨額",
        "source": "chips",
        "unit": "張",
        "description": "外陸資買賣超合計（近 5 個交易日）",
    },
    "trust_net_5d": {
        "label": "投信5日淨額",
        "source": "chips",
        "unit": "張",
        "description": "投信買賣超合計（近 5 個交易日）",
    },
    "dealer_net_5d": {
        "label": "自營商5日淨額",
        "source": "chips",
        "unit": "張",
        "description": "自營商買賣超合計（近 5 個交易日）",
    },
    "inst_net_5d": {
        "label": "三大法人5日淨額",
        "source": "chips",
        "unit": "張",
        "description": "外資＋投信＋自營商買賣超合計（近 5 個交易日）",
    },
}

OPS: frozenset[str] = frozenset({"<", "<=", ">", ">=", "==", "between"})

_TOP_KEYS = ("all", "any")


def _suggest_field(field: str) -> str:
    """未知欄位的建議文字：相近候選（子字串比對）或全目錄提示。"""
    lowered = field.lower()
    close_candidates = sorted(f for f in FIELD_CATALOG if lowered in f or f in lowered)
    if close_candidates:
        return f"欄位「{field}」不存在；相近欄位：{', '.join(close_candidates)}"
    return f"欄位「{field}」不存在；可用欄位：{', '.join(sorted(FIELD_CATALOG))}"


def validate_condition_filter(filter_json: dict[str, Any]) -> dict[str, Any]:
    """驗證一層 ``all``／``any`` 条件並回傳 normalized copy。

    Raises:
        ValueError: 頂層非恰好一個 ``all``／``any``、列表空、cond 缺
            field/op/threshold、field 不在 catalog、op 不在 OPS、
            threshold 型別不符（between→[lo, hi] 且 lo≤hi，其餘→number）、
            或出现更深巢狀。訊息為中文，未知欄位含建議。
    """
    if not isinstance(filter_json, dict):
        raise ValueError(f"條件必須是物件（all/any），收到 {type(filter_json).__name__}")
    present = [key for key in _TOP_KEYS if key in filter_json]
    if len(present) != 1:
        raise ValueError(
            f"條件頂層必須恰好包含 'all' 或 'any' 之一（收到：{sorted(filter_json)}）"
        )
    group = present[0]
    conditions = filter_json[group]
    if not isinstance(conditions, list) or not conditions:
        raise ValueError(f"'{group}' 必須是非空陣列")

    normalized_conditions: list[dict[str, Any]] = []
    for index, cond in enumerate(conditions):
        normalized_conditions.append(_validate_cond(cond, group, index))
    return {group: normalized_conditions}


def _validate_cond(cond: Any, group: str, index: int) -> dict[str, Any]:
    where = f"'{group}'[{index}]"
    if not isinstance(cond, dict):
        raise ValueError(f"{where} 必須是物件（field/op/threshold）")
    extra = [key for key in cond if key not in ("field", "op", "threshold")]
    if extra:
        raise ValueError(f"{where} 含不允許的鍵 {extra}（僅支援 field/op/threshold；不支援巢狀條件）")
    for required in ("field", "op", "threshold"):
        if required not in cond:
            raise ValueError(f"{where} 缺少必填鍵 '{required}'")

    field = cond["field"]
    if not isinstance(field, str) or field not in FIELD_CATALOG:
        raise ValueError(f"{where} {_suggest_field(str(field))}")
    op = cond["op"]
    if op not in OPS:
        raise ValueError(f"{where} op「{op}」不合法；僅支援 {sorted(OPS)}")

    threshold = cond["threshold"]
    if op == "between":
        if (
            not isinstance(threshold, (list, tuple))
            or len(threshold) != 2
            or not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in threshold)
        ):
            raise ValueError(f"{where} between 的 threshold 必須是 [lo, hi] 兩個數字")
        lo, hi = threshold
        if lo > hi:
            raise ValueError(f"{where} between 區間反向（lo={lo} > hi={hi}）")
        normalized_threshold: Any = [lo, hi]
    else:
        if not isinstance(threshold, (int, float)) or isinstance(threshold, bool):
            raise ValueError(f"{where} threshold 必須是數字（收到 {threshold!r}）")
        normalized_threshold = threshold

    return {"field": field, "op": op, "threshold": normalized_threshold}


def evaluate_condition(cond: dict[str, Any], values: dict[str, Any]) -> bool:
    """單一条件評測：欄位值 ``None``（無資料）或不存在的欄位→False。

    ``between`` 含边界；其餘五 op 為精確比對（``<=``／``>=`` 不妥協）。
    """
    value = values.get(cond["field"])
    if value is None:
        return False
    op = cond["op"]
    threshold = cond["threshold"]
    if op == "<":
        return bool(value < threshold)
    if op == "<=":
        return bool(value <= threshold)
    if op == ">":
        return bool(value > threshold)
    if op == ">=":
        return bool(value >= threshold)
    if op == "==":
        return bool(value == threshold)
    if op == "between":
        lo, hi = threshold
        return bool(lo <= value <= hi)
    raise ValueError(f"未知 op：{op}")  # pragma: no cover — OPS 封閉列舉


def matches_filter(filter_json: dict[str, Any], values: dict[str, Any]) -> bool:
    """整組条件評測：``all``→全部命中、``any``→至少一個命中。"""
    normalized = validate_condition_filter(filter_json)
    group, conditions = next(iter(normalized.items()))
    results = (evaluate_condition(cond, values) for cond in conditions)
    return all(results) if group == "all" else any(results)
