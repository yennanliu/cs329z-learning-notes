<!-- translated-from: concepts/structured-output-and-validation.md @ 54ea0920a20a8680d88a747aae75162b7acf2c97 -->
<a id="structured-output-and-validation"></a>

# 結構化輸出與驗證

**課程來源：** [第 2 講：用於代理人的 LLM](../lectures/02-llms-for-builders.md#part-5-llms-for-agents-slides-149-173) | [PDF 第 151–159 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=151)

<a id="the-question"></a>

## 問題

如果模型回傳了一個有效的工具呼叫（tool call）或 JSON 物件，就可以放心使用嗎？

<a id="three-distinct-checks"></a>

## 三種不同的檢查

複合系統需要元件之間的**契約（contract）**：有哪些欄位、它們是什麼型別，以及每個欄位代表什麼意思。課堂上說明了幾種產生或選出結構化輸出的方式：[型別化的簽章](lm-programs-and-optimization.md#separate-the-contract-execution-and-objective)、受限解碼（constrained decoding），以及分類器（[PDF 第 153–158 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=153)）。它們並不是可以互相替代的保證。型別化的簽章描述期望的欄位；受限解碼可以在生成時強制格式；分類器則從定義好的標籤或候選項中做選擇。

在根據輸出採取行動之前，要把下面這些問題分開：

1. **形狀：** 程式能解析它嗎？它符合 schema 嗎？
2. **意義：** 在這個情境下，所選的行動與數值是否正當？數值欄位可能型別正確、數值卻錯誤。
3. **權限：** 即使數值有效，這個行動現在被允許執行嗎？有些行動需要人工核准的邊界。

[工具呼叫範例（PDF 第 159 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=159)說明了前兩種檢查的必要。第三種是針對該行動風險的系統設計選擇，不是 JSON schema 本身就能決定的事。[工具介面與執行邊界](tool-interfaces-and-execution-boundaries.md#separate-the-layers)把模型的工具呼叫請求，與負責檢查並執行它的宿主應用程式區分開來。

![示意的退款範例：一個 1,000 美元的退款工具呼叫通過了形狀與意義檢查，卻在權限檢查處等待，因為超過 500 美元的退款需要人工核准。](../resources/concepts-visualization/structured-output-and-validation.gif)

[第 4 講的 AST 檢查](../lectures/04-tool-use.md#check-the-calls-structure-not-just-its-appearance)顯示光是能解析還不夠：把呼叫的抽象語法樹與 API 目錄比對，可以檢查它是否使用了真實存在的介面以及必要的引數，因此一個呼叫可能是有效的 Python，卻仍然失敗（[PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=43)）。第 4 講用這種比對來在評估中量測幻覺；它不是在執行時期授權某個行動的檢查。


<a id="connection-to-practice"></a>

## 與實務的連結

在[警報調查系統](../field-notes/alert-investigation.md)中，調查節點會回傳該工作流程專屬的結構化輸出。一個程式化的驗證器（verifier）檢查提出的數值，接著工作流程把計畫呈現給一個人，並在程式化的執行節點改變系統之前等待核准。這是個人經驗，與課程範例分開。

[從 OCR 到 ERP 的實務筆記](../field-notes/ocr-to-erp-validation-gates.md)描述了一個擷取器，它回傳格式正確的欄位，卻沒有逐欄位的信心分數。服務端的程式碼為選定的金額推導出第二個數值，例如把支票上的國字金額轉成數字，用戶端程式碼再把其中一些與模型的數值比較；由機器人讀取的一個排除旗標決定權限，而一些被替換進去的佔位值通過了那個旗標，它們的警告只寫進了日誌。這是貢獻者在一次交付中的經驗，不是課程範例。

其他實務筆記也使用了同樣的三種檢查：

- [驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md#connections-to-the-course)事後把一條程式開發流水線的規則對應到形狀、意義與權限。一個測試必須先被證明會失敗（形狀），全部通過的測試套件被視為一個需要驗證的主張（意義），而主執行緒會重新驗證並提交，不接受子代理人（subagent）自行回報的數字（權限）。
- [修 bug 的代理人](../field-notes/bug-fixing-agent.md#tiered-confidence-and-handoff)只有在即時部署檢查通過時，才會在沒有人參與的情況下提交修正。即使一個修正在形狀與意義上看起來正確，證據的強度仍決定代理人是否可以自行行動。同一篇筆記也描述了一個意義層級的失敗：「代理人的輸出形狀正確，卻指向了錯誤的元件。」（"the agent's output had the right shape but pointed at the wrong component."）
- [Auditor 實務筆記](../field-notes/auditor-event-extraction.md#what-i-learned)檢查形狀，也部分檢查意義，例如 `fileid-123` 是檔案 ID，而不是長得很像的主機識別碼。它目前還沒有程式化的意義檢查：「一個欄位被填上，並不是所記錄的活動正確的證據。」（"A field being filled is not evidence that the recorded activity is correct."）
- [非確定性代理人測試筆記](../field-notes/testing-non-deterministic-agents.md#lessons-and-trade-offs)有執行時期的形狀檢查與人工確認關卡，「但沒有真正的意義關卡」（"but no real meaning gate."）。錯誤的帳號 ID 可能在執行時期通過，因為接地（grounding）只檢查敘述是否與工具的回應一致。
- [兩階段路由實務筆記](../field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md#2-heuristic-tool-exposure-vs-mutation-authorization)把「暴露工具」與「授權變更」分開。即使是筆記中的反例「我不想記帳」（拒絕記錄一筆支出），關鍵字規則也可能暴露記帳工具，因此會改變狀態的行動要等使用者確認預覽卡片。
- [失敗即關閉的記憶評論者實務筆記](../field-notes/fail-closed-memory-critic.md#lessons-and-trade-offs)讓記憶寫入必須通過一個評論者（critic），並提問：當評論者沒有回傳可用的判定時，應該允許什麼？「評論者是意義檢查；我的理解是，檢查失敗是第四種狀態，而決定它允許什麼，是一個權限問題。」（"The critic is a meaning check; my reading is that a failed check is a fourth state, and deciding what it permits is an authority question."）
- [hooks 與 skills 的實務筆記](../field-notes/hooks-as-guardrails-skills-as-advice.md#where-the-hook-sits-relative-to-a-tool-call)把一個程式開發代理人外掛中的兩條 hook 規則對應到意義與權限，並指出這個對應是作者的，不是課程的。外掛的機密掃描是在程式碼中完成的意義檢查，因為「一次寫入可能格式正確，卻仍包含不該被寫入的東西」（"a write can be well-formed and still contain something that must not be written"）；它的範圍很窄，因為只能辨認已知的金鑰格式，但它是確定性的。一個在 `DROP TABLE` 之前詢問使用者的 hook 則是權限檢查，它「把決定從模型移交給一個人」（"moves the decision from the model to a person."）。
- [模型評分器實務筆記](../field-notes/model-grader-verification.md)把這些檢查應用在評分器的回覆上。評分程式可以讀到每一個欄位，卻仍然為某個評分標準項目給出錯誤的分數。由人來決定哪些錯誤值得審查。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個工具呼叫的欄位與型別都正確，卻使用了錯誤的服務識別碼。是哪一種檢查失敗了？光靠人工核准，能取代對那個識別碼的程式化檢查嗎？
