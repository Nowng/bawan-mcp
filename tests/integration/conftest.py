"""Integration tier for the bawan live-upstream gate (follow-up B, design §4).

Marker handling lives in the root tests/conftest.py (block_network exempts
integration-marked tests). The env-gated ``requires_finmind`` marker below is
contract §7.2 verbatim (IF-B4); live FinMind tests skip while
``FINMIND_API_TOKEN`` is unset (STOP rule 6 — skip and report, never fake a
token).
"""

import os

import pytest

# Porting contract §7.2 — verbatim.
requires_finmind = pytest.mark.skipif(
    not os.environ.get("FINMIND_API_TOKEN"),
    reason="FINMIND_API_TOKEN not set — skipping live FinMind drift test",
)
