# Module TWSEMCPServer/tools/tdcc

<a id="bawan.chips.shareholding-distribution"></a>
### bawan.chips.shareholding-distribution — Fetch shareholding distribution or weekly trend

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.shareholding-distribution.md
- citations:
- TWSEMCPServer/tools/tdcc/shareholding_distribution.py:165-180 (static) sha256:cc7828a55ac6cc9382b70d9f2d5a7a612f6d3ad127ae30f40f8f89d83e9b53eb

WHEN a caller queries a security's TDCC shareholding distribution (weeks=1 default, up to 13), THE BAWAN SERVER SHALL return the latest week's full 17-level table with people/shares/percent and big/small-holder summary, OR for weeks greater than 1 a newest-first weekly trend of 1000-張大戶, 400-張以上, and 10-張以下 holders with week-over-week changes; IF the security has no data it SHALL report that no distribution data was found.

Derives from twsemcp.tools.tdcc.shareholding-distribution.get-shareholding-distribution
