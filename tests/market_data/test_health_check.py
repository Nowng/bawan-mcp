"""Pure-scoring tests for ``bawan.market_data.services.health_check`` (P2 Task 2).

No client, no network: ``score_company_health`` eats an already-parsed facts dict
(criterion id → float | None) and must expose every criterion row (no black box),
renormalize missing dimensions, and grade by the fixed bands A≥80/B70-79/C60-69/D<60.
"""

import math

from bawan.market_data.services.health_check import (
    DIMENSIONS,
    grade,
    score_company_health,
)

ALL_PASS = {
    # 獲利能力 30
    "gross_margin_level": 40.0,       # ≥33 → pass
    "gross_margin_trend": 2.0,        # ≥0 → pass
    "net_margin_level": 15.0,         # ≥10 → pass
    "ocf_to_net_income": 1.2,         # ≥1.0 → pass
    # 成長性 20
    "revenue_yoy": 20.0,              # ≥15 → pass
    "profit_yoy": 18.0,               # ≥15 → pass
    # 財務結構 20
    "debt_ratio": 40.0,               # ≤55 → pass
    "current_ratio": 200.0,           # ≥150 → pass
    "interest_coverage": 10.0,        # ≥5 → pass
    # 配息政策 15
    "dividend_stability": 5,          # ≥4 → pass
    "payout_ratio": 80.0,             # ≥70 → pass
    # 公司治理 15
    "director_shareholding_change": 0.5,   # ≥0 → pass
    "independent_director_ratio": 0.5,     # ≥2/5 → pass
}

ALL_FAIL = {
    "gross_margin_level": 10.0,
    "gross_margin_trend": -5.0,
    "net_margin_level": 1.0,
    "ocf_to_net_income": 0.3,
    "revenue_yoy": 1.0,
    "profit_yoy": -3.0,
    "debt_ratio": 90.0,
    "current_ratio": 50.0,
    "interest_coverage": 0.5,
    "dividend_stability": 0,
    "payout_ratio": 10.0,
    "director_shareholding_change": -3.0,
    "independent_director_ratio": 0.1,
}


def _dim(result, dim_id):
    return next(d for d in result["dimensions"] if d["id"] == dim_id)


def _crit(result, dim_id, crit_id):
    dim = _dim(result, dim_id)
    return next(c for c in dim["criteria"] if c["id"] == crit_id)


class TestGrading:
    def test_all_pass_total_100_grade_a(self):
        result = score_company_health(dict(ALL_PASS))
        assert result["total_score"] == pytest_approx(100.0)
        assert result["grade"] == "A"

    def test_all_fail_total_0_grade_d(self):
        result = score_company_health(dict(ALL_FAIL))
        assert result["total_score"] == pytest_approx(0.0)
        assert result["grade"] == "D"

    def test_grade_boundaries(self):
        assert grade(80.0) == "A"
        assert grade(79.99) == "B"
        assert grade(70.0) == "B"
        assert grade(69.99) == "C"
        assert grade(60.0) == "C"
        assert grade(59.99) == "D"


class TestCriteriaRows:
    def test_every_criterion_row_present(self):
        facts = dict(ALL_PASS)
        facts["interest_coverage"] = None  # 拿不到 → insufficient_data，但列必須在
        result = score_company_health(facts)
        crit = _crit(result, "financial_structure", "interest_coverage")
        assert crit["status"] == "insufficient_data"
        assert crit["value"] is None

    def test_row_fields_traceable(self):
        result = score_company_health(dict(ALL_PASS))
        crit = _crit(result, "profitability", "gross_margin_level")
        assert crit["value"] == 40.0
        assert crit["threshold"]  # 文字阈值说明，非空
        assert crit["status"] == "pass"
        assert crit["score"] == 1

    def test_partial_scores_half(self):
        facts = dict(ALL_PASS)
        facts["gross_margin_level"] = 25.0  # 20–33 → partial
        result = score_company_health(facts)
        assert _crit(result, "profitability", "gross_margin_level")["status"] == "partial"
        assert _crit(result, "profitability", "gross_margin_level")["score"] == 0.5


class TestRenormalization:
    def test_missing_dimension_dropped_and_renormalized(self):
        facts = dict(ALL_FAIL)
        for key in ("debt_ratio", "current_ratio", "interest_coverage"):
            facts[key] = None  # 財務結構全缺 → 維度剔除（權重 20 消失）
        result = score_company_health(facts)
        # 手算：獲利0 + 成長0 + 配息0 + 治理0 → 0/80 → 0 分 D
        assert _dim(result, "financial_structure")["score"] is None
        assert result["total_score"] == pytest_approx(0.0)
        # 可用維度權重和 80
        active = sum(d["weight"] for d in result["dimensions"] if d["score"] is not None)
        assert active == 80

    def test_renormalized_mid_score_hand_computed(self):
        facts = dict(ALL_PASS)
        # 獲利：3/4 準則缺料 → 維度分數只剩 ocf pass → 1.0 → 30
        for key in ("gross_margin_level", "gross_margin_trend", "net_margin_level"):
            facts[key] = None
        # 成長：revenue 缺料、profit fail(2<5) → 維度分數 0 → 0
        facts["revenue_yoy"] = None
        facts["profit_yoy"] = 2.0
        # 財務結構全 pass → 20；配息：stability 缺料、payout partial(50) → 0.5 → 7.5；治理全 pass → 15
        facts["dividend_stability"] = None
        facts["payout_ratio"] = 50.0
        # 手算：(30 + 0 + 20 + 7.5 + 15) / 100 * 100 = 72.5 → B
        result = score_company_health(facts)
        assert result["total_score"] == pytest_approx(72.5)
        assert result["grade"] == "B"

    def test_all_insufficient_no_score(self):
        facts = dict.fromkeys(ALL_PASS)
        result = score_company_health(facts)
        assert result["total_score"] is None
        assert result["grade"] is None
        # 維度仍全部列出（無黑箱）
        assert len(result["dimensions"]) == len(DIMENSIONS)


class TestDimensionStructure:
    def test_five_dimensions_with_plan_weights(self):
        result = score_company_health(dict(ALL_PASS))
        weights = {d["id"]: d["weight"] for d in result["dimensions"]}
        assert weights == {
            "profitability": 30,
            "growth": 20,
            "financial_structure": 20,
            "dividend_policy": 15,
            "corporate_governance": 15,
        }

    def test_criterion_count_is_thirteen(self):
        result = score_company_health(dict(ALL_PASS))
        assert sum(len(d["criteria"]) for d in result["dimensions"]) == 13


def pytest_approx(expected, tol=1e-9):
    class _Approx:
        def __eq__(self, other):
            return other is not None and math.isclose(other, expected, abs_tol=tol)

    return _Approx()
