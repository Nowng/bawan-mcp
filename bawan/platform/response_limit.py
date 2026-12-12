"""The last-resort cap on a tool reply's size.

Tools limit their own rows (``limit`` / ``Page``), but most ``limit`` parameters
have no upper bound, so a large ``limit`` over a big list can return megabytes.
FastMCP's ResponseLimitingMiddleware keeps the leading text — cut at a UTF-8
boundary — and appends ``MSG_RESPONSE_TRUNCATED`` once the serialized result
exceeds ``max_size`` bytes.
"""

from typing import Iterable, Optional

from fastmcp.server.middleware.response_limiting import ResponseLimitingMiddleware

# 回應超過 server 的大小上限（max_size）時接在截斷處之後。截斷點落在位元組上，最後一行可能
# 只剩半個數字，所以先標出截斷位置；回應開頭的「共 N 筆」仍是截斷前的筆數。
MSG_RESPONSE_TRUNCATED = (
    "……\n\n⚠️ 回應超過 {max_size:,} 位元組上限，以上只是前段，最後一行可能不完整。"
    "請縮小查詢：用 limit／offset 分頁、指定代號或類別，或縮短日期區間。"
)


def response_limit(
    max_size: int, tools: Optional[Iterable[str]] = None
) -> ResponseLimitingMiddleware:
    """A ResponseLimitingMiddleware cutting replies of ``tools`` (default all)
    past ``max_size`` bytes."""
    return ResponseLimitingMiddleware(
        max_size=max_size,
        tools=None if tools is None else sorted(tools),
        truncation_suffix=MSG_RESPONSE_TRUNCATED.format(max_size=max_size),
    )