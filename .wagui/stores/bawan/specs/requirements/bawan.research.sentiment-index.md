---
id: bawan.research.sentiment-index
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: TW market sentiment index (self-built)
sources:
  - path: bawan/docs/contracts/sentiment-index.md
    startLine: 1
    endLine: 98
    digest: sha256:25bdda46d7281385aedc56868cdf127f08c45f4d8c1b90e01b454be788c13ec4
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
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: "P4c open decision #1  Resolution（2026-12-15，orchestrator，依 user
      台股專屬裁決方向）：bawan 尚無 H1 news provider（FinMind/Anue 未 port，属 P4e）→ news
      sentiment 成分依契約 I4 降級為 missing[]（不影響其余 4 個 bawan-owned 成分：TAIFEX
      P/C、融資融券、三大法人、當沖）。score_news_sentiment(text) 實作為純函數＋LLM seam
      注入（離線可測、确定性）。News corpus 接线待 P4e。无需新的人類裁決 — 契约 I4 已覆盖。"
---

WHEN a caller requests the TW market sentiment index for an as-of date, THE SENTIMENT SERVICE SHALL compute the composite index from bawan-owned ingredients only — the TAIFEX put/call ratio, margin/short balances, three-major-institutional net buying, and day-trade volume ratio — together with LLM news sentiment, scoring each ingredient by rolling percentile and Z-score; WHEN an ingredient's source has no data for that date, THE SENTIMENT SERVICE SHALL exclude it from the aggregate and list it under missing rather than failing the request.