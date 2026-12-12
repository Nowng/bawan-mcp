"""Structured-output helpers for bawan tools.

Produce a JSON schema for a Pydantic result type and wrap a result in a
fastmcp ToolResult carrying both human-readable text and machine-readable
structured content.
"""

from functools import lru_cache
from typing import Any, Dict

from fastmcp.tools import ToolResult
from fastmcp.utilities.json_schema import compress_schema
from pydantic import TypeAdapter


@lru_cache(maxsize=None)
def _adapter(result_type: type) -> TypeAdapter:
    """Cache a Pydantic TypeAdapter per result type (schema/dump are costly)."""
    return TypeAdapter(result_type)


def output_schema(result_type: type) -> Dict[str, Any]:
    """Return the compressed JSON schema for *result_type* (titles pruned)."""
    return compress_schema(
        _adapter(result_type).json_schema(mode="serialization"),
        prune_titles=True,
    )


def structured_reply(text: str, result: Any) -> ToolResult:
    """Wrap *result* as a ToolResult with *text* content and structured payload."""
    return ToolResult(
        content=text,
        structured_content=_adapter(type(result)).dump_python(result, mode="json"),
    )