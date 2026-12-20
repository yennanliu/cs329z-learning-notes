<!-- translated-from: concepts/reflective-prompt-optimization.md @ 3c56a283227497f259ede34e765a2e2fc13d18d5 -->
<a id="reflective-prompt-optimization"></a>

# 反思式提示詞最佳化

**課程來源：** [第 9 講：上下文最佳化](../lectures/09-optimization.md#part-2-context-optimization-pdf-pages-12-69) | [PDF 第 23-69 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=23)；[第 5 講：DSPy](../lectures/05-frameworks-and-orchestration.md#part-2-dspy---signatures-modules-and-optimizers-pdf-pages-19-51)

<a id="the-question"></a>

## 問題

測量結果與模型生成的回饋，要如何改善可重複使用的提示詞，而不只是修改一個答案？

<a id="propose-evaluate-and-select"></a>

## 提議、評估與選擇

反思式提示詞最佳化（reflective prompt optimization）利用先前嘗試的資訊提出候選指令，再執行任務來評估它們。目標模型的權重可以保持固定。對某個提議提示詞的有說服力的解釋，並不是它有效的證據；提供這個訊號的是評估。請見 [LM 程式與以指標驅動的最佳化](lm-programs-and-optimization.md)。

課堂對比了幾種機制：

| 方法 | 它如何提議或選擇變更 |
| --- | --- |
| **OPRO** | 模型看到先前的指令及其測得的分數，然後提出另一個指令（[第 24-25 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=24)）。 |
| **MIPROv2** | 提出有依據的指令，並搜尋它們與自舉示範的組合（[第 26-63 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=26)）。 |
| **TextGrad** | 在系統中把文字回饋往回傳遞到對輸出有貢獻的提示詞（[第 64 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=64)）。 |
| **GEPA** | 利用執行回饋修訂候選項目，保留互補的任務強項，並能跨模組合併改進（[第 65-69 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=65)）。 |

TextGrad 的文字梯度是以語言表達的回饋，而不是穿過任意工具的數值導數。GEPA 圖示中的 Pareto 選擇關乎跨任務的表現；它不一定代表成本與品質之間的前緣。

<a id="grounding-and-search-beliefs-in-miprov2"></a>

## MIPROv2 中的依據與搜尋信念

**依據**（grounding）指的是給予指令提議模型相關的任務上下文：程式與資料摘要、成功的執行軌跡，以及提示技巧。提議模型撰寫指令；任務模型之後才收到被選中的指令、示範與任務輸入。即使兩者使用同一個底層 LLM，它們仍是不同的角色。

**指令**描述期望的行為。**示範集**展示該行為的完成範例。搜尋評估的是它們的組合，而不只是各自獨立評估每個指令或範例。請見[少樣本示範與自舉](few-shot-demonstrations-and-bootstrapping.md)。

**搜尋信念**（search beliefs）是最佳化器根據觀察到的分數，對哪些組態有希望的當前估計。MIPROv2 的貝氏代理模型（Bayesian surrogate model）引導接下來的實驗，並隨著評估結果出爐而更新。這些估計不是任務 LLM 的權重，也不是它對答案的信心。小批次評估減少每次試驗的工作量；定期的完整評估則提供更廣泛的比較。

<a id="bound-the-claim-of-improvement"></a>

## 為改進的主張劃定範圍

課堂上的基準測試結果是針對所展示設定的證據，而不是普遍適用的排名。**實務延伸：** 把提議與選擇用的案例和最終評估分開，除了平均分數也要檢視失敗類別，並把搜尋成本與反覆出現的提示詞長度納入考量。最佳化器無法確立其指標中遺漏的要求。

關於重試單一任務與改善可重複使用組態之間的差異，請見[以回饋為依據的修正](feedback-grounded-revision.md)。關於修改程式碼的實驗迴圈，請見[代理人驅動的最佳化](agent-driven-optimization-loops.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個指令提議模型寫出了流暢的修訂版本，但任務分數下降了。哪一項證據決定是否保留它？當搜尋在那次試驗後更新其信念時，任務模型的權重有改變嗎？
