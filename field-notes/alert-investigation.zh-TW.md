<!-- translated-from: field-notes/alert-investigation.md @ e5ef3ed9282b0d4c5fcf4551c3809ef7a811ebd4 -->
<a id="alert-investigation-with-a-bounded-agent"></a>

# 用有邊界的代理人調查警報

**貢獻者：** [@bohr109](https://github.com/bohr109)

**來源類型：** 個人經驗與規劃中的改進

**證據基礎：** 貢獻者對一個已部署的內部工作流程與人工審查的描述。可靠度方面的觀察不是對照比較；從回饋到評估的迴圈仍在規劃中。

**課程連結：** [工作流程與代理人](../concepts/workflows-vs-agents.md)；[第 1 講](../lectures/01-introduction-to-agentic-systems.md)；[第 2 講](../lectures/02-llms-for-builders.md)；[第 3 講](../lectures/03-rag-and-agents.md)；[第 4 講](../lectures/04-tool-use.md)；[第 5 講：工程化代理人](../lectures/05-frameworks-and-orchestration.md#part-1-what-does-it-mean-to-engineer-agents-pdf-pages-9-18)；[第 5 講：LangGraph](../lectures/05-frameworks-and-orchestration.md#part-3-langgraph---state-nodes-and-edges-pdf-pages-52-77)；[工具介面與執行邊界](../concepts/tool-interfaces-and-execution-boundaries.md)；[評估工具使用](../concepts/evaluating-tool-use.md)

<a id="case-and-context"></a>

## 案例與背景

<a id="the-system"></a>

### 系統

我建構了一個調查營運警報的後台系統，用 LangGraph 進行編排（orchestration）。

<a id="approach-and-evidence"></a>

## 做法與證據

程式碼把每個警報對應到一個合適的 skill，skill 以純 Markdown 檔案的形式存放在儲存庫中，並把該 skill 的完整內容載入提示詞（prompt）。它不會搜尋個別區塊（chunk），也不會載入儲存庫中的每個 skill。skill 規定了一組固定的查詢與檢查、如何解讀警報，以及什麼時候證據足以支持提出的回應、什麼時候需要人工介入。我們目前還不需要代理人（agent）根據先前的結果選擇額外的檢查。模型負責解讀收集到的指標與日誌，並解釋它的發現。調查節點會為執行階段產生該工作流程專屬的結構化輸出。依工作流程不同，這可能包含啟動某個既有流水線工作的參數，或是增加某項資源的數值。一個程式化的驗證器（verifier）會檢查提出的數值是否合理。接著工作流程暫停，把計畫呈現給一個人；只有在那個人核准之後，程式化的執行節點才會執行改變系統的行動。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="what-i-learned"></a>

### 我學到了什麼

隨著 skill 越來越大，模型越來越難一致地套用每個細節。參數化查詢說明了這個風險：即使 skill 中寫著正確的查詢，模型仍可能從警報中錯誤地填入某個參數。依我的記憶，我們的做法是把已知的值從上游步驟往下傳，而不是要求模型從較早的上下文（context）中重建它們，讓這件事變得更可靠。這是一個設計上的觀察，不是量測過的比較。

載入整個對應到的 skill，可以避免區塊邊界把附近的條件或指示切掉。但這也意味著，隨著檔案變大，會有更多 skill 文字進入模型的上下文，而這並不保證模型會套用每個細節。這就是為什麼確定性的選擇、參數處理與驗證仍然重要。這個系統可以作為與第 3 講中區塊索引（indexing）方法的有用對照，而不是對 skill 進行語意搜尋的例子。

我目前的經驗法則是：把已知的對應與可重複的步驟留在程式碼中，再用模型來解讀證據並解釋可能的回應。對於系統變更，人工核准的邊界保持不變。

<a id="course-connections"></a>

## 課程連結

已知的「警報到 skill」對應與固定的檢查，說明了[工作流程與代理人](../concepts/workflows-vs-agents.md)的差別。載入整個對應到的 skill，則連結到[上下文工程（context engineering）](../concepts/context-engineering.md)；參數驗證與人工核准處理的邊界，與「建議是否有證據支持」是不同的。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

<a id="current-review-and-next-step"></a>

### 目前的審查方式與下一步

目前，當一次調查看起來有問題時，會由人審查系統的推理（reasoning）與工具呼叫（tool call）軌跡。在三個團隊使用的規模下，這還應付得來。我們計畫把有效的回饋轉成評估案例：先重現失敗，再同時檢查必要的證據與查詢參數，以及最終分析。除非順序會影響正確性，否則這些案例應該容許不同的有效工具呼叫順序。這個評估迴圈仍在規劃中，尚未實作。

在**有效的參數**與**適當的下一步**之間，還有一段落差。程式化的驗證器目前檢查的是提出的參數值是否合理；它並不能確立證據足以支持所提出的行動。有時代理人會以過高的信心給出具體建議。skill 可能沒有涵蓋每一種不尋常的情況，而即使它包含相關的轉交指示，冗長的 skill 也不保證模型會套用那個細節。每一次系統變更仍然需要人工核准，但呈交審查的建議仍可能缺乏充分的根據。

針對這種失敗提議的評估案例，會保留對應到的 skill 版本、警報、工具結果、提出的建議，以及指出問題的人工回饋。它會分別檢查：(1) 規定的證據與參數是否正確，(2) 分析是否能從那些證據推得，以及 (3) 證據是否支持某個具體行動，還是需要附帶條件的轉交。當現有證據無法確定完美的修正時，案例不應要求一個完美的修正；一個缺乏根據卻充滿信心的修正，即使參數值通過驗證，也應該判為失敗。我們尚未把任何特定事件轉成這種案例，也沒有量測這種失敗發生的頻率。

<a id="open-question"></a>

### 開放問題

哪些回饋案例揭露了普遍的失敗模式，哪些只特定於某一起事件？哪些檢查應該分別針對工具呼叫、調查軌跡與最終分析？對於一個過度自信的建議，是 skill 中缺少了需要的規則，還是規則存在、卻在冗長的上下文中被漏掉了？哪些行動前提可以在程式碼中檢查，哪些仍需要人的判斷？
