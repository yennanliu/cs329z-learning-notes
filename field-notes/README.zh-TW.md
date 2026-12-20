<!-- translated-from: field-notes/README.md @ b524200d4674829a6075fb61dcd324e07c3f52fb -->
<a id="field-notes"></a>

# 實務筆記

這個資料夾收錄真實世界的例子：個人經驗、開源實作研究、已發表的工程案例研究，或以特定系統為基礎的設計問題。請說明這個例子和課程的關聯、觀察到了什麼，以及還有哪些不確定之處。

如果你是來閱讀而不是貢獻，[學習指南的問題路徑](../STUDY_GUIDE.md#answer-a-specific-question)會圍繞學習問題挑選互相對照的案例。主要的課堂筆記結尾也附有精選的實務連結（Practice connections）。這些是入口，不是完整清單，也不是對貢獻的排名。

<a id="choose-the-right-location"></a>

## 選擇正確的位置

- **實務筆記（field note）：** 一個具體的實作、事件或實驗，以及它帶給我們的啟示。歡迎公開的案例研究；請標明那是誰的觀察。
- **課堂延伸導讀（lecture companion）：** 與某一堂課相關的論文導讀、閱讀心得或較長的解說。放在 [lectures/](../lectures/README.md) 底下，並從該堂課的頁面連結過去。
- **概念頁（concept page）：** 跨案例或跨課堂、可重複使用之觀念的解說。放在 [concepts/](../concepts/README.md) 底下。

一個尚未解決的問題或一次不成功的嘗試，也可以是有用的實務筆記。數值結果、公開的公司程式碼，以及成功完成的產品都不是必要條件。必要時請使用匿名化的細節，並明確標示虛構的例子。

<a id="shared-core"></a>

## 共同核心

每篇實務筆記都依序使用以下五個二級標題（`##`）。它們為讀者和學習用的代理人提供可預期的位置，找到共同的核心內容。案例特有的細節請放在描述性的子章節（`###` 及以下）；篇幅短的筆記每一節可能只需要一段。

| 標題 | 共同問題 | 要包含什麼 |
| --- | --- | --- |
| **案例與背景（Case and context）** | 這是什麼案例？ | 系統、任務、問題，以及相關的限制條件。 |
| **做法與證據（Approach and evidence）** | 證據是什麼？ | 你做了或檢視了什麼、回報的是誰的結果，以及任何相關的版本或量測期間。 |
| **教訓與取捨（Lessons and trade-offs）** | 我們能學到什麼？ | 以該案例為基礎的一個決策、失敗、行為或取捨。 |
| **課程連結（Course connections）** | 它和課程有什麼關聯？ | 連結一堂課或一個概念，並解釋其中的關聯。讓你的詮釋與課程的主張保持區隔。 |
| **限制與開放問題（Limits and open questions）** | 還有什麼不確定？ | 證據的限制、未經測試的提議，以及開放問題。 |

共同結構並不要求成功的結果或已完成的實驗。如果某項比較還沒有跑過，就直接說明，而不要為了填滿某一節而編造結果。把但書放在它所限定的說法旁邊，即使限制一節也會加以總結。重新組織時應保留既有的標題連結，例如把舊標題保留為一個子章節。

<a id="required-metadata"></a>

### 必填的後設資料

每篇實務筆記都必須包含下列四個非空白的欄位，並使用完全相同的標籤。把每個欄位各自放成一段，位於標題之後、第一個二級標題（`##`）之前。欄位可以任意順序出現，值也可以換行延續到後面幾行。歡迎加入其他後設資料，例如固定的上游快照或主要來源。

```markdown
# A title naming the case and its learning question

**Contributor:** [@handle](https://github.com/handle)

**Source type:** Personal experience / open-source implementation study / published case study / experiment or comparison (combine when appropriate).

**Evidence basis:** What was observed, inspected, or measured; identify illustrations and untested proposals. Link primary evidence where available.

**Course connections:** [Relevant lecture or concept](../lectures/README.md).
```

在有用的地方，保留帶版本的來源連結或詳細的證據邊界。「個人經驗」並不代表結果經過獨立驗證，而一項提議中的測試也不是已完成的實驗。不要編造缺少的量測數據，也不要從被研究的系統去推斷作者的身分。

CI 會檢查 `field-notes/` 底下所有的 Markdown 筆記（包括巢狀資料夾），看看必填欄位是否缺少、空白或重複。`README.md` 與 `AGENTS.md` 是指引檔案，不受此限。位於程式碼區塊或 HTML 註解中的範例不算作後設資料。在本機執行 `node scripts/check-field-notes.mjs` 即可進行同樣的檢查。

這項檢查只驗證後設資料的開頭部分。審查者會檢查五個內文標題，並評估其內容、證據品質與課程相關性。數值結果與私人專案產出物的揭露都不是必要的；CI 不會強制檢查內文標題。

<a id="suggested-outlines"></a>

## 建議的大綱

以下大綱建議了不同類型的貢獻在五個共同章節中可以放些什麼。詳細的子章節可以彈性調整；如果「What the logs show」或「The expected injection never existed」這類標題能更精確地描述證據，就保留它們。

<a id="personal-experience"></a>

### 個人經驗

情境與限制 -> 做法或事件 -> 觀察到的結果 -> 教訓與取捨 -> 課程連結 -> 限制與開放問題。

範例：[OpenWrt 目錄選擇](openwrt-directory-selection.md)、[媒體產出物驗證](agent-video-artifact-validation.md)，以及[程式碼庫規格](code-specs-for-agent-assisted-development.md)。提議的替代做法應與觀察到的事件明顯分開。

<a id="open-source-implementation-study-or-published-case-study"></a>

### 開源實作研究或已發表的案例研究

問題與來源／版本 -> 實作導覽或回報的案例 -> 教訓與取捨 -> 課程連結 -> 限制與開放問題。有幫助時可加入示意性的軌跡或提議的評估，並清楚標示其性質。

範例：[RAGFlow 混合檢索](ragflow-hybrid-retrieval.md)、[Gemini LangGraph 研究迴圈](gemini-langgraph-research-agent.md)，以及 [Tax AI](tax-ai-feedback-driven-improvement.md)。請說明你是實際執行了系統，還是只檢視了原始碼。

<a id="experiment-or-comparison"></a>

### 實驗或比較

問題 -> 設定與條件 -> 結果 -> 詮釋與取捨 -> 課程連結 -> 限制與後續問題。

描述解讀結果所需的輸入、設定、評分標準、樣本數與量測期間。把不相符的族群分開，並且在沒有佐證的情況下，避免把差異歸因於單一變更。[代理人測試](testing-non-deterministic-agents.md)與[旅遊代理人工具閘控](two-stage-intent-routing-and-dynamic-tool-gating.md)中的量測章節，示範了附有評估細節的經驗筆記；兩者都不是通用的實驗規範。

<a id="before-opening-a-pr"></a>

## 提出 PR 之前

- 區分觀察、來源中的說法、詮釋、虛構的例子與提議。把但書保留在它所限定的說法旁邊。
- 保留貢獻者標註、來源連結、圖表，以及任何證據邊界。私人紀錄不需要公開；請說明讀者能驗證什麼、不能驗證什麼。
- 從 [INDEX.md](../INDEX.md) 連結新頁面，並描述它有助於回答的問題。重新組織已發表的筆記時，請保留既有的標題錨點。
- 指出這個經驗有助於解釋哪一堂課或哪一個概念。考慮它是否能為某堂課的實務連結或既有的[學習指南問題路徑](../STUDY_GUIDE.md#maintaining-this-guide)增加有用的對照。只有在能改善學習順序時才更新精選的入口；「不需要更新精選內容」並附上簡短理由，也是有效的。當案例能改善某個概念頁的解說時，加上反向連結會有幫助，但不是每篇筆記都必須如此。
- 包含四個必填的後設資料欄位，並執行 `node scripts/check-field-notes.mjs`。
- 依序使用五個共同的頂層章節。審查其內容是否清楚、有證據，並涵蓋共同問題；各貢獻特有的子章節仍可彈性調整。

CI 會對新筆記強制檢查目錄涵蓋範圍與實務筆記的必填後設資料。精選連結是否有用由審查者判斷；新增一篇實務筆記，並不需要修改每一堂課、每一條路徑、每一份 README 或每一份助理指示。
