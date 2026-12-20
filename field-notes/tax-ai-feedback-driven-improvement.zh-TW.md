<!-- translated-from: field-notes/tax-ai-feedback-driven-improvement.md @ b8ec4981fe95dd0910eb94af7323c6b11f14e739 -->
<a id="tax-ai-turning-practitioner-corrections-into-evaluated-product-changes"></a>

# Tax AI：把專業人員的修正轉化為經過評估的產品變更

**貢獻者：** [@bohr109](https://github.com/bohr109)

**來源類型：** 以一篇工程文章為基礎的公開案例研究；不是親身的部署經驗，也不是程式碼稽核。

**證據基礎：** 來源文章中的工作流程與示意範例。回報的成果在此沒有經過獨立驗證；與 Meta-Harness 的比較以及提議的檢查，是我們的詮釋。

**主要來源：** OpenAI 與 Thrive Holdings，[Building self-improving tax agents with Codex][tax-ai]，發表於 2026 年 5 月 27 日；於 2026 年 10 月 21 日閱讀。

**課程連結：** [第 9 講：Meta-Harness](../lectures/09-optimization.md#meta-harness-a-separate-optimizer-edits-the-harness)；[由代理人驅動的最佳化迴圈](../concepts/agent-driven-optimization-loops.md)；[LM 程式與以指標驅動的最佳化](../concepts/lm-programs-and-optimization.md)；[以回饋為依據的修正](../concepts/feedback-grounded-revision.md)。

<a id="case-and-context"></a>

## 案例與背景

<a id="the-question"></a>

### 問題

一位專家修正代理人的輸出，要怎麼變成一項有用的工程任務，而不是一句「讓代理人變得更好」這種語意模糊的指示？

<a id="the-published-case"></a>

### 已發表的案例

Tax AI 會從文件中整理出要提交給稅務引擎的資料，供專業人員審閱。文章描述了一個迴圈：從專家修正與正式環境的軌跡，到經過審閱的發現、針對性的評估、Codex 所做的變更、回歸檢查，以及候選 PR。工程師仍負責架構與上線。語意模糊的案例會交回產品團隊。[來源][tax-ai]

<a id="approach-and-evidence"></a>

## 做法與證據

單一修正可能反映的是擷取、對應、不支援的行為、稅務判斷，或工作流程中的雜訊。系統會先把反覆出現的差異分組並審閱，再把它們變成範圍明確的工程任務。軌跡保留了從來源文件、擷取出的欄位與出處，到提交與修正的完整路徑。[來源][tax-ai]

<a id="example-a-missing-rental-property-field"></a>

### 範例：缺少的出租物業欄位

文章中簡化的範例，涉及被遺漏的公平出租天數（fair-rental-day）數值。一個任務包包含具代表性的輸入、預期輸出、軌跡、程式碼與驗證指令。Codex 可以調查結構定義（schema）、來源選擇、擷取、對應或評分，提出修正，執行針對性與回歸評估，並提出一個 PR。唯讀的正式環境證據，與可寫入的任務工作樹是分開的。[來源][tax-ai]

這是來源文章中的示意工作流程，不是我們重現過的事件。我們沒有檢視私有的實作，也沒有獨立驗證文章中關於成果的說法。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://images.ctfassets.net/kftzwdyauwt9/66IxJ8X23KIvkR3QCtzhvc/8238219b7eaf3617e613db1afc06588d/Diagram1-desktop-dark.svg?w=3840&amp;q=90">
  <img src="https://images.ctfassets.net/kftzwdyauwt9/14ohYkXRcxCQKGyNLJJJtz/049cb1f27efc305c10b22c4e76bab0a1/Diagram1-desktop-light.svg?w=3840&amp;q=90" alt="原始圖表：欄位層級的修正被分組為失效模式，並從中挑選出可行動的模式，作為範圍明確的評估任務">
</picture>

*原始圖表由 OpenAI 與 Thrive Holdings 繪製，嵌入自 [Building self-improving tax agents with Codex][tax-ai] 的「Product traces turn corrections into evals」一節。它說明了如何把修正分組為評估目標；圖中顯示的數值與數量來自來源，不是我們的量測。如果外部圖片無法載入，請循文章連結前往該節。*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://images.ctfassets.net/kftzwdyauwt9/2fjATVahNRDl7IasIMcG9H/b08693672021afc76cadb6f52460d483/Diagram3-desktop-dark.svg?w=3840&amp;q=90">
  <img src="https://images.ctfassets.net/kftzwdyauwt9/6on5WyXaXPhYX9JsuTgatH/9123a4810d89e65b975c293cf141dab8/Diagram3-desktop-light.svg?w=3840&amp;q=90" alt="原始的 Tax AI 迴圈圖：連接正式環境軌跡、失敗訊號、評估與產品變更，Codex 使用軌跡、評估、repository 程式碼與技能">
</picture>

*原始圖表由 OpenAI 與 Thrive Holdings 繪製，嵌入自[來源文章][tax-ai]的「The finding becomes a hill to climb for Codex」一節。圖片未經修改。它描繪的是該產品的改進迴圈，不是 Meta-Harness 的架構。如果外部圖片無法載入，請循文章連結前往該節。*

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="practical-extension-what-would-make-this-loop-trustworthy"></a>

### 實務延伸：什麼能讓這個迴圈值得信任？

以下是我們的工程問題，不是在實作中驗證過的額外控管措施：

- **在針對回饋做最佳化之前，先裁定回饋。** 人類的編輯指出了一個差異；但要判定原始輸出是錯的，需要上下文與合適的審閱者。否則回饋資料集可能把真正的錯誤和改變了的需求混在一起。
- **讓證據與評估的角色保持區隔。** 不可變的軌跡有助於診斷，但不會讓評分器變得正確。預期輸出與評分規則仍然需要驗證。
- **另外審查評分器的變更。** 修正一個無效的評分器可能是正當的。但如果沒有審查評估的變更並一致地重跑比較，靠修改評分器得到的較高分數，並不能證明任務行為變得更好。
- **在觸發案例之外進行測試。** 針對某個缺少欄位的修正，也應該檢查它在已支援的案例上是否造成回歸。保留另外的評估案例，用來在反覆最佳化之後評估泛化能力。
- **把提案與發布分開。** 一個通過檢查的候選變更，仍然需要部署所需的權限與審查。

這些問題把這個案例連結到[指標驅動的最佳化](../concepts/lm-programs-and-optimization.md#optimize-what-the-metric-measures)與[評估權限](../concepts/agent-driven-optimization-loops.md#practical-extension-preserve-evaluation-authority)。它們避免把所有人類修正都當作自動的訓練標籤，或把所有分數提升都當作產品改進。

<a id="course-connections"></a>

## 課程連結

<a id="connection-to-meta-harness"></a>

### 與 Meta-Harness 的連結

以下比較是我們對這個案例與課堂內容的詮釋，並不是說 Tax AI 實作了 Meta-Harness 論文。

| 設計問題 | 課堂中的 Meta-Harness 範例 | 如何解讀 Tax AI 案例 |
| --- | --- | --- |
| **改進的對象是什麼？** | 包在解題 LLM 外面的執行框架（harness）。 | 一條範圍明確的產品流水線，可修改的地方比單純的執行框架程式碼更多。 |
| **什麼在引導最佳化器？** | 儲存的程式碼、軌跡與評估分數（[PDF 第 110 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=110)）。 | 圍繞一個經過審閱的失敗模式打包好的證據。 |
| **有用的類比是什麼？** | 一個代理人提出實作並評估其任務表現。 | 一個程式開發代理人處理執行業務任務的系統。業務任務代理人與改進流程是不同的角色。 |

兩者共同的模式是**證據 -> 候選變更 -> 經過評估的結果**。這讓這個案例與第 9 講第 4 部分有了具體的連結。稱之為自我改進，本身並不代表它是某種權重訓練演算法：改進產品程式碼與訓練模型權重是不同的機制。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

<a id="open-questions"></a>

### 開放問題

你會如何判斷哪些專家編輯代表真正的失敗？如果一項改進同時改變了產品與它的評分器，什麼樣的獨立證據能讓接受這項改進變得合理？哪些案例應該留在最佳化器的選擇迴圈之外？

[tax-ai]: https://openai.com/index/building-self-improving-tax-agents-with-codex/
