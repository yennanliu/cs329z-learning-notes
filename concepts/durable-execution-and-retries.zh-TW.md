<!-- translated-from: concepts/durable-execution-and-retries.md @ 4329565a8cf9a7f70e965fb83ac4ada01eaaaa11 -->
<a id="durable-execution-and-retries"></a>

# 持久執行與重試

**課程來源：** [第 5 講：編排與遙測](../lectures/05-frameworks-and-orchestration.md#part-5-orchestration-and-telemetry-pdf-pages-90-122) | [PDF 第 95–117 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=95)

<a id="the-question"></a>

## 問題

一個多步驟的工作流程（workflow），要怎麼在呼叫失敗、worker 重新啟動或長時間等待之後存活下來，而不必重做每一個已完成的步驟？

<a id="activities-history-and-replay"></a>

## 活動、歷史與重播

課堂上的 Temporal 範例把**工作流程**和**活動（activity）** 分開：工作流程負責串接各個步驟並決定它們的順序，活動則執行可能失敗的工作，例如模型呼叫與寫入行事曆（[PDF 第 95–98 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=95)）。worker 負責執行任務，伺服器則保留佇列與執行歷史。如果一個 worker 停止了，另一個 worker 可以從那段歷史重建進度。

這種重建是**重播（replay）**，而不是要求把每一個外部行動（action）都重新執行一次。工作流程程式碼在重播時必須做出相同的排程決定；已完成活動的結果會從歷史中讀取。LLM 呼叫與外部 I/O 這類非確定性的工作，應該放在活動裡（[PDF 第 102 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=102)；[Temporal 的工作流程文件](https://docs.temporal.io/workflow-definition)）。

**重試（retry）** 解決的是另一個問題：活動本身失敗或逾時了。示範中，一個不穩定的表情符號選擇活動被反覆重試，直到第三次嘗試才成功（[PDF 第 107–111 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=107)）。重試並不會把一個糟糕的模型答案變好。對於會改變系統的活動，呼叫端可能不知道一次逾時的嘗試是否已經生效。請使用冪等（idempotent）的操作或穩定的去重鍵，讓重試不會產生重複的效果（[Temporal 的冪等性指引](https://docs.temporal.io/glossary#idempotency)）。

穩定的去重鍵讓執行寫入的服務能把每一次重試都辨識為同一個請求：它把鍵和它建立的事件一起記錄下來，當同一個鍵再次出現時，就回傳那個事件。保存在呼叫端的「已完成」旗標做不到這一點，因為當一次嘗試在行事曆已接受事件之後才逾時，這個旗標根本不會被寫入。投影片中重試 `add_to_calendar` 時沒有使用鍵（[PDF 第 101–102 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=101)）。本段與下面的範例描述的是從 Temporal 文件推導出的工程意涵，不是課堂上的主張。

<details>
<summary>範例：在課堂的行事曆活動中，鍵要放在哪裡</summary>

[Temporal 的 Activity 文件](https://docs.temporal.io/activity-definition#idempotency)指出，冪等鍵「是由你從 Activity 呼叫的那個服務來強制執行，而不是由 Activity 本身」（"are enforced by the service you are calling from your Activity, not by the Activity itself"），並建議結合 Workflow Run ID 與 Activity ID：它們在各次重試之間保持不變，但在不同的工作流程執行之間會不同。活動可以在不改變函式簽章的情況下建立這個鍵：

```python
@activity.defn
def add_to_calendar(details: dict, emoji: str) -> str:  # PDF page 101
    info = activity.info()
    key = f"{info.workflow_run_id}-{info.activity_id}"
    # idempotency_key is hypothetical: the slides do not show tinycal's API
    tinycal.add_event(**details, emoji=emoji, idempotency_key=key)
    return "added to calendar"
```

[PDF 第 102 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=102)中工作流程對 `add_to_calendar` 的呼叫不需要改變。在服務端，由行事曆（或一個負責寫入的包裝層）使用這個鍵。它必須在同一個步驟中檢查並記錄這個鍵，因為重試開始時，那次逾時的嘗試可能仍在執行：

```text
key already recorded -> do not write again; return the existing event
key not recorded     -> write the event and record the key
```

投影片並未顯示示範用的行事曆本身是否會去重。

</details>

[提醒範例（PDF 第 113–117 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=113)展示了一個**持久計時器（durable timer）**：worker 在等待期間停止，工作流程仍保持執行中，之後由一個 worker 接續，而不需要為了恢復狀態而重複已完成的模型呼叫。

<a id="connection-to-practice"></a>

## 與實務的連結

[警報調查工作流程](../field-notes/alert-investigation.md)會在執行改變系統的行動之前暫停，等待人工核准。這帶出兩個不同的設計問題：如何在重新啟動之後保留尚待處理的核准，以及如果執行在故障之前就已開始，如何避免重複執行某個行動。該實務筆記並未宣稱這個系統使用 Temporal；課堂的持久執行（durable execution）模型有助於框定這些問題。關於追蹤紀錄與結果的檢查，請參考[評估工具使用](evaluating-tool-use.md)；關於如何量測重試與復原是否有效，請參考[評估長時間執行的代理人任務](evaluating-long-running-agents.md)。

[模糊的派送逾時實務筆記](../field-notes/ambiguous-agent-dispatch-timeout.md#lessons-and-trade-offs)從呼叫端具體呈現了重複執行的疑慮：呼叫端回報了逾時，而同一個任務提示詞卻在兩個時間重疊的代理人工作階段中執行。作者無法確認是什麼啟動了第二個工作階段；它與逾時後重送之間的關聯「仍是一個假設」（"remains a hypothesis"）。作者把逾時視為「關於一個**等待邊界**的觀察，而不一定是關於邊界之外工作狀態的觀察」（"an observation about a **waiting boundary**, not necessarily about the state of work beyond it"），並提出使用穩定的操作識別，搭配一張可以單獨查詢的受理收據。該筆記把這標示為設計意涵，而不是該事件中的系統已實作的東西，並指出僅以提示詞文字去重，會擋掉刻意的重新執行。

[非確定性代理人測試實務筆記](../field-notes/testing-non-deterministic-agents.md#observability-two-telemetry-stacks-and-the-layer-i-never-wired-up)描述了一個模型包裝層：當呼叫回傳空白或格式錯誤的回合時，最多重試三次；作者把這兩種情況都當成伺服器端的隨機故障。空白回合「在每一層看起來都像成功」（"looks like success at every layer"），因此只有檢查回傳內容才能觸發這種重試。空白回合是單純重試的例外：作者把它們追溯到前一個函式呼叫回合，並回報原封不動地重新發出同一個呼叫時，大約 76% 的機率仍會回傳空白，因此讓包裝層改為重新產生那個函式呼叫回合，使空白率降到約 4%。該筆記並未描述持久執行引擎，但這個設計針對失敗的模型呼叫回答了本頁的問題：只有模型輸出會被重新產生，而「工具不會重新執行」（"the tool is not re-run"），它快取的回應會被重複使用。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個寫入行事曆的活動，在行事曆已接受事件之後、worker 收到確認之前逾時了。造成重複風險的會是工作流程重播，還是活動重試？你會在寫入行事曆的邊界上做什麼改變？
