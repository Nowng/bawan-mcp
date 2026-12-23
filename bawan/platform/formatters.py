"""Data formatting utilities: list responses with standard header + pagination,
and row capping for sources without server-side paging.

The display constants live in ``pagination.py`` (single source) and are imported
here, so this module owns no string constants of its own.

Provenance: ported from TWSEMCPServer ``utils/formatters.py``. See spec
``bawan.platform.formatters``.
"""

from collections.abc import Callable, Sequence
from decimal import Decimal
from typing import Any

from .pagination import (
    DEFAULT_DISPLAY_LIMIT,
    MSG_NO_MATCHING_DATA,
    MSG_TOTAL_RECORDS,
    Page,
)
from .types import DataFormatter, TWSEDataItem


def format_properties_with_values_multiline(data: dict) -> str:
    """Format dictionary properties as a multiline ``key: value`` string."""
    if not data:
        return ""
    return "\n".join(f"{key}: {value}" for key, value in data.items())


def format_multiple_records(records: list[TWSEDataItem], separator: str = "-" * 30) -> str:
    """Format multiple records as a single string with separators.

    Ported from TWSEMCPServer ``utils/formatters.py`` (A3). Each dict record is
    rendered via :func:`format_properties_with_values_multiline` and followed by
    ``separator``; non-dict records are skipped. Empty list → empty string.
    """
    if not records:
        return ""
    formatted_items: list[str] = []
    for record in records:
        if isinstance(record, dict):
            formatted_items.append(format_properties_with_values_multiline(record))
            formatted_items.append(separator)
    return "\n".join(formatted_items)


def is_empty_or_na(value: str | None) -> bool:
    """True when ``value`` is a placeholder: "0", "0.000", "N/A", "" or None."""
    return value in ["0.000", "0", "N/A", "", None]


def has_meaningful_data(item: TWSEDataItem, fields: str | Sequence[str]) -> bool:
    """True when any of ``fields`` (a field name or sequence of names) holds
    meaningful data (not empty/N/A)."""
    if isinstance(fields, str):
        fields = [fields]
    return any(not is_empty_or_na(item.get(field)) for field in fields)


def filter_meaningful_fields(
    item: TWSEDataItem, exclude_fields: Sequence[str] | None = None
) -> TWSEDataItem:
    """Return a copy of ``item`` without empty/N/A values and without ``exclude_fields``."""
    exclude = set(exclude_fields or [])
    return {
        field: value
        for field, value in item.items()
        if field not in exclude and not is_empty_or_na(value)
    }


def format_meaningful_fields_only(
    item: TWSEDataItem, exclude_fields: Sequence[str] | None = None
) -> str:
    """Format only the meaningful (non-empty, non-N/A, non-excluded) fields."""
    return format_properties_with_values_multiline(filter_meaningful_fields(item, exclude_fields))


def format_list_response(
    data: Sequence[Any],
    data_type: str,
    formatter: Callable[[Any], str] | None = None,
    limit: int = DEFAULT_DISPLAY_LIMIT,
    offset: int = 0,
) -> str:
    """Format a list of records with the standard header and pagination.

    Returns ``MSG_NO_MATCHING_DATA`` when there is nothing to show, the
    out-of-range reply when ``offset`` is past the last record, else the header
    (with the 第 a–b 筆 span when the page is not everything), the rendered rows,
    and the "… 還有 N 筆" footer when more rows follow.
    """
    if not data:
        return MSG_NO_MATCHING_DATA.format(data_type=data_type)

    paged = Page(limit, offset).take(data)
    if paged.past_end:
        return paged.out_of_range(data_type)

    header = MSG_TOTAL_RECORDS.format(count=paged.total, data_type=data_type)
    if paged.span():
        header += f"（{paged.span()}）"
    result = header + "\n\n"

    if formatter is None:
        def default_formatter(item: Any) -> str:
            return f"- {format_properties_with_values_multiline(item)}\n"
        formatter = default_formatter

    result += "".join(formatter(item) for item in paged.rows)
    if paged.more():
        result += "\n" + paged.more()
    return result


def printed(value: Any, blank: str = "--") -> str:
    """Format a number with thousands separators, preserving the published decimal
    places (Decimal keeps its exact scale; int gets separators). None/"" → ``blank``.

    Ported from TWSEMCPServer ``utils/formatters.py`` (A3).
    """
    if value is None or value == "":
        return blank
    if isinstance(value, Decimal):
        _, _, exponent = value.as_tuple()
        decimals = -exponent if isinstance(exponent, int) and exponent < 0 else 0
        return f"{value:,.{decimals}f}"
    if isinstance(value, int):
        return f"{value:,}"
    return str(value)


def plain(value: Any, blank: str = "-") -> str:
    """Render a value as-is (no thousands separators), keeping every published
    decimal. None/"" → ``blank``. Ported from TWSEMCPServer (A3)."""
    if value is None or value == "":
        return blank
    if isinstance(value, Decimal):
        return f"{value:f}"
    return str(value)


def truncate(text: str, n: int = 100) -> str:
    """Return ``text``, appending '...' when longer than ``n`` chars."""
    return f"{text[:n]}..." if len(text) > n else text


def create_simple_list_formatter(
    name_field: str = "名稱",
    code_field: str = "代號",
    *extra_fields: str,
) -> DataFormatter:
    """Create a :data:`DataFormatter` for list items: ``- {name} ({code})`` plus any
    ``extra_fields`` as ``field value`` pairs. Missing fields render as "N/A".

    Ported from TWSEMCPServer ``utils/formatters.py`` (A3).
    """
    def formatter(item: TWSEDataItem) -> str:
        name = item.get(name_field, "N/A")
        code = item.get(code_field, "N/A")
        result = f"- {name} ({code})"
        if extra_fields:
            extras = [f"{field} {item.get(field, 'N/A')}" for field in extra_fields]
            result += ": " + ", ".join(extras)
        return result + "\n"

    return formatter


def cap_rows(rows: list[Any], limit: int, hint: str = "請縮小查詢範圍") -> tuple[list[Any], str]:
    """Cap ``rows`` at ``limit`` and return the kept rows plus a header note.

    For row-oriented (list-of-list) sources that have no server-side paging. The
    note is empty when nothing was dropped, so callers can append it unconditionally.
    """
    if len(rows) <= limit:
        return rows, ""
    return rows[:limit], f"，僅顯示前 {limit} 筆（{hint}）"
