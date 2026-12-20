<!-- translated-from: concepts/agentic-retrieval-and-stopping.md @ 15c0ba9ee9fa8e35cc6472f0d58de307036d77eb -->
<a id="agentic-retrieval-and-stopping"></a>

# 代理式檢索與停止

**課程來源：** [第 3 講：代理式 RAG](../lectures/03-rag-and-agents.md#part-4-agentic-rag---retrieval-inside-the-loop-pdf-pages-56-61) | [PDF 第 56-61 頁](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=56)

<a id="the-question"></a>

## 問題

由誰決定是否要檢索、要搜尋什麼，以及何時已有足夠證據可以停止？

<a id="retrieval-as-a-decision"></a>

## 把檢索當成一個決策

基本的 RAG 流程會先檢索再回答。在代理式 RAG（agentic RAG）中，檢索也可以是迴圈中途採取的一個行動。課堂強調三個選擇：**要檢索還是直接回答**、**如何擬定下一個查詢**，以及**判斷結果是否足夠**。Self-RAG 訓練模型去檢索並批判自己的證據與輸出；CRAG 加入一個評估檢索品質的批評者；Search-R1 則訓練多輪搜尋策略。這些是控制檢索的不同做法，並不代表每個系統都必須使用學習而來的搜尋。

一條可用的停止規則要同時回答決策的兩面：什麼時候證據足以支持一個答案，以及什麼時候系統應該說明不確定性或轉交處理。額外的搜尋可能增加延遲（latency）並帶進誤導性的上下文，而太早停止則可能掩蓋缺少的證據。實務上的設計應該明定允許的來源、搜尋或時間預算、證據充分性檢查，以及預算用盡時的退路。追蹤每一個查詢、回傳的證據，以及繼續或停止的決定，這樣出錯時才能定位問題。

<a id="connection-to-practice"></a>

## 與實務的連結

[警報調查系統](../field-notes/alert-investigation.md)用程式碼選出一個技能（skill）。該技能固定了所有查詢與檢查；到目前為止，還沒有需要讓模型根據先前結果自行選擇額外查詢。模型負責解讀收集到的證據，而在提議的行動與系統變更之間，還隔著一個程式化驗證器（verifier）與人工核准。這是一個有邊界的混合式工作流程，而不是在技能之上進行學習式檢索的例子。關於決策應該放在哪裡這個更廣泛的問題，請見[工作流程與代理人](workflows-vs-agents.md)。

[驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md#layer-2-meaning--is-the-conclusion-grounded-and-was-the-verification-actually-run)把一條程式開發流程中的提問回合，視為「應用在詢問人而非搜尋上」（applied to asking people rather than searching）的檢索與停止。代理人必須先檢查程式碼庫、專案設定檔、先前的決策紀錄，以及在提供唯讀連線時檢查真實資料庫，之後才可以提問。一個釐清技能的預算是「每回合最多三個問題，每個工作階段最多五個」，而如果五個問題仍無法收斂，「它會回報剩餘的風險，而不是繼續下去」。

[Gemini LangGraph quickstart 研究](../field-notes/gemini-langgraph-research-agent.md#worked-example-an-unanswered-comparison)在不執行的情況下，閱讀一個開源研究圖（research graph）的固定版本原始碼：由模型撰寫搜尋查詢並判斷證據是否足夠，一旦模型表示足夠或達到迴圈上限，程式碼就會導向最終回答步驟。在該筆記的示意軌跡中，迴圈達到上限時證據仍然不足，作者觀察到：「一個合理的最終答案應該保留這份不確定性；光靠路由本身並不會強制做到這一點。」用本頁的語言來說，預算用盡與證據充分會走到同一個步驟，而該筆記提議測試答案此時是否承認了缺少的證據。

<a id="check-your-understanding"></a>

## 檢查你的理解

第一次搜尋回傳了一份關於正確服務、但屬於上一季的文件。什麼樣的證據可以支持再搜尋一次、直接回答，或升級處理？這些選擇中，哪些可以由你的應用程式以確定性的方式做出？
