---
id: bawan.portfolio.data
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Portfolio Data
sources:
  - path: bawan-mcp/bawan/portfolio/data.py
    startLine: 297
    endLine: 303
    digest: sha256:ac43968e28bc21e099e81b33a8a8467ef485629dd06fcdd3a4876e611c8c7bc8
    certainty: static
  - path: bawan-mcp/bawan/portfolio/data.py
    startLine: 283
    endLine: 294
    digest: sha256:26f7dd8f14bbc991f1c0ffde5afa5e431ff14ee2a8216365a0d57a60f0c26f84
    certainty: static
  - path: bawan-mcp/bawan/portfolio/data.py
    startLine: 165
    endLine: 196
    digest: sha256:4a0c68a7095192eafa99293a9b46eb847d7a76a34abb9a943117dc4fa1de4e60
    certainty: static
  - path: bawan-mcp/bawan/portfolio/data.py
    startLine: 199
    endLine: 208
    digest: sha256:81b8c4902aa08b0f04ec73415356dede7cbf2916c7d874a89620259cb30f8d98
    certainty: static
  - path: bawan-mcp/bawan/portfolio/data.py
    startLine: 254
    endLine: 261
    digest: sha256:963ba841e680d056c8b4bd409c7aae870a74cbbd829db06a081c86f49ee97c1f
    certainty: static
  - path: bawan-mcp/bawan/portfolio/data.py
    startLine: 264
    endLine: 280
    digest: sha256:629361c541b3746058c33e5c52ceab3fe34d7d99ea169a2607cace3ba920ee88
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

WHEN positions are cleared, THE PERSISTENCE LAYER SHALL delete every position in the portfolio and return the number of rows removed; WHEN a position is deleted, THE PERSISTENCE LAYER SHALL remove the row for that ticker within the portfolio and return whether a row was actually removed; WHEN a portfolio is requested for a (user_id, name) pair, THE PERSISTENCE LAYER SHALL return the existing row id or create it idempotently — dialect-native ON CONFLICT DO NOTHING on SQLite and PostgreSQL, a nested transaction with an IntegrityError re-check elsewhere — so repeat calls never create duplicates even under a concurrent first-create race, and raise RuntimeError if the row still cannot be found or created afterwards; WHEN a portfolio must be locked before position reads, THE PERSISTENCE LAYER SHALL get-or-create the portfolio row and lock it with SELECT ... FOR UPDATE until commit or rollback; PostgreSQL serializes position mutations with this row lock, while SQLite ignores FOR UPDATE and relies on sqlite_immediate sessions instead; WHEN positions are read for a portfolio, THE PERSISTENCE LAYER SHALL return every position belonging to that portfolio id, ordered by ticker, reconstructed as PositionPayload values; WHEN a position is upserted, THE PERSISTENCE LAYER SHALL insert it if the ticker does not yet exist in the portfolio, or update the existing row in place if it does, so the same (portfolio, ticker) pair never produces duplicate rows.

Derives from maverick.portfolio.data.clear-positions, maverick.portfolio.data.delete-position, maverick.portfolio.data.get-or-create-portfolio, maverick.portfolio.data.lock-portfolio, maverick.portfolio.data.read-positions, maverick.portfolio.data.upsert-position