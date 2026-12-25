---
id: bawan.market-data.company.esg.get-companies-with-anticompetitive-losses
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.9
title: Query companies with anticompetitive litigation losses
sources:
  - path: bawan-mcp/bawan/market_data/company/esg.py
    startLine: 71
    endLine: 91
    digest: sha256:df188d810525ca6f57b9edee13bbece74ccbe354cff27b83c650148965d3f308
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

WHEN the anticompetitive-litigation losses tool is called, THE ESG TOOLSET SHALL fetch the t187ap46_L_20 dataset, keep only companies with a meaningful monetary-loss amount (excluding zero and N/A), and return a rendered Chinese list of company name, code, loss in thousands of NTD, and report year — or a message stating that no company reported losses.