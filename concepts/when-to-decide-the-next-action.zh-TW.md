<!-- translated-from: concepts/when-to-decide-the-next-action.md @ 4bbf4f31ce6084ef885c861351ff4776f0133c47 -->
<a id="when-to-decide-the-next-action"></a>

# 何時決定下一個行動

**課程來源：** [第 6 講：推理與行動模式](../lectures/06-agent-design-patterns-and-scaffolds.md#part-3-reasoning-and-acting-patterns-pdf-pages-31-54) | [PDF 第 33–54 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=33)

<a id="the-question"></a>

## 問題

模型應該在每一次觀察之後選擇行動，還是在執行之前先規劃好幾個行動？

<a id="two-decision-schedules"></a>

## 兩種決策時程

在 **ReAct** 中，模型針對目前的狀態進行推理、選擇一個行動、看到它的結果，然後再做一次決定（[PDF 第 33–34 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=33)）。當一次觀察可能改變接下來值得做的事情時，這種方式很有幫助。不過，每一次新的決定都可能需要再呼叫一次模型，而代理人（agent）也需要有停止的方法。[第 1 講](../lectures/01-introduction-to-agentic-systems.md#react-compared-with-chain-of-thought)比較了 ReAct 與從不採取行動的推理。

**ReWOO** 會寫出一份帶有具名中間結果的計畫，接著由工作者執行其中的步驟，再由求解者運用這些證據（[PDF 第 47–49 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=47)）。**LLMCompiler** 把相依關係表示成圖，讓獨立的步驟可以平行執行、有相依的步驟則等待；它的設計可以在觀察結果需要時重新規劃（[PDF 第 50–51 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=50)）。事先規劃可以省下反覆的思考，並揭露可以平行處理的機會。但如果第一個結果本應改變後面的步驟，它也可能過早鎖定路線。

| 要問的問題 | 建議考慮 |
| --- | --- |
| 下一次觀察是否可能讓計畫的其餘部分失效？ | 在那次觀察之後再做一次決定。 |
| 步驟是否已知，而且相依關係清楚？ | 規劃一次，讓程式碼去執行它們。 |
| 是否有些步驟不需要彼此的結果就能執行？ | 平行執行這些步驟，再把它們的輸出合併。 |
| 是否有後果重大的副作用？ | 無論採用哪種規劃方式，都要在執行邊界驗證並授權。 |

這是關於*何時*請模型做出新決定的選擇。**CodeAct** 則是另一個面向：它把行動表達成程式碼，因此迴圈與計算可以在單一行動中執行（[PDF 第 44–46 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=44)）。至於這段程式碼是否可以改變環境，仍然是另一個[執行邊界](tool-interfaces-and-execution-boundaries.md)的問題。

<a id="connection-to-practice"></a>

## 與實務的連結

[警示調查實務筆記](../field-notes/alert-investigation.md)讓已知的查詢與參數維持由程式處理。它不需要請模型重新選擇每一項既定的檢查。模型對證據的解讀仍然是一項獨立的判斷。這是一個實務上的比較，並不是在宣稱該系統實作了 ReWOO 或 LLMCompiler。

<a id="check-your-understanding"></a>

## 檢查你的理解

兩項搜尋彼此獨立，但有一項計算需要兩者的結果。哪些可以平行執行？如果第一項結果可能顯示第二項搜尋並不必要，你還會事先規劃好兩項搜尋嗎？
