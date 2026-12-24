"""Tests for bawan.screening.custom_catalog（P2 roadmap Task 5，純函式）。"""

import pytest

from bawan.screening.custom_catalog import (
    FIELD_CATALOG,
    OPS,
    evaluate_condition,
    matches_filter,
    validate_condition_filter,
)

TECHNICAL_FIELDS = [
    "close",
    "sma_5",
    "sma_10",
    "sma_20",
    "sma_60",
    "rsi_14",
    "macd",
    "macd_hist",
    "atr_14",
    "volume",
    "volume_ratio_5d",
    "mom_20d",
    "mom_60d",
]
VALUATION_FIELDS = ["per", "pbr", "dividend_yield"]
CHIPS_FIELDS = ["foreign_net_5d", "trust_net_5d", "dealer_net_5d", "inst_net_5d"]


# -- catalog 完整性 ------------------------------------------------------------


def test_catalog_has_all_20_fields():
    assert set(FIELD_CATALOG) == set(TECHNICAL_FIELDS + VALUATION_FIELDS + CHIPS_FIELDS)
    assert len(FIELD_CATALOG) == 20


def test_catalog_field_entries_have_four_valid_keys():
    for field, meta in FIELD_CATALOG.items():
        assert set(meta) == {"label", "source", "unit", "description"}, field
        assert meta["source"] in ("technical", "valuation", "chips"), field
        assert isinstance(meta["label"], str) and meta["label"], field
        assert isinstance(meta["description"], str) and meta["description"], field


def test_catalog_source_grouping():
    for field in TECHNICAL_FIELDS:
        assert FIELD_CATALOG[field]["source"] == "technical", field
    for field in VALUATION_FIELDS:
        assert FIELD_CATALOG[field]["source"] == "valuation", field
    for field in CHIPS_FIELDS:
        assert FIELD_CATALOG[field]["source"] == "chips", field


# -- OPS -----------------------------------------------------------------------


def test_ops_exact_six_members():
    assert OPS == frozenset({"<", "<=", ">", ">=", "==", "between"})


# -- validate_condition_filter -------------------------------------------------


def test_validate_accepts_all_and_any():
    normalized = validate_condition_filter(
        {"all": [{"field": "close", "op": ">", "threshold": 10}]}
    )
    assert normalized == {"all": [{"field": "close", "op": ">", "threshold": 10}]}
    normalized_any = validate_condition_filter(
        {"any": [{"field": "rsi_14", "op": "between", "threshold": [30, 70]}]}
    )
    assert normalized_any["any"][0]["threshold"] == [30, 70]


def test_validate_rejects_empty_all_and_any():
    with pytest.raises(ValueError):
        validate_condition_filter({"all": []})
    with pytest.raises(ValueError):
        validate_condition_filter({"any": []})


def test_validate_rejects_both_keys_and_neither():
    with pytest.raises(ValueError):
        validate_condition_filter(
            {
                "all": [{"field": "close", "op": ">", "threshold": 1}],
                "any": [{"field": "close", "op": ">", "threshold": 2}],
            }
        )
    with pytest.raises(ValueError):
        validate_condition_filter({})


def test_validate_unknown_field_message_suggests_close_fields():
    with pytest.raises(ValueError) as exc_info:
        validate_condition_filter(
            {"all": [{"field": "close_ratio", "op": ">", "threshold": 1}]}
        )
    message = str(exc_info.value)
    assert "close_ratio" in message
    # 建議欄位：含相近候選（close）或至少列出可用欄位提示
    assert "close" in message


def test_validate_unknown_field_rejects_typo_suggestion():
    with pytest.raises(ValueError) as exc_info:
        validate_condition_filter(
            {"all": [{"field": "rsi14", "op": ">", "threshold": 1}]}
        )
    assert "rsi14" in str(exc_info.value)


def test_validate_rejects_unknown_op():
    with pytest.raises(ValueError):
        validate_condition_filter({"all": [{"field": "close", "op": "!=", "threshold": 1}]})


def test_validate_op_case_not_compromised():
    # `<=` 精确比对；`=<` 与 `LT` 都不是合法 op
    with pytest.raises(ValueError):
        validate_condition_filter({"all": [{"field": "close", "op": "=<", "threshold": 1}]})
    with pytest.raises(ValueError):
        validate_condition_filter({"all": [{"field": "close", "op": "LT", "threshold": 1}]})


def test_validate_between_rejects_reversed_range():
    with pytest.raises(ValueError):
        validate_condition_filter(
            {"all": [{"field": "close", "op": "between", "threshold": [70, 30]}]}
        )


def test_validate_between_requires_two_numbers():
    with pytest.raises(ValueError):
        validate_condition_filter(
            {"all": [{"field": "close", "op": "between", "threshold": [30]}]}
        )
    with pytest.raises(ValueError):
        validate_condition_filter(
            {"all": [{"field": "close", "op": "between", "threshold": 30}]}
        )


def test_validate_non_between_threshold_must_be_number():
    with pytest.raises(ValueError):
        validate_condition_filter({"all": [{"field": "close", "op": ">", "threshold": "10"}]})
    with pytest.raises(ValueError):
        validate_condition_filter({"all": [{"field": "close", "op": ">", "threshold": None}]})


def test_validate_rejects_missing_cond_keys():
    for cond in (
        {"op": ">", "threshold": 1},
        {"field": "close", "threshold": 1},
        {"field": "close", "op": ">"},
    ):
        with pytest.raises(ValueError):
            validate_condition_filter({"all": [cond]})


def test_validate_rejects_deeper_nesting():
    with pytest.raises(ValueError):
        validate_condition_filter(
            {
                "all": [
                    {
                        "all": [{"field": "close", "op": ">", "threshold": 1}],
                        "field": "close",
                        "op": ">",
                        "threshold": 2,
                    }
                ]
            }
        )
    with pytest.raises(ValueError):
        validate_condition_filter(
            {"all": [{"field": {"nested": "close"}, "op": ">", "threshold": 1}]}
        )


def test_validate_returns_normalized_copy_not_alias():
    original = {"all": [{"field": "close", "op": ">", "threshold": 10}]}
    normalized = validate_condition_filter(original)
    assert normalized == original
    assert normalized is not original
    normalized["all"][0]["threshold"] = 99
    assert original["all"][0]["threshold"] == 10


# -- evaluate_condition --------------------------------------------------------


VALUES = {
    "close": 105.0,
    "rsi_14": 50.0,
    "volume": 20000.0,
    "per": None,
    "foreign_net_5d": -300.0,
}


@pytest.mark.parametrize(
    ("op", "threshold", "expected"),
    [
        ("<", 110.0, True),
        ("<", 100.0, False),
        ("<=", 105.0, True),
        ("<=", 104.9, False),
        (">", 100.0, True),
        (">", 105.0, False),
        (">=", 105.0, True),
        (">=", 106.0, False),
        ("==", 105.0, True),
        ("==", 105.5, False),
        ("between", [100.0, 105.0], True),  # 含边界（hi）
        ("between", [105.0, 110.0], True),  # 含边界（lo）
        ("between", [106.0, 110.0], False),
        ("between", [90.0, 104.9], False),
    ],
)
def test_evaluate_ops(op, threshold, expected):
    cond = {"field": "close", "op": op, "threshold": threshold}
    assert evaluate_condition(cond, VALUES) is expected


def test_evaluate_none_field_is_false():
    for op, threshold in (("<", 1e9), (">", -1e9), ("==", None), ("between", [0, 1e9])):
        cond = {"field": "per", "op": op, "threshold": threshold}
        assert evaluate_condition(cond, VALUES) is False


def test_evaluate_missing_field_is_false():
    cond = {"field": "not_in_values", "op": ">", "threshold": 0}
    assert evaluate_condition(cond, VALUES) is False


# -- matches_filter -------------------------------------------------------------


def test_matches_all_requires_every_cond():
    flt = {
        "all": [
            {"field": "close", "op": ">", "threshold": 100},
            {"field": "rsi_14", "op": "<", "threshold": 60},
        ]
    }
    assert matches_filter(flt, VALUES) is True
    flt_bad = {
        "all": [
            {"field": "close", "op": ">", "threshold": 100},
            {"field": "rsi_14", "op": "<", "threshold": 40},
        ]
    }
    assert matches_filter(flt_bad, VALUES) is False


def test_matches_any_requires_one():
    flt = {
        "any": [
            {"field": "close", "op": ">", "threshold": 1000},
            {"field": "foreign_net_5d", "op": "<", "threshold": 0},
        ]
    }
    assert matches_filter(flt, VALUES) is True
    flt_none = {
        "any": [
            {"field": "close", "op": ">", "threshold": 1000},
            {"field": "per", "op": ">", "threshold": 0},  # None 欄位→False
        ]
    }
    assert matches_filter(flt_none, VALUES) is False
