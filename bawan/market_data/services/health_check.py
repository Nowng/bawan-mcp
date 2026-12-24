"""財報健檢純評分（P2 Task 2）。

五維度 13 準則（plan P2-T2 落地數值）：
- profitability 30：毛利率水準、毛利率趨勢（近四季 vs 前四季 pp）、淨利率、OCF/稅後淨利
- growth 20：營收 YoY、稅後淨利 YoY
- financial_structure 20：負債比率、流動比率、利息保障倍數
- dividend_policy 15：連續配息年數、配息率
- corporate_governance 15：董監持股變化 pp、獨董比率

每準則三態＋缺料（insufficient_data）；維度分＝可用準則平均；
維度全缺料→剔除權重重正規化。總分 0–100→A/B/C/D。
"""

from __future__ import annotations


def _band_ge(value: float, full: float, partial: float) -> str:
    """≥full→pass；≥partial→partial；否則 fail（用於「越大越好」準則）。"""
    if value >= full:
        return "pass"
    if value >= partial:
        return "partial"
    return "fail"


def _band_le(value: float, full: float, partial: float) -> str:
    """≤full→pass；≤partial→partial；否則 fail（用於「越小越好」準則）。"""
    if value <= full:
        return "pass"
    if value <= partial:
        return "partial"
    return "fail"


# (id, label, threshold, 判定函數(value)->status)
DIMENSIONS: list[dict] = [
    {
        "id": "profitability",
        "label": "獲利能力",
        "weight": 30,
        "criteria": [
            {
                "id": "gross_margin_level",
                "label": "毛利率水準",
                "threshold": "≥33 pass／20–33 partial／<20 fail（%）",
                "judge": lambda v: _band_ge(v, 33.0, 20.0),
            },
            {
                "id": "gross_margin_trend",
                "label": "毛利率趨勢（近四季 vs 前四季）",
                "threshold": "≥0 pass／−2–0 partial／<−2 fail（pp）",
                "judge": lambda v: _band_ge(v, 0.0, -2.0),
            },
            {
                "id": "net_margin_level",
                "label": "淨利率水準",
                "threshold": "≥10 pass／5–10 partial／<5 fail（%）",
                "judge": lambda v: _band_ge(v, 10.0, 5.0),
            },
            {
                "id": "ocf_to_net_income",
                "label": "OCF／稅後淨利",
                "threshold": "≥1.0 pass／0.7–1.0 partial／<0.7 fail",
                "judge": lambda v: _band_ge(v, 1.0, 0.7),
            },
        ],
    },
    {
        "id": "growth",
        "label": "成長性",
        "weight": 20,
        "criteria": [
            {
                "id": "revenue_yoy",
                "label": "營收 YoY",
                "threshold": "≥15 pass／5–15 partial／<5 fail（%）",
                "judge": lambda v: _band_ge(v, 15.0, 5.0),
            },
            {
                "id": "profit_yoy",
                "label": "稅後淨利 YoY",
                "threshold": "≥15 pass／5–15 partial／<5 fail（%）",
                "judge": lambda v: _band_ge(v, 15.0, 5.0),
            },
        ],
    },
    {
        "id": "financial_structure",
        "label": "財務結構",
        "weight": 20,
        "criteria": [
            {
                "id": "debt_ratio",
                "label": "負債比率",
                "threshold": "≤55 pass／55–70 partial／>70 fail（%）",
                "judge": lambda v: _band_le(v, 55.0, 70.0),
            },
            {
                "id": "current_ratio",
                "label": "流動比率",
                "threshold": "≥150 pass／100–150 partial／<100 fail（%）",
                "judge": lambda v: _band_ge(v, 150.0, 100.0),
            },
            {
                "id": "interest_coverage",
                "label": "利息保障倍數",
                "threshold": "≥5 pass／2–5 partial／<2 fail",
                "judge": lambda v: _band_ge(v, 5.0, 2.0),
            },
        ],
    },
    {
        "id": "dividend_policy",
        "label": "配息政策",
        "weight": 15,
        "criteria": [
            {
                "id": "dividend_stability",
                "label": "連續配息年數",
                "threshold": "≥4 pass／2–3 partial／≤1 fail（年）",
                "judge": lambda v: _band_ge(v, 4.0, 2.0),
            },
            {
                "id": "payout_ratio",
                "label": "配息率",
                "threshold": "≥70 pass／40–70 partial／<40 fail（%）",
                "judge": lambda v: _band_ge(v, 70.0, 40.0),
            },
        ],
    },
    {
        "id": "corporate_governance",
        "label": "公司治理",
        "weight": 15,
        "criteria": [
            {
                "id": "director_shareholding_change",
                "label": "董監持股變化",
                "threshold": "≥0 pass／−1–0 partial／<−1 fail（pp）",
                "judge": lambda v: _band_ge(v, 0.0, -1.0),
            },
            {
                "id": "independent_director_ratio",
                "label": "獨立董事比率",
                "threshold": "≥0.4 pass／0.333–0.4 partial／<0.333 fail",
                "judge": lambda v: _band_ge(v, 0.4, 1.0 / 3.0),
            },
        ],
    },
]

_GRADES = ((80.0, "A"), (70.0, "B"), (60.0, "C"))


def grade(total: float | None) -> str | None:
    """0–100→A/B/C/D；None（無可用準則）→None。"""
    if total is None:
        return None
    for bound, label in _GRADES:
        if total >= bound:
            return label
    return "D"


def score_company_health(facts: dict) -> dict:
    """五維度加權評分。``facts``：準則 id→float|None（None＝缺料）。

    回傳 {"total_score","grade","dimensions":[{id,label,weight,score,criteria:[…]}]}。
    每準則列含 id/label/value/threshold/status(pass|partial|fail|insufficient_data)/score(1|0.5|0|None)。
    維度全缺料→score None 且權重自總分母剔除；無任何可用維度→total/grade 均 None。
    """
    dimensions_out: list[dict] = []
    weighted_sum = 0.0
    active_weight = 0
    criterion_count = 0

    for dim in DIMENSIONS:
        criteria_out = []
        scores: list[float] = []
        for crit in dim["criteria"]:
            criterion_count += 1
            value = facts.get(crit["id"])
            if value is None:
                status, score = "insufficient_data", None
            else:
                status = crit["judge"](float(value))
                score = {"pass": 1.0, "partial": 0.5, "fail": 0.0}[status]
                scores.append(score)
            criteria_out.append(
                {
                    "id": crit["id"],
                    "label": crit["label"],
                    "value": value,
                    "threshold": crit["threshold"],
                    "status": status,
                    "score": score,
                }
            )
        dim_score = sum(scores) / len(scores) if scores else None
        if dim_score is not None:
            weighted_sum += dim_score * dim["weight"]
            active_weight += dim["weight"]
        dimensions_out.append(
            {
                "id": dim["id"],
                "label": dim["label"],
                "weight": dim["weight"],
                "score": dim_score,
                "criteria": criteria_out,
            }
        )

    total = round(weighted_sum / active_weight * 100, 2) if active_weight else None
    return {
        "total_score": total,
        "grade": grade(total),
        "dimensions": dimensions_out,
        "criterion_count": criterion_count,
    }
