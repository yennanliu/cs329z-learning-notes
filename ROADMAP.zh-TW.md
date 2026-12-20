<!-- translated-from: ROADMAP.md @ c55527e76dc55a4815d01610c01ef367f5fd4219 -->
<a id="roadmap-what-to-fix-improve-and-add"></a>

# 路線圖：待修正、待改善與待新增

這是給維護者與貢獻者的工作清單，於 2026-12-20 根據 `main` 的建置結果、網站的 CI 與尚未處理的提案整理而成。每一項都附上證據、大略的規模（S：一兩個小時，M：一天，L：好幾天）與建議做法。想接手某一項，請開一個 issue 或 PR 並寫明是哪一項；完成時，在同一個 PR 裡把它從這頁移除。

<a id="fix-broken-now"></a>

## 修正：目前有問題

| 項目 | 證據 | 規模 | 建議做法 |
| --- | --- | --- | --- |
| **網站主題即將停止維護** | 每次建置都會警告 Material for MkDocs 將在 2027 年 5 月 5 日停止維護，後繼者是 Zensical。用 Zensical 0.1.7 試著建置（2026 年 12 月）的結果還不能用：它忽略 i18n 外掛，所以每個 `.zh-TW.md` 頁面都被建成一個獨立的英文路徑頁面，沒有 `/zh-TW/` 網站；它也忽略 `site/hooks.py` 與範本覆寫，所以首頁與語言切換都不見了。 | M | 在 2027 年 5 月之前，每出一個 Zensical 新版就再試一次，檢查 zh-TW 網站、語言切換、首頁與測試。在它支援這些功能之前，繼續使用 Material 9.x。 |

<a id="improve-works-could-be-better"></a>

## 改善：可以運作，但能更好

<a id="translations"></a>

### 翻譯

| 項目 | 證據 | 規模 | 建議做法 |
| --- | --- | --- | --- |
| **母語人士審閱** | 181 個 zh-TW 頁面是機器翻譯，檢查過結構與完整性，但沒有檢查用字。 | M–L | 從最多人讀的頁面開始：README、學習指南、索引與第 1–4 講。用小的 PR 送出修正。 |

<a id="add-new"></a>

## 新增：新功能與內容

| 項目 | 證據 | 規模 | 建議做法 |
| --- | --- | --- | --- |
| **尚未處理的提案** | 上游有尚未處理的提案：[課程影片的 zh-TW 字幕（#260）](https://github.com/bohr109/cs329z-learning-notes/issues/260)、[依經驗程度排列的學習階梯（#148）](https://github.com/bohr109/cs329z-learning-notes/issues/148)、[關於 token 用量的論文（#149）](https://github.com/bohr109/cs329z-learning-notes/issues/149)與[把概念視覺化（#27）](https://github.com/bohr109/cs329z-learning-notes/issues/27)。 | M–L | 開始前先在上游的 issue 協調，避免重複工作。 |
