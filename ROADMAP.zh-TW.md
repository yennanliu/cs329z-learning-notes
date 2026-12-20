<!-- translated-from: ROADMAP.md @ 073bfd5b6131fa767dfcc2128d6dd1c1f2bef1dd -->
<a id="roadmap-what-to-fix-improve-and-add"></a>

# 路線圖：待修正、待改善與待新增

這是給維護者與貢獻者的工作清單，於 2026-12-20 根據 `main` 的建置結果、網站的 CI 與尚未處理的提案整理而成。每一項都附上證據、大略的規模（S：一兩個小時，M：一天，L：好幾天）與建議做法。想接手某一項，請開一個 issue 或 PR 並寫明是哪一項；完成時，在同一個 PR 裡把它從這頁移除。

<a id="fix-broken-now"></a>

## 修正：目前有問題

| 項目 | 證據 | 規模 | 建議做法 |
| --- | --- | --- | --- |
| **網站網址已過時** | 網站實際位於 `https://yennj12.js.org/cs329z-learning-notes/`；`yennanliu.github.io/cs329z-learning-notes/` 會轉址過去。`mkdocs.yml` 的 `site_url` 和兩份 README 裡的網站連結仍用舊網址，所以標準網址（canonical）、網站地圖（sitemap）與語言對應連結都指向一個轉址。 | S | 把 `site_url` 改成實際網址，並更新 README 的連結。 |
| **Mermaid 圖在網站上顯示成程式碼** | 12 個英文頁面（以及它們的翻譯）含有 `mermaid` 程式碼區塊，GitHub 會把它畫成圖。網站卻顯示原始碼，因為 `pymdownx.superfences` 沒有設定 Mermaid 區塊。 | S | 依 Material for MkDocs 的文件，在 `mkdocs.yml` 加上 `mermaid` 自訂區塊。 |
| **有些連結在 GitHub 上正常，在網站上卻失效** | 建置時會回報指向網站沒有發布之頁面的連結：`README.md` 與 `CONTRIBUTING.md` 連到 `README.zh-TW.md`（在網站上，中文首頁是 `/zh-TW/`）；`INDEX.md` 與 `STUDY_GUIDE.md` 連到網站排除的 `AGENTS.md`；`README.md` 連到 `examples` 與 `scripts` 資料夾。 | S–M | 在 `site/hooks.py` 裡，把只存在於 repo 的檔案與資料夾連結改指向它們的 GitHub 頁面，並把 README 的語言連結指向中文網站。再加一個網站測試：只要有站內連結指向不存在的頁面就失敗。 |
| **沒有中文的「找不到頁面」頁** | 建置結果只有英文的 `404.html`。 | S | 透過主題的語言設定或覆寫 `404.html` 翻譯 404 文字。 |
| **網站主題即將停止維護** | 每次建置都會警告 Material for MkDocs 將在 2027 年 5 月 5 日停止維護，後繼者是 Zensical。 | M | 在那之前試著用 Zensical 建置，並檢查自訂首頁、語言切換、i18n 外掛與測試。 |

<a id="improve-works-could-be-better"></a>

## 改善：可以運作，但能更好

<a id="translations"></a>

### 翻譯

| 項目 | 證據 | 規模 | 建議做法 |
| --- | --- | --- | --- |
| **母語人士審閱** | 181 個 zh-TW 頁面是機器翻譯，檢查過結構與完整性，但沒有檢查用字。 | M–L | 從最多人讀的頁面開始：README、學習指南、索引與第 1–4 講。用小的 PR 送出修正。 |
| **一個詞彙一種譯法** | 譯者在不同頁面為某些詞彙取了不同譯名，例如 *artifact*、*oracle*、*provenance* 與 *session*。 | M | 在 repo 裡加一份 zh-TW 詞彙表，讓 `site/i18n.py check` 回報已知的不同譯法。 |
| **連結文字與所連頁面一致** | 連到其他頁面的連結，帶著自己對該頁標題的翻譯，可能和該頁本身使用的標題不同。 | M | 讓 `site/i18n.py` 比對連結文字與目標頁面的 zh-TW 標題，並回報或改寫。 |
| **讓翻譯保持最新** | 英文頁面改動後，CI 會把它的翻譯列為過時（stale），但沒有任何東西會更新它。 | M | 一個排程工作：為過時的頁面草擬更新後的翻譯，以 PR 的形式送交審閱，做法類似 [SnowInfo 的 evals workflow](https://github.com/yennanliu/SnowInfo/blob/main/.github/workflows/evals.yml) 在 CI 裡執行 Claude Code。需要一個 API 金鑰 secret。 |
| **併入上游的更新** | 這個 repo 是 [bohr109/cs329z-learning-notes](https://github.com/bohr109/cs329z-learning-notes) 的 fork。每次從上游合併，都會讓改動過的頁面變成過時，並加入尚未翻譯的頁面。 | S | 把流程寫下來：合併上游、執行 `python3 site/i18n.py status`、翻譯或更新它列出的頁面，然後執行 `anchors` 與 `stamp`。 |

<a id="website"></a>

### 網站

| 項目 | 證據 | 規模 | 建議做法 |
| --- | --- | --- | --- |
| **頁面大小** | 搜尋索引約 10 MB，因為涵蓋兩種語言，並在第一次搜尋時載入。圖片沒有延遲載入：第 18 講的 9 張圖都沒有。最大的 PNG 有 500–835 KB。 | M | 用 hook 為圖片加上 `loading="lazy"`、壓縮或轉檔最大的圖片，並衡量每種語言分開的搜尋索引是否比較小。 |
| **無障礙檢查** | 沒有任何測試檢查對比度、鍵盤操作或螢幕閱讀器標籤。 | M | 加入 Playwright 冒煙測試與無障礙（axe）測試，涵蓋淺色與深色模式、桌面與手機尺寸，做法同 [SnowInfo 的 CI](https://github.com/yennanliu/SnowInfo/blob/main/.github/workflows/ci.yml)。 |
| **連結預覽** | 頁面沒有 Open Graph 標籤，所以分享連結時不會出現標題卡片或圖片。 | S | 啟用 Material 的社群卡片（social cards），或在範本覆寫裡加上這些標籤。 |
| **網站上指向網站的連結** | README 的「網站版」連結也出現在網站自己的首頁上，點了只會回到同一頁。 | S | 在首頁範本或 hook 裡，於網站上隱藏它。 |
| **頁面更新時間** | 頁面沒有顯示最後修改的時間。 | S | 用 `mkdocs-git-revision-date-localized-plugin` 在每頁顯示最後一次 git 修改日期。 |

<a id="checks-and-ci"></a>

### 檢查與 CI

| 項目 | 證據 | 規模 | 建議做法 |
| --- | --- | --- | --- |
| **外部連結** | 沒有任何東西檢查大量指向課程投影片、論文與 repo 的連結；學期結束後，課程連結可能會搬家。 | S–M | 每週一次的連結檢查（例如 lychee），開立或更新同一個 issue，做法同 [SnowInfo 的 check-links workflow](https://github.com/yennanliu/SnowInfo/blob/main/.github/workflows/check-links.yml)。 |
| **可重現的建置** | `site/requirements.txt` 固定了 MkDocs 與 i18n 外掛的版本，但允許任何 Material 9.x 版本。 | S | 固定所有版本，並讓 Dependabot 提出更新。 |

<a id="add-new"></a>

## 新增：新功能與內容

| 項目 | 證據 | 規模 | 建議做法 |
| --- | --- | --- | --- |
| **第 14 講與第 16 講** | wiki 有第 1–13、15 與 17–19 講的導讀。 | M–L | 查看[課程時間表](https://cs329z.stanford.edu/)上這兩講的資料。有材料就加上導讀；沒有的話，在 `lectures/README.md` 說明原因。 |
| **尚未處理的提案** | 上游有尚未處理的提案：[課程影片的 zh-TW 字幕（#260）](https://github.com/bohr109/cs329z-learning-notes/issues/260)、[依經驗程度排列的學習階梯（#148）](https://github.com/bohr109/cs329z-learning-notes/issues/148)、[關於 token 用量的論文（#149）](https://github.com/bohr109/cs329z-learning-notes/issues/149)與[把概念視覺化（#27）](https://github.com/bohr109/cs329z-learning-notes/issues/27)。 | M–L | 開始前先在上游的 issue 協調，避免重複工作。 |
| **閱讀進度** | 讀者無法在 180 個頁面中標記自己讀過哪些。 | M | 在瀏覽器裡（local storage）為每頁保存「已讀」標記，並顯示在側邊欄。不需要帳號。 |
| **相關頁面** | 實務筆記在一行中繼資料裡列出課程連結，但網站沒有顯示反向的關係：哪些實務筆記連到某一講或某個概念。 | M | 依實務筆記的**課程連結**行，為課堂導讀與概念頁產生「相關實務筆記」卡片。 |
| **列印與 PDF** | 很長的課堂導讀難以離線閱讀。 | M | 一份列印用樣式表，或為每份課堂導讀產生 PDF。 |
| **最近更新** | 回訪的讀者看不出哪些頁面有改動。 | S–M | 一個由 git 歷史產生的頁面，列出最近新增與更新的頁面。 |
