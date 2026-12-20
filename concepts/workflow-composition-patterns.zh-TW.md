<!-- translated-from: concepts/workflow-composition-patterns.md @ 038dfa1e0c69e5b11a7dce027ec8588ee5682aa3 -->
<a id="composing-workflow-patterns"></a>

# 組合工作流程模式

**課程來源：** [第 6 講：工作流程設計模式](../lectures/06-agent-design-patterns-and-scaffolds.md#part-2-workflow-design-patterns-pdf-pages-13-30) | [PDF 第 14–30 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=14)

<a id="the-question"></a>

## 問題

當整體任務具有已知的結構時，我們該如何組合模型呼叫？

<a id="choose-a-pattern-for-each-boundary"></a>

## 為每個邊界選擇一種模式

課堂介紹了五種組織工作的方式（[PDF 第 16–20 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=16)）：

| 模式 | 它幫助表達的決策 | 需要檢查的成本或條件 |
| --- | --- | --- |
| **提示詞串接（prompt chaining）** | 一個結果成為下一步的輸入。 | 每一步都會增加延遲；確認拆分確實改善了結果。 |
| **路由（routing）** | 分類器把請求送往幾條既定路徑之一。 | 類別與備援路徑需要涵蓋真實的輸入。 |
| **平行化（parallelization）** | 獨立的子任務同時執行，或把多次嘗試的結果合併。 | 有相依性的步驟必須等待；對同一任務投票，與把不同工作分開處理是兩回事。 |
| **編排者－工作者（orchestrator-workers）** | 編排者為這次請求定義子任務並分派給工作者。 | 子任務隨輸入而變，因此建構者必須檢查它們的範圍與輸出。 |
| **評估者－最佳化者（evaluator-optimizer）** | 對輸出的回饋驅動下一次嘗試。 | 評估者需要有用的標準，迴圈也需要停止規則。 |

這些模式描述的是系統的*組成部分*，而不是互斥的系統類型。一個請求可能先被路由給專門處理者，平行執行兩項獨立的檢查，再把結果串接成草稿。即使由模型為請求分類或撰寫草稿，路由與匯合仍是由程式碼定義的。關於由誰控制下一步，請見[工作流程與代理人](workflows-vs-agents.md)。

課堂中的 STORM 例子在一條撰寫文章的流水線裡組合了好幾種模式（[PDF 第 22–24 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=22)）。Archon 則更高一個層次：它在模型呼叫預算內搜尋候選的組合方式，並在目標任務上評估它們（[PDF 第 26–29 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=26)）。可以重複運用的教訓是：衡量*整個*工作流程的品質、成本與延遲；某個單獨步驟看起來有希望，並不保證整體結果更好。

<a id="connection-to-practice"></a>

## 與實務的連結

[警示調查實務筆記](../field-notes/alert-investigation.md)使用已知的「警示對應技能」路由，以及一連串固定的檢查，然後才由模型解讀證據。其中由人工核准的暫停是額外的執行邊界，不屬於這五種組合模式。這是一個實務上的連結，不是課程中的例子。

[失敗即關閉的記憶評論者實務筆記](../field-notes/fail-closed-memory-critic.md#what-i-ran-into)描述了一個評估者－最佳化者迴圈：只要評論者丟出例外，或回傳無法解析的輸出，它的包裝程式就會回傳通過的分數。程式碼註解說這是為了避免無窮迴圈，而作者把這個預設值解讀為「偽裝成判決的停止規則：它靠核准來結束迴圈」（"a stopping rule disguised as a verdict: it ended the loop by approving."）。作者認為，要避免無窮迴圈，「用一個以拒絕或升級處理收尾的重試上限會更好」（"is better served by a retry limit that ends in rejection or escalation."）。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個請求進入三條已知路徑之一，接著在撰寫最終答案之前執行兩項獨立的檢查。這裡出現了哪些模式？如果第二項檢查依賴第一項的結果，會有什麼改變？
