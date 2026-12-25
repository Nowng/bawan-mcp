---
id: bawan.portfolio.ledger
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Position Ledger
sources:
  - path: bawan-mcp/bawan/portfolio/ledger.py
    startLine: 71
    endLine: 137
    digest: sha256:87781bfde178845ed8712a9d37208aeb30910067f3848d9a9502b376473fbb45
    certainty: static
  - path: bawan-mcp/bawan/portfolio/ledger.py
    startLine: 215
    endLine: 246
    digest: sha256:bd2d8da994b8d8ef4b2ce17aad32baad0be12f3f97bedce0ae3f94020403996c
    certainty: static
  - path: bawan-mcp/bawan/portfolio/ledger.py
    startLine: 249
    endLine: 316
    digest: sha256:7edb968c826451aa34873f47ba277df5e39fb7c5468db9241f961a4a87596898
    certainty: static
  - path: bawan-mcp/bawan/portfolio/ledger.py
    startLine: 194
    endLine: 212
    digest: sha256:54edf33c043fb2fca02bfc476550f21dbd480347a2a952e3254d93d6543df620
    certainty: static
  - path: bawan-mcp/bawan/portfolio/ledger.py
    startLine: 140
    endLine: 186
    digest: sha256:df92203d25e0c142fc07043a67530b75a0571374612bf8dde008cdfcedcb408e
    certainty: static
  - path: bawan-mcp/bawan/portfolio/ledger.py
    startLine: 57
    endLine: 68
    digest: sha256:983b0e7c4b7192f8077d35b704b8d3b6ba451b3cfbfe7c84bd55f741cbee320d
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
---

WHEN shares are added to an existing position or a new one is created, THE POSITION LEDGER SHALL compute the new average cost as (stored total cost + shares * price) / new total shares, round shares and costs to the storage scales, reject non-positive shares or prices and results rounding to zero, uppercase the ticker, keep the earlier purchase date on merge, and ignore notes for existing positions; WHEN aggregate metrics are requested, THE POSITION LEDGER SHALL total invested cost, value, P&L, P&L percent, and position count across all positions, valuing any ticker missing from the price map at its own average cost basis so unpriced positions contribute zero P&L rather than being dropped; WHEN a portfolio snapshot is built, THE POSITION LEDGER SHALL return priced positions, aggregate metrics, and sector exposure fractions (rounded to 4 places), leaving per-position price fields empty for failed quotes while metrics and sector exposure fall back to average cost basis, and bucketing unclassified positions under 'Unknown'; WHEN a position is valued at a current price, THE POSITION LEDGER SHALL return (current value, unrealized P&L, unrealized P&L percent), each quantized to 0.01 with ROUND_HALF_UP, and report a 0.00 percent instead of dividing by zero when total cost is zero; WHEN shares are sold from a position, THE POSITION LEDGER SHALL round the sale amount to the share scale before subtracting, keep the average cost basis unchanged on partial sales with total cost = remaining shares * basis, and fully close the position (returning None plus a RemoveResult reporting the actually-held shares as removed) when shares is None or the remainder rounds to zero; IF a purchase's rounded total cost, share count, or average cost basis is zero or negative, THEN THE POSITION LEDGER SHALL raise a 'Position too small' ValueError, since PositionPayload requires all three to be positive.

Derives from maverick.maverick.portfolio.ledger.add-shares, maverick.maverick.portfolio.ledger.portfolio-metrics, maverick.maverick.portfolio.ledger.portfolio-snapshot-values, maverick.maverick.portfolio.ledger.position-value, maverick.maverick.portfolio.ledger.remove-shares, maverick.maverick.portfolio.ledger.require-storable