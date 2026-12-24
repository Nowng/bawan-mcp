"""財報字串→數字 解析純函式（P2 Task 2）。

MOPS 財報工具層的數值欄位是字串：千分位逗號、括號負數、
「-」「保留」「未分類」「適用－所有公司＃」等占位文字。本模組把它們
parse 成 ``float``（parse 不了→ ``None``，由上層標 insufficient_data）。
"""

from __future__ import annotations

import re

_PLACEHOLDERS = frozenset({"-", "保留", "未分類"})
_UNIT_SUFFIX = re.compile(r"(元|千元|億元|億|萬元|萬|%)+$")


def to_float(value: object) -> float | None:
    """把 MOPS 財報字串 parse 成 float；無法解析→ ``None``。

    - ``None`` / 空字串 / 占位文字（「-」「保留」「未分類」「適用…」）→ ``None``
    - 千分位逗號移除；括號負數 ``(1,234)`` → ``-1234.0``
    - 尾端單位（元/千元/億元/億/萬元/萬/%）剝離
    - 非數字垃圾（``abc``、``1.2.3``）→ ``None``
    """
    if value is None:
        return None
    if isinstance(value, bool):  # bool 是 int 子類，明確放行成數字
        return float(value)
    if isinstance(value, (int, float)):
        return float(value)

    s = str(value).strip()
    if not s or s in _PLACEHOLDERS or s.startswith("適用"):
        return None

    s = s.replace(",", "")
    negative = False
    if s.startswith("(") and s.endswith(")"):
        negative = True
        s = s[1:-1]
    s = _UNIT_SUFFIX.sub("", s.strip())

    try:
        result = float(s)
    except ValueError:
        return None
    return -result if negative else result
