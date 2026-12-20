<!-- translated-from: concepts/evaluating-tool-use.md @ ca3b7b0162eb85a6dba662b13abc2467ca4450f4 -->
<a id="evaluating-tool-use"></a>

# 評估工具使用

**課程來源：** [第 4 講：評估工具使用](../lectures/04-tool-use.md#part-5-evaluating-tool-use-pdf-pages-58-68) | [PDF 第 58–68 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=58)

**延伸課程來源：** [第 13 講：代理人基準測試](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#part-3-agent-benchmarks-task-definition-and-evaluation-protocol-pdf-pages-29-50) | [PDF 第 30–37 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=30)

<a id="the-question"></a>

## 問題

如果代理人（agent）給出一個看似合理的最終答案，我們要怎麼判斷它是否正確使用了工具（tool），並讓系統處於正確的狀態？

<a id="evaluate-at-several-levels"></a>

## 在多個層級上評估

| 層級 | 要檢查什麼 | 可能漏掉什麼 |
| --- | --- | --- |
| **呼叫** | 工具正確或不需要工具、介面真實存在、參數恰當。 | 後續的呼叫、違反政策的行為，以及最終結果。 |
| **軌跡** | 必要的證據、呼叫順序、錯誤、重試，以及核准關卡。 | 過程看似合理，最終狀態卻不正確。 |
| **結果** | 產生的資料庫或系統狀態，是否符合任務目標。 | 一個不安全的中間行動，碰巧最後仍得到正確狀態。 |
| **可重複性** | 同一個任務在重複試驗中是否成功，例如 `pass^k`。 | 是哪一步造成某次失敗。 |

課程中的基準測試（benchmark）各自強調不同層級。BFCL 包含函式呼叫比對，以及正確行為是不採取行動的任務。ToolBench / ToolEval 以自動化評估器評估較長的 API 使用解法。原始的 tau-bench 把最終資料庫狀態與標註好的目標比較，並重複試驗以揭露不一致的成功。沒有任何單一分數能證明這四個層級都健全；各基準測試的設定與限制，請見[課堂筆記](../lectures/04-tool-use.md#three-benchmarks-three-views-of-success)。

[第 5 講的結語建議](../lectures/05-frameworks-and-orchestration.md#evaluate-the-task-you-actually-have)把這個觀點延伸到工具呼叫之外：在最佳化工作流程（workflow）或執行框架（harness）之前，先選擇具代表性的任務與特定領域的指標。遙測顯示發生了什麼事，而評估（evaluation）判斷結果是否符合任務的要求。

在[第 10 講對單輪評估與代理人評估的比較](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#single-turn-versus-agent-evaluation)中，一個被要求撰寫 MCP 伺服器的代理人做了一連串工具呼叫（tool call），然後宣布「I did it!」，但分數來自檢查伺服器是否真的能運作的測試（[PDF 第 41 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=41)）。課程的[評分器比較](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#verifiers)在以程式碼為基礎的方法中，列出了結果驗證、檢查所用工具及其參數的工具呼叫驗證，以及分析回合數與 token 用量的對話紀錄分析（[PDF 第 50 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=50)）。前兩種方法對應上面的「結果」與「呼叫」層級。

<a id="from-tool-checks-to-a-benchmark-attempt"></a>

## 從工具檢查到一次基準測試嘗試

第 13 講把這些檢查放進一個互動式任務中：一段問題敘述、一個起始環境，以及一條驗證規則。交付成果或最終狀態提供結果層面的證據；軌跡（trajectory）可以揭露中間的違規，或解釋失敗的原因。光是正確的最終回應，不一定足以證明執行成功（[PDF 第 30–33 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=30)）。

[評估協定](benchmark-tasks-and-evaluation-protocols.md)也會規定嘗試次數、停止規則、工具、存取權限與預算。可重複性的衡量需要把這些條件說清楚。在一次執行內重試（retry）一個工具，和重複整個任務，是不同的操作；請見[評估長時間執行的代理人](evaluating-long-running-agents.md)。[不確定性與成本](evaluation-uncertainty-and-cost.md)有助於解讀最後的彙整分數。

<a id="choose-a-grader-for-each-evidence-level"></a>

## 為每個證據層級選擇評分器

[第 15 講的評分器比較](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#part-2-grader-types-pdf-pages-12-23)把可執行的檢查、人工判斷與模型判斷，和它們所檢視的證據區分開來。上面的層級描述的是要評估什麼，而不是必須由哪種評分器（grader）來評估：腳本可以檢視軌跡，模型或人也可以檢視最終產出物。

[評分器設計與證據](grader-design-and-evidence.md)涵蓋如何選擇標準、辨識偽陽性與偽陰性，以及組合多項檢查。[以模型進行評判](model-based-judging.md)說明評分準則的格式與主動檢視；[評審偏差與驗證](judge-biases-and-validation.md)則探討那些判定是否值得信任。對可重複性層級而言，[重複試驗的成功率與一致性](repeated-trial-success-and-consistency.md)提供了 `pass@k` 與 `pass^k` 的公式，且不會把平均通過率與所有嘗試皆成功的一致性混為一談。

<a id="connection-to-practice"></a>

## 與實務的連結

以下是關於執行時證據的**實務延伸**。一份有用的執行時軌跡，會記錄提議的工具與參數、驗證結果、實際的呼叫與結果、重試、核准決定，以及最終狀態。這有助於除錯與評估，也讓未經授權或重複的行動變得可見。寫入型工具的逾時需要特別小心：重試之前，先檢查第一次呼叫是否已經改變了狀態。[持久執行與重試](durable-execution-and-retries.md#activities-history-and-replay)涵蓋了針對這種情況的冪等寫入與穩定的去重鍵。對高風險行動而言，預覽與人工核准可以是預期軌跡的一部分。這些保護措施是設計上的選擇，不是基準測試提供的保證。

在[告警調查實務筆記](../field-notes/alert-investigation.md)中，當分析看起來有誤時，目前由人來檢視推理（reasoning）與工具呼叫。把有效的回饋轉成檢查證據、參數與最終分析的評估案例，是已規劃但尚未實作的工作。

[驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md)描述了一個程式開發流程，其中編排者（orchestrator）會自己重新執行建置、測試與突變檢查，而不是接受子代理人（subagent）回報的數字；而且只有在確認了被模擬的相依項目與收集到的測試數量之後，才能把一個測試回報為通過。這是貢獻者的經驗，不是課程的例子。

[OCR 到 ERP 實務筆記](../field-notes/ocr-to-erp-validation-gates.md)報告，在它的批次中最常被記錄的排除檢查，是在寫入前查詢某個貸項編號是否已存在於 ERP 資料表中；而同一份 PDF 在不同次執行之間格式會改變的欄位，則被從檢查中移除，而不是重試。這是貢獻者的經驗，不是基準測試的結果。

更多套用這些層級的實務筆記：

- [非確定性代理人測試筆記](../field-notes/testing-non-deterministic-agents.md#part-2-revisiting-it-through-the-four-level-framework--what-we-did-and-what-each-level-actually-signals)把一套測試對應到全部四個層級。作者把呼叫與軌跡層級建得最紮實，並以平均通過率關卡重複執行；結果層級最弱，因為沒有任何檢查把最終系統狀態與目標比較。它大部分的指標都是對照門檻的彙整分數，「不是逐項的保證」（"not per-item guarantees."）。
- [修 bug 代理人](../field-notes/bug-fixing-agent.md#what-i-learned)把檔案差異檢查視為軌跡層級的評估，把部署檢查視為結果層級的評估：「兩者都能抓到只看最終答案的檢查會漏掉的失敗。」（"Both catch failures that a final-answer-only check would miss."）
- [影片產出物實務筆記](../field-notes/agent-video-artifact-validation.md#failure-2-the-expected-cuts-passed-but-the-serialized-timeline-disagreed)描述了一項檢查核准了預定的剪輯點，但存檔的編輯器專案播放的卻是不同的素材。播放讓問題現形；檢視實際產生的專案檔，而不是預期的選取清單，才找到了原因。
- [兩階段路由實務筆記](../field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md#measured-production-impact)報告了變更前後的工具偽陽性率，也就是非預期的狀態變更呼叫。作者指出，這兩個數字來自不同的群組，並非配對比較。
- [模糊的派送逾時實務筆記](../field-notes/ambiguous-agent-dispatch-timeout.md#course-connections)把面向呼叫端的逾時放在一個邊界上，把兩個代理人工作階段的紀錄放在軌跡層級，而外部結果則仍未查證：「只依賴助理的最終陳述，就會漏掉重複執行。」（"Relying on the assistant's final statement alone would have missed the duplicate execution."）
- [遮蔽實務筆記](../field-notes/redaction-rules-and-downstream-extraction.md#course-connections)借用呼叫、軌跡與結果的區分，用於一個有兩條偵測路徑的文件處理流程：「偵測器的回應有助於解釋一項決定，而渲染後的文件才顯示實際隱藏了什麼。」（"a detector response helps explain a decision, while the rendered document shows what was actually hidden."）作者的合成失敗表把「偵測器選中了一個允許的地址」，與「選擇正確、但渲染後的遮罩仍把它蓋住」區分開來，並把擷取必要欄位視為一項獨立的結果檢查。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個代理人用有效的 JSON 呼叫了一個真實的工具，並回傳一份看似正確的摘要，但使用了錯誤的帳戶 ID。哪些評估層級能抓到這個錯誤？為什麼只看最終答案的檢查可能會漏掉它？
