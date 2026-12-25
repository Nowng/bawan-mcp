---
id: bawan.macro.twei-merge.signal-governance-constraint
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: twei merge — 訊號治理：結構化證據＋旗標，非投資建議
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 30
    endLine: 345
    digest: sha256:81b4948e2edf43011dd8f4eaee75de36a7f62f073b4356a108d7b867c1d25365
    certainty: static
  - path: bawan-mcp/skills/bawan-macro-analysis.md
    startLine: 25
    endLine: 27
    digest: sha256:89339d9534b4da95f1fab6ee4987507d1150cfa2d5e0b055ca8a2dd09eefe081
    certainty: static
edges: []
review:
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan §2): governance constraint carried over
      verbatim from twei frozen spec."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-23
    by: sensei
    action: edit
    note: "needs-edit re-citation (owner decision A, 2026-12-23): dead source
      twei/specs/requirements/constraint.signal-governance.md:1-49 re-cited to
      the live governance statement in
      bawan-mcp/skills/bawan-macro-analysis.md:25-27 (structured evidence +
      signals flags, no buy/sell advice). Body kept as historical merge record."
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan §2): governance constraint carried over
      verbatim from twei frozen spec."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-23
    by: sensei
    action: edit
    note: "needs-edit re-citation (owner decision A, 2026-12-23): dead source
      twei/specs/requirements/constraint.signal-governance.md:1-49 re-cited to
      the live governance statement in
      bawan-mcp/skills/bawan-macro-analysis.md:25-27 (structured evidence +
      signals flags, no buy/sell advice). Body kept as historical merge record."
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

所有分析工具輸出 SHALL 為結構化證據＋signals 旗標（相位、信用、估值、情緒、全球環境旗標），SHALL NOT 輸出買賣建議（twei constraint.signal-governance）；移植後 server instructions 與 skills 文件 SHALL 維持此治理原則，供小模型遵循。