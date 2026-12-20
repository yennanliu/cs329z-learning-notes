<!-- translated-from: concepts/evaluating-long-running-agents.md @ e5a9f75e4998d4cf52743bc79dc9e2c111bc0766 -->
<a id="evaluating-long-running-agent-tasks"></a>

# 評估長時間執行的代理人任務

**課程來源：** [第 4 講：為什麼要重複同一個任務？](../lectures/04-tool-use.md#why-repeat-the-same-task-passk) | [第 5 講：編排與遙測](../lectures/05-frameworks-and-orchestration.md#part-5-orchestration-and-telemetry-pdf-pages-90-122) | [第 5 講：最佳實務與挑戰](../lectures/05-frameworks-and-orchestration.md#part-6-best-practices-and-challenges-pdf-pages-123-132)

<a id="the-question"></a>

## 問題

當代理人（agent）任務會重試（retry）、等待，或執行好幾個小時，評估（evaluation）除了最後一次嘗試是否成功之外，還應該計算什麼？

<a id="count-attempts-not-only-outcomes"></a>

## 計算嘗試次數，而不只是結果

在長時間執行的任務中，有兩種不同的東西會被重複，評估應該說清楚它計算的是哪一種。

- **活動重試**（activity retry）發生在一次執行之內。第 5 講的示範讓一個活動失敗兩次，第三次嘗試才成功，之後工作流程（workflow）完成（[PDF 第 107–111 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=107)）。重試政策設定了一個預算；備份示範最多允許五次嘗試（[PDF 第 101–104 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=101)）。重試有助於處理暫時性的失敗，但無法讓模型錯誤的詮釋變正確。
- **試驗**（trial）是從頭開始、完整執行一次任務，以評估的角度來看。[第 10 講的共同詞彙](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#a-shared-vocabulary)把試驗定義為「對任務的一次嘗試」（"attempt at a task"），因此同一個任務可以有好幾次試驗（[PDF 第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=42)）。第 4 講的 `pass@k` 與 `pass^k` 是針對 `k` 次這樣的試驗定義的（[PDF 第 64–65 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=64)）：`pass@k` 問的是是否至少有一次試驗成功，`pass^k` 問的是是否每一次都成功。一次試驗中的某個活動即使需要三次嘗試，只要該次執行在重試預算內完成，它仍然是一次成功的試驗。

因此，長時間執行的任務有三種不同的成功衡量：每個活動是否第一次嘗試就成功、該次執行是否在重試預算內最終成功，以及完整的執行在多次試驗之間是否能重複成功。在任務從頭再執行一次之前，一次執行中的最終成功對第三項衡量毫無說明力。

[第 15 講的重複試驗章節](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#part-5-handling-nondeterminism-pdf-pages-83-88)以彙整前的每個任務計數，形式化地定義了 `pass@k` 與 `pass^k`。[重複試驗的成功率與一致性](repeated-trial-success-and-consistency.md)提供了公式，以及有限樣本估計與假設母體機率之間的區別。把失敗回饋到下一次嘗試的適應性修復迴圈，與獨立的完整任務試驗是不同的協定。請報告哪些上下文（context）或狀態會被帶到下一次、環境如何重設，以及整個重試與選擇程序的成本。

重試也會改變一次執行的成本，以及它可能重複做兩次的事。對外部系統的寫入而言，除非寫入具有冪等性，否則重試可能重複產生副作用；請見[持久執行與重試](durable-execution-and-retries.md)。關於失敗的投影片把逾時、重試上限與執行預算，和軌跡（trace）與監控並列（[PDF 第 125 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=125)），而評估的投影片則把準確率、成本與延遲列為要針對自己的任務選擇的指標（[PDF 第 127–128 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=127)）。

**實務延伸：** 課程沒有為長時間執行的任務定義一組指標。套用這些投影片的一種方式，是為每個任務記錄：

| 衡量項目 | 它回答的問題 | 課程依據 |
| --- | --- | --- |
| 最終結果 | 任務最後是否處於正確的狀態？ | [評估工具使用](evaluating-tool-use.md)中的結果檢查 |
| 一次執行內的活動重試 | 每個活動需要幾次嘗試？是否有任何活動用完了重試預算？ | 重試政策與不穩定活動的示範（第 5 講，PDF 第 101–111 頁） |
| 跨試驗的可重複性 | 從頭開始的 `k` 次完整執行中，有幾次成功？ | `pass@k` 與 `pass^k` 的比較（第 4 講，PDF 第 64–65 頁） |
| 經過時間，包括等待 | 人在需要的時候，能否根據結果採取行動？ | 延遲（第 5 講，PDF 第 127–128 頁） |
| 所有嘗試的總成本 | 一次成功的結果花了多少成本？ | 成本與執行預算（PDF 第 125、127–128 頁） |
| 升級給人處理的次數及原因 | 任務多常被交給人處理？為什麼？ | 實務延伸：[結構化輸出與驗證](structured-output-and-validation.md)中的權限檢查；重試上限與執行預算（PDF 第 125 頁） |
| 重複的副作用 | 重試是否把同樣的東西寫了兩次？ | [持久執行與重試](durable-execution-and-retries.md)中的冪等性 |

<a id="telemetry-is-not-evaluation"></a>

## 遙測不等於評估

執行時間軸與追蹤工具會顯示活動順序、重試、等待、延遲與成本（[PDF 第 106–121 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=106)）。最後的回顧（[PDF 第 122 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=122)）涵蓋編排（orchestration）、可觀測性、軟體工程實務與建立評估；它並沒有對遙測做不到什麼下結論。[課堂筆記對這部分的解讀](../lectures/05-frameworks-and-orchestration.md#what-telemetry-shows)則得出一個結論：持久的編排與遙測，無法取代特定領域的驗證、人工核准或答案品質的評估。本頁把這個解讀當作實務上的綜合，而不是投影片上的主張。軌跡說明發生了什麼事；評估則判斷結果好不好。

[第 10 講結果投影片](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#results-with-receipts)上的範例收據，要求排行榜的「每一列都附上完整收據」（"FULL RECEIPTS FOR EVERY ROW"），並把一次試驗的狀態與獎勵（reward）放在不同欄位（[PDF 第 62 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=62)）。那次試驗的時間總計 1h 21m 21s，狀態是 Completed，但獎勵是 0.00。[基準測試任務與評估協定](benchmark-tasks-and-evaluation-protocols.md#a-stopping-rule-is-not-a-success-rule)把結束一次執行的條件，與為其工作評分的驗證器（verifier）分開。

**實務延伸：** 對無人值守的工作而言，一次執行可能依它自己的狀態回報成功，卻沒有產出任何有用的東西。檢查一項工作最後一次產出是什麼時候，並對每一條備援路徑發出警示，可以抓到執行成功率抓不到的失敗。

<a id="connection-to-practice"></a>

## 與實務的連結

以下是貢獻者在特定系統上的經驗，不是課程的結果：

- [非確定性代理人測試](../field-notes/testing-non-deterministic-agents.md#handling-non-determinism-repeated-runs--a-pass-rate-gate)筆記在部署到 dev 後把每個案例重複 5 次，部署到 prod 後重複 10 次，並以平均通過率作為關卡，對寫入外部系統的案例設定更嚴格的門檻。作者指出，平均通過率與 `pass^k` 不是同一種指標。
- [修 bug 代理人](../field-notes/bug-fixing-agent.md#tiered-confidence-and-handoff)只有在部署檢查通過時才會自行提交修正，較弱的證據則交回給人。在那裡，升級給人處理是一種設計好的結果，每一層的條件都說明了缺少哪些證據。
- [驗證關卡](../field-notes/agent-pipeline-verification-gates.md#layer-3-authority--who-is-allowed-to-say-done)筆記把每一項宣稱回報為已驗證、已完成但未驗證，或受阻，因此未完成的宣稱不會被回報為已完成。
- [個人代理人 OS](../field-notes/personal-agent-os-memory.md#lessons-and-trade-offs) 筆記描述了一些排程工作，它們持續載入了六個月卻沒有任何產出；還有一個通知工作，因為它的備援路徑沒有發出警示，在降級模式下執行了大約兩個月。
- [模糊的派送逾時](../field-notes/ambiguous-agent-dispatch-timeout.md#lessons-and-trade-offs)筆記重建了一次事件：呼叫端回報逾時，但同一個任務提示詞（prompt）卻在兩個重疊的代理人工作階段中執行，兩者都有工具活動；第二個工作階段是由什麼啟動的並未查證。作者區分了四種各自需要證據的狀態：請求已送出、執行者已接受、執行已推進或已終止，以及結果已送達目的地。用作者的話說：「送出成功不能證明已執行；等待失敗不能證明未被接受」（"a successful send does not certify execution; a failed wait does not certify non-acceptance"）。這篇筆記也沒有把兩個帶有工具呼叫的工作階段算作兩次副作用；外部結果仍未查證。

<a id="check-your-understanding"></a>

## 檢查你的理解

1. 一個工作流程的活動失敗了兩次，第三次嘗試才成功，然後該次執行完成。這次執行算是一次通過的試驗嗎？`pass@k` 與 `pass^k` 需要什麼才能對這個任務做出任何說明？除了「成功」之外，你會為這次執行記錄什麼？
2. 一個代理人把任務交給人處理，而不是自己完成。什麼時候這算是失敗？什麼時候是系統依設計運作？你需要記錄什麼才能分辨兩者？
3. 一個排程工作每天都回報執行成功，但它的輸出一週前就不再變化了。哪一項衡量能抓到這個問題？哪一項不能？
