# bawan-mcp 檔案結構說明

本目錄包含 bawan-mcp 專案的所有檔案和規格。

## 目錄結構

```
bawan-mcp/
├── .wagui/
│   └── stores/
│       └── bawan/              # Wagui spec store (791 個 spec 檔案)
│           ├── specs/
│           │   ├── requirements/  # 需求規格
│           │   ├── design/        # 設計決策
│           │   ├── impl/          # 實作筆記
│           │   ├── tests/         # 測試案例
│           │   └── _meta/         # 元資料
│           └── facts/             # 事實資料庫
├── docs/
│   ├── design/                  # 設計檔案和計劃 (30+ 個 markdown 檔案)
│   │   ├── 2026-12-*-bawan-*-plan.md
│   │   ├── 2026-12-*-bawan-*-design.md
│   │   └── 2026-12-*-bawan-*-ledger.md
│   ├── FEATURE-MAP.md           # 功能對照表
│   ├── authored/                # 規格撰寫草稿 (JSON)
│   ├── bawan-docs/              # 原始檔案
│   │   ├── contracts/           # API 契約
│   │   ├── execution-ledger.md
│   │   ├── node-inventory.md
│   │   └── verification-report.md
│   ├── dossier/                 # 規格檔案彙整
│   └── scripts/                 # 規格處理指令碼
└── bawan/                       # Python 套件原始碼
```

## Wagui Store 使用

Wagui store 位於 `.wagui/stores/bawan/`，包含 791 個已確認的規格節點（556 requirement＋6 design-decision＋229 impl-note）。

### 開啟 Store

```bash
# 使用 wagui CLI
cd /mnt/md0/raid0_home/sensei/works/stock/bawan-mcp
wagui store open .wagui/stores/bawan
```

### 規格統計

- **總計**: 791 個 spec 檔案
- **狀態**: 全部 `confirmed`
- **來源**: 從 twsemcp 和 maverick spec stores 衍生

## 設計檔案

`docs/design/` 目錄包含所有設計檔案和開發日誌：

- **plan**: 開發計劃 (`*-plan.md`)
- **design**: 設計檔案 (`*-design.md`)
- **ledger**: 開發日誌 (`*-ledger.md`)
- **verification-report**: 驗證報告 (`*-verification-report.md`)

## 注意事項

1. **路徑引用**: 設計檔案中的路徑已更新為相對於 `docs/design/` 目錄
2. **Spec 引用**: Spec 檔案中的 `path` 欄位使用 `bawan-mcp/` 字首（相對於 stock/ 目錄）
3. **Git 管理**: spec store `.wagui/stores/bawan/specs/`（規格節點＋audit log）已入庫版控；衍生性 facts（`.wagui/stores/*/facts/`）加入 `.gitignore`
