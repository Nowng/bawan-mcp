"""Data formatting utilities: list responses with standard header + pagination,
and row capping for sources without server-side paging.

The display constants live in ``pagination.py`` (single source) and are imported
here, so this module owns no string constants of its own.

Provenance: ported from TWSEMCPServer ``utils/formatters.py``. See spec
``bawan.platform.formatters``.
"""

from typing import Any, Callable, List, Sequence

from .pagination import (
    DEFAULT_DISPLAY_LIMIT,
    MSG_NO_MATCHING_DATA,
    MSG_TOTAL_RECORDS,
    Page,
)


def format_properties_with_values_multiline(data: dict) -> str:
    """Format dictionary properties as a multiline ``key: value`` string."""
    if not data:
        return ""
    return "\n".join(f"{key}: {value}" for key, value in data.items())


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


def cap_rows(rows: List[Any], limit: int, hint: str = "請縮小查詢範圍") -> tuple[List[Any], str]:
    """Cap ``rows`` at ``limit`` and return the kept rows plus a header note.

    For row-oriented (list-of-list) sources that have no server-side paging. The
    note is empty when nothing was dropped, so callers can append it unconditionally.
    """
    if len(rows) <= limit:
        return rows, ""
    return rows[:limit], f"，僅顯示前 {limit} 筆（{hint}）"