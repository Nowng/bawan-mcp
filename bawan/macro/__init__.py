"""bawan.macro — locally-synced TW macro & financial statistics (twei port).

Ported from the stock twei repo (MIT © 2026 Nowng): a local SQLite cache of 7 official
feeds — 央行 API (cbc/securities/bot)、國發會 (ndc)、內政部 (mol)、財政部關稅署 (customs)、
金管會證期局 (stocks, data.gov.tw) — plus 8 rule-based analytics over the cache.
Refresh with ``bawan_twei_sync``; DB location via env ``BAWAN_MACRO_DB``
(default ``<bawan-mcp root>/macro.db``; gitignored).

Division of labour vs ``bawan.market_data.macro``: that sub-domain wraps LIVE HTTP
APIs (NDC signal table, exchange rates); this domain reads the LOCAL cache — long and
rolling-window history, cross-source dashboards.

Tool modules register through :func:`register_tools` (re-exported from ``tools.py``).
"""

from .tools import register_tools

__all__ = ["register_tools"]