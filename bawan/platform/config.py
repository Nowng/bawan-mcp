"""Environment-variable helpers ported verbatim from maverick-mcp (bawan.technical.config node dependency, P2d R4)."""

# P2d port: verbatim from maverick-mcp/maverick/platform/config.py:11-42 (spec node bawan.technical.config dependency; helpers only per R4).
# Import adaptations per bawan/p2d-porting-contract.md §1; all other lines identical.

import os


def _clean_env(name: str, default: str | None = None) -> str | None:
    """Read an env var and strip an inline '# comment' suffix and whitespace."""
    raw = os.getenv(name)
    if raw is None:
        return default
    value = raw.split("#", 1)[0].strip()
    return value if value else default


def _env_int(name: str, default: int) -> int:
    """Read an int env var, falling back to ``default`` when unset."""
    value = _clean_env(name)
    return int(value) if value is not None else default


def _env_float(name: str, default: float) -> float:
    """Read a float env var, falling back to ``default`` when unset."""
    value = _clean_env(name)
    return float(value) if value is not None else default
