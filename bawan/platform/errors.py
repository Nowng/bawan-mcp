"""Shared exception types for the bawan platform layer.

No fastmcp import here — these are plain Python exceptions so they can be raised
from any layer (sources, adapters, tools) and mapped to tool errors only at the
decorator boundary (``bawan.platform.decorators``).

Provenance: ported from the TWSEMCPServer / maverick-mcp error taxonomies,
unified under bawan. See spec ``bawan.platform.errors`` (design decision).
"""

from requests.exceptions import ConnectionError as _RequestsConnectionError


class InvalidArgument(ValueError):
    """A bad caller argument (bad limit/offset/date/code/...)."""


class UpstreamFormatError(ValueError):
    """An upstream site returned a shape we do not recognize."""


class DeadlineExceeded(TimeoutError):
    """A time budget ran out before the result was produced."""


class UpstreamUnavailable(_RequestsConnectionError):
    """A site's circuit is open or the host could not be reached."""
