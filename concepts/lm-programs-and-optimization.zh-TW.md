<!-- translated-from: concepts/lm-programs-and-optimization.md @ 85ae47df4f217c1403ff552e1834fd7f125343ac -->
<a id="lm-programs-and-metric-driven-optimization"></a>

# LM 程式與以指標驅動的最佳化

**課程來源：** [第 5 講：DSPy](../lectures/05-frameworks-and-orchestration.md#part-2-dspy---signatures-modules-and-optimizers-pdf-pages-19-51) | [PDF 第 22–51 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=22)

**其他課程來源：** [第 9 講：最佳化](../lectures/09-optimization.md) | [條件，PDF 第 7–11 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=7) | [策略選擇，PDF 第 117–124 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=117)

<a id="the-question"></a>

## 問題

我們要如何描述一次模型呼叫應該達成什麼、選擇如何執行它，並用範例來改進它，而不把單一個提示詞（prompt）當成整個程式？

<a id="separate-the-contract-execution-and-objective"></a>

## 把契約、執行與目標分開

課堂用 DSPy 展示了三個可以分開的決定（[PDF 第 22 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=22)）：

| 決定 | 課堂用語 | 範例 |
| --- | --- | --- |
| 什麼進來、什麼出去？ | **簽章（Signature）** | 帶有具名欄位的 `email -> event details`。 |
| 任務要怎麼嘗試？ | **模組（Module）** | 直接預測、使用 chain-of-thought，或用 Python 邏輯組合多次模型呼叫。 |
| 應該改進什麼？ | **最佳化器加上指標** | 把擷取出的日期、開始時間與持續時間，與有標註的範例比較。 |

一個程式可以把模型呼叫與確定性的分支以及工具呼叫（tool call）結合起來。在行事曆範例中，由 Python 決定擷取之後是停止，還是繼續交給表情符號選擇器並寫入行事曆（[PDF 第 32–34 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=32)）。型別化的輸出描述的是答案的*形狀*；它無法證明數值正確，也不會授權寫入。請參考[結構化輸出與驗證](structured-output-and-validation.md)與[工作流程與代理人](workflows-vs-agents.md)。

<a id="optimize-what-the-metric-measures"></a>

## 最佳化的是指標所量測的東西

課堂中的指標檢查三個擷取出的欄位，卻不檢查事件名稱（[PDF 第 39 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=39)）。最佳化器可能在這個指標上提升表現，卻沒有發現錯誤的事件名稱或不安全的行事曆行動。在 GEPA 最佳化之後，一個 20 個範例的集合上顯示的測試分數從 55% 提高到 100%（[PDF 第 40–43 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=40)）；這是這次示範與這個測試集的結果，不是一般性的保證。在宣稱有所改進之前，請先檢查指標、資料切分以及產生出的產出物。在這個示範中，被檢查的產出物是修訂過的指示（[PDF 第 44 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=44)）。

<a id="what-changes-during-optimization"></a>

## 最佳化過程中改變的是什麼？

第 9 講要求具備相關的**資料**、一個可以修改的**系統／模型**，以及能表達改進的**評估／指標**（[PDF 第 8–11 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=8)）。最佳化是針對特定情境的最後一哩調整，不一定是訓練權重。

| 做法 | 改變的是什麼？ | 參考 |
| --- | --- | --- |
| **上下文最佳化（context optimization）** | 指示、示範或它們的組合，而目標模型的權重保持不變。 | [少樣本自舉](few-shot-demonstrations-and-bootstrapping.md)；[反思式提示詞最佳化](reflective-prompt-optimization.md)。 |
| **權重最佳化（weight optimization）** | 學生模型學到的參數，使用示範、獎勵（reward）或教師指導。 | [訓練階段](training-stages.md)；[蒸餾](distillation-and-on-policy-learning.md)；[相對優勢](rewards-and-relative-advantages.md)。 |
| **由代理人驅動的實驗** | 由代理人（agent）提出、執行並評估對某個最佳化目標的變更。 | [由代理人驅動的最佳化迴圈](agent-driven-optimization-loops.md)。 |

第三列描述的是由誰來進行實驗，而不是與上下文或權重最佳化互斥的替代方案。

<a id="choose-and-combine-strategies"></a>

## 選擇並組合策略

當無法存取權重、需求經常變動，或與環境互動的成本很高時，課堂傾向使用上下文最佳化（[PDF 第 121 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=121)）。當單靠提示不夠、教師模型可以支撐一個較便宜的學生模型，或上下文的複雜度持續增加時，就值得考慮權重最佳化（[PDF 第 122 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=122)）。這些是需要調查的條件，不是訓練一定有幫助的保證。

BetterTogether 展示了交替進行提示詞與權重最佳化的做法（[PDF 第 118 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=118)）。一次權重更新可能改變哪個提示詞效果最好。同樣地，樣本效率高的提示詞搜尋，與從大型示範資料集（dataset）學習，回答的是不同的資源問題。

**實務延伸：** 比較保留任務上的品質、搜尋／訓練的總成本，以及經常性的服務成本。較少的推演（rollout）並沒有計入每一次模型呼叫或訓練花費，而最佳化後較長的提示詞在推論（inference）時可能更花錢。在必要時，把驗證與授權放在訓練目標之外。

<a id="connection-to-practice"></a>

## 與實務的連結

[警報調查實務筆記](../field-notes/alert-investigation.md)提議把人工回饋轉成評估案例，分別檢查證據、查詢參數與最終分析。這些分開的檢查，會比單看最終答案是否流暢，給未來的最佳化迴圈一個更有意義的目標。這是規劃中的改進，不是量測過的結果，也不是宣稱該警報工作流程使用了 DSPy。

[Tax AI 公開案例研究](../field-notes/tax-ai-feedback-driven-improvement.md)檢視了一個已發表的「從回饋到評估」的工程迴圈。它以一個有文件記錄的產品範例，以及關於回饋裁定與評分器變更的問題，補充了上面提議的警報工作流程。該實務筆記把來源的陳述與我們的詮釋分開，並沒有獨立驗證它的結果。

<a id="check-your-understanding"></a>

## 檢查你的理解

如果一個事件擷取器的指標忽略了事件名稱，即使分數提高了，最佳化器可能漏掉什麼？行事曆工作流程中，有哪些部分仍需要在模型程式之外進行驗證？
