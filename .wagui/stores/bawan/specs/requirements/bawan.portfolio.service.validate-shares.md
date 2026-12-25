---
id: bawan.portfolio.service.validate-shares
type: requirement
ears: unwanted
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Validate a position share quantity
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 137
    endLine: 141
    digest: sha256:51aa3f2a17aff935803f78a5c69daf5caeed59c6ed808e2598dae10d03d40655
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

IF the share quantity is not positive or exceeds the configured maximum, THEN THE PORTFOLIO SERVICE SHALL raise ValueError.