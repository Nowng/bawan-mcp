---
id: bawan.derivatives.put-call-ratio
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch options put/call ratio history
sources:
  - path: bawan-mcp/bawan/derivatives/taifex/put_call_ratio.py
    startLine: 30
    endLine: 63
    digest: sha256:992da17978b78c28f6fbb9b32318ca2013a0171b131ff61584985dd213fe6636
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
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests the TAIFEX options put/call ratio (default the last 30 days, or any past range), THE BAWAN SERVER SHALL RETURN per trading day the volume PCR and open-interest PCR together with each side's put/call volume and OI; IF no dates are given it SHALL default to the trailing 30 days, IF the requested span exceeds 30 calendar days or the range is invalid it SHALL raise a ToolError, and IF no data exists for the window it SHALL report that no data was found.

Derives from twsemcp.tools.taifex.put-call-ratio.get-put-call-ratio