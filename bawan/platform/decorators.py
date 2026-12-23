"""Error-mapping decorator for bawan tools.

Maps exceptions raised inside a tool to fastmcp ToolError: InvalidArgument
passes through with its (already user-facing) message; any other exception is
wrapped with the generic query-failed message and logged.
"""

import logging
from collections.abc import Callable
from functools import wraps
from typing import ParamSpec, TypeVar

from fastmcp.exceptions import ToolError

from .errors import InvalidArgument

P = ParamSpec("P")
R = TypeVar("R")

logger = logging.getLogger(__name__)

MSG_QUERY_FAILED = "查詢失敗: {error}"


def handle_api_errors(
    use_code_param: bool = False,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Wrap a tool so its exceptions surface as fastmcp ToolError.

    InvalidArgument is re-raised as ToolError with its original message (no
    generic prefix). Any other exception becomes ToolError(MSG_QUERY_FAILED) and,
    when *use_code_param* is set, is logged with the offending ``code`` argument.
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            try:
                return func(*args, **kwargs)
            except ToolError:
                raise
            except InvalidArgument as e:
                raise ToolError(str(e)) from e
            except Exception as e:
                if use_code_param:
                    code = kwargs.get("code") or (args[0] if len(args) > 0 else None)
                    error_context = f" for code={code}" if code else ""
                    logger.error(
                        f"Error in {func.__name__}{error_context}: {e}", exc_info=True
                    )
                raise ToolError(MSG_QUERY_FAILED.format(error=str(e))) from e

        return wrapper

    return decorator
