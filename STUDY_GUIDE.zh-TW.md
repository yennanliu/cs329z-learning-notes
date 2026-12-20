<!-- translated-from: STUDY_GUIDE.md @ 44dc86c98833adbc4e244776e1a40858c060a1fc -->
<a id="study-guide"></a>

# 學習指南

這份指南建議你接下來讀什麼。有兩種入門方式：

- **[依序學一個主題](#learn-a-topic-in-order)。** 三條簡短的閱讀路線，從基礎開始，一次建立一個觀念。
- **[回答一個具體問題](#answer-a-specific-question)。** 十條路徑從你在建構代理人（agent）時可能遇到的問題出發，再比較真實案例。

一次讀一步，跳過你已經懂的部分，發現缺口時再回來。表格中的時間是閱讀加上回答問題的粗略估計，只供規劃參考。沒有固定的時間表。

這些順序是 wiki 編輯者選的，不是課程的官方順序。實務筆記（field notes）是貢獻者自己的經驗，每篇都會說明它呈現了什麼、沒有呈現什麼。依課程順序瀏覽所有課堂導讀，請用[索引](INDEX.md#lectures)。想和 AI 助理一起學習，請用 [AI 學習指南](LEARN_WITH_AGENT.md)。

<a id="learn-a-topic-in-order"></a>

## 依序學一個主題

| 目標 | 路線 | 時間 |
| --- | --- | --- |
| 了解模型、迴圈、工具與控制流程如何組合在一起 | [理解代理人如何運作](#understand-how-agents-work) | 約 1.5 小時 |
| 檢查結果、從失敗中恢復，並限制代理人能做的事 | [讓代理人更可靠](#make-an-agent-more-reliable) | 約 1 小時 |
| 了解檢索、上下文與記憶如何決定代理人知道什麼 | [管理代理人知道的事](#manage-what-an-agent-knows) | 約 2 小時 |

<a id="understand-how-agents-work"></a>

### 理解代理人如何運作

**適合從這裡開始，如果：** 你想在選擇框架之前先掌握基礎。知道什麼是 API 會有幫助。你不需要做過代理人。

![建議的閱讀順序：模型基礎、代理人迴圈、工具呼叫與控制流程。](resources/learning-roadmap-foundations.svg)

1. **從模型開始。** 閱讀[第 2 講：什麼是語言模型？](lectures/02-llms-for-builders.md#part-1-what-are-language-models-slides-6-23)模型會為每一個可能的下一個 token 給出機率。要選出一個 token 並生成文字，還需要什麼？繼續之前先做完那一部分的學習檢核。架構與訓練的章節可以晚點再看。
2. **追蹤一個迴圈。** 閱讀[第 1 講：代理人迴圈](lectures/01-introduction-to-agentic-systems.md#the-agent-loop-and-its-components)與[ReAct 與 CoT 的比較](lectures/01-introduction-to-agentic-systems.md#react-compared-with-chain-of-thought)。什麼樣的新觀察（observation）可能改變下一個行動（action）？想看一個真實的迴圈，可以執行[你的第一個代理人迴圈](examples/first-agent/README.md)。[腳本化的示範](examples/react-trace/README.md)不使用模型，呈現同樣的步驟。
3. **找出呼叫在哪裡執行。** 閱讀[第 4 講：一次工具呼叫裡發生了什麼？](lectures/04-tool-use.md#what-happens-in-a-tool-call)與[工具介面與執行邊界](concepts/tool-interfaces-and-execution-boundaries.md)。模型提出一個呼叫。誰執行它？誰可以拒絕它？
4. **找出由誰決定。** 閱讀[第 5 講：控制流程放在哪裡？](lectures/05-frameworks-and-orchestration.md#where-does-control-flow-live)與[工作流程與代理人](concepts/workflows-vs-agents.md)。接著閱讀[在正式環境的客服中選擇固定工作流程](field-notes/choosing-fixed-workflow-over-plan-first-agent.md)。貢獻者先部署了一個 ReAct 代理人，後來改用固定工作流程；曾考慮過先規劃（plan-first）的設計，但從未實作。提示詞與上下文同時也改變了，所以結果無法單獨呈現控制流程的影響。

**你應該能夠：** 追蹤一個迴圈，區分「提出呼叫」與「執行呼叫」，並說出每個決定是由程式還是模型做出的。框架的名稱不會告訴你由誰決定。

**下一步：** 想做實務比較，可以試試[工作流程還是模型決定](#workflow-or-model-decision)。想了解可能出什麼錯，請繼續可靠性路線。

<a id="make-an-agent-more-reliable"></a>

### 讓代理人更可靠

**適合從這裡開始，如果：** 你已經能追蹤一個代理人由模型呼叫與工具呼叫組成的迴圈。如果還不能，請從[第一條路線](#understand-how-agents-work)開始。練習時用一個想像的工作流程就夠了。

![建議的閱讀順序：結果檢查、產出物證據、恢復、執行政策與監督。](resources/learning-roadmap-reliability.svg)

1. **在代理人的回報之外定義成功。** 閱讀[第 13 講：任務設定](lectures/13-evaluation-fundamentals-and-benchmark-design.md#task-formulation-request-environment-and-verification)與[評分器設計與證據](concepts/grader-design-and-evidence.md)。對每一項需求，哪個檔案、狀態或其他結果能證明它已經達成？
2. **看一個失準的成功訊號。** 閱讀[影片產出物驗證](field-notes/agent-video-artifact-validation.md)。計畫說了什麼、存下來的是什麼、播放出來的又是什麼？這是一個人遇到的事件，不代表這種錯誤發生的頻率。
3. **恢復時不重複副作用。** 閱讀[第 5 講：重試與等待](lectures/05-frameworks-and-orchestration.md#retries-and-waits-solve-different-failures)與[持久執行與重試](concepts/durable-execution-and-retries.md)。你要怎麼區分一個失敗的操作，和一個已經完成但回應遺失的操作？
4. **限制代理人能做什麼、能分享什麼。** 閱讀[第 17 講：威脅建模](lectures/17-safety-and-risks.md#threat-modeling-four-questions-before-choosing-an-evaluation)與[控制流與資料流防禦](concepts/control-flow-and-data-flow-defenses.md)。把它們和[程式開發代理人的最小權限](field-notes/least-privilege-for-a-coding-agent.md)比較：指示、指令模式檢查與移除憑證各自限制了什麼？其中的事件都是意外，所以無法說明這套設定面對蓄意攻擊時能撐多久。
5. **把偵測連到行動。** 閱讀[執行期監控與監督](concepts/runtime-monitoring-and-oversight.md)。如果偵測器或某個人標記出問題，系統能在行動發生前停下來嗎？當做決定所需的證據缺失時，應該怎麼處理？

**你應該能夠：** 說明結果檢查、恢復規則與權限檢查各自呈現什麼、遺漏什麼，以及系統的哪個部分會停止或暫停一個行動。走完這條路線不代表代理人已經可以上線。

**下一步：** 依你發現的缺口，選擇[呼叫成功但結果錯誤](#successful-calls-and-wrong-outcomes)、[工具失敗與恢復](#tool-failure-and-recovery)或[執行前的核准](#approval-before-execution)。

<a id="manage-what-an-agent-knows"></a>

### 管理代理人知道的事

**適合從這裡開始，如果：** 你能分辨模型目前輸入裡有什麼，和存放在外部工具與儲存空間裡的東西。關於迴圈本身，請從[第一條路線](#understand-how-agents-work)開始。

![建議的閱讀順序：檢索、上下文選擇、記憶載入、載入證據，以及適當使用。](resources/learning-roadmap-information.svg)

1. **把找到證據和使用證據分開。** 閱讀[第 3 講：為什麼需要 RAG，以及管線如何運作](lectures/03-rag-and-agents.md#part-1-why-rag-and-how-the-pipeline-works-slides-9-22)，搭配[檢索評估與依據](concepts/retrieval-evaluation-and-grounding.md)。重點放在管線概覽與失敗診斷：來源存在嗎？有被檢索到嗎？它支持答案嗎？訓練相關的數學可以等需要時再看。
2. **檢查什麼會進到下一次模型呼叫。** 閱讀[第 6 講：上下文管理](lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75)與[上下文工程](concepts/context-engineering.md)。當上下文被裁減或摘要時，哪些指示與證據必須保留下來？token 比較少，本身並不會讓上下文變得更好。
3. **區分儲存與可用的記憶。** 閱讀[第 7 講：為什麼代理人需要記憶](lectures/07-agent-memory-architectures.md#part-1-why-agents-need-memory-pdf-pages-8-13)與[儲存的歷史與模型上下文](concepts/stored-history-and-model-context.md)。一個儲存的事實要出現在之後的提示詞裡，必須發生什麼事？
4. **跟著一次真實的調查。** 閱讀[個人代理人作業系統的記憶](field-notes/personal-agent-os-memory.md)。哪些證據支持作者關於「載入了什麼」的結論？為什麼檔案讀取次數需要修正？這只是一套設定，不能代表所有記憶系統。
5. **問問這些資訊該不該被使用。** 閱讀[適當使用個人記憶](concepts/appropriate-use-of-personal-memory.md)。一個被記住的事實可能過時、出於猜測、不相關或屬於隱私，即使它確實送到了模型面前。

**你應該能夠：** 分辨缺少來源、檢索失敗、缺少上下文，以及證據不足以支持的結論，並說出什麼證據能顯示發生的是哪一種。

**下一步：** 選擇[診斷缺失的證據](#diagnosing-missing-evidence)、[選擇性上下文](#selective-context)或[上下文與記憶](#context-and-memory)。想看檢索的原始碼研究，[RAGFlow 實務筆記](field-notes/ragflow-hybrid-retrieval.md)追蹤了篩選與排序；它沒有測量實際部署中的品質。

<a id="answer-a-specific-question"></a>

## 回答一個具體問題

選一個最接近你的問題。每條路徑都會點出要注意的區別、連結一篇課堂導讀或概念頁，並依閱讀順序列出兩到三個案例。先讀概念與第一個案例，等你能說出第一個案例呈現了什麼、留下了什麼未解之處，再打開下一個案例。每條路徑的最後是**套用看看**，一個針對你自己的系統或想像中系統的練習。

不同案例支持不同種類的結論：第一手經驗、原始碼研究與小型實驗各自呈現不同的事。每個案例都保留貢獻者的署名，並說明其限制。這份選擇不是對貢獻者的排名。想瀏覽所有實務筆記，請用[完整目錄](INDEX.md#field-notes)。

| 你的問題 | 路徑 | 時間 |
| --- | --- | --- |
| 代理人怎麼知道什麼時候該停止？ | [停止與完成](#stopping-and-completion) | 約 45 分鐘 |
| 對於有重大後果的行動，要怎麼要求人工核准？ | [執行前的核准](#approval-before-execution) | 約 45 分鐘 |
| 工具一直失敗：該重試、停止還是回報？ | [工具失敗與恢復](#tool-failure-and-recovery) | 約 45 分鐘 |
| 代理人什麼時候該停止自主行動，把決定交還給人？ | [把控制權交還給人](#returning-control-to-a-person) | 約 1.5 小時 |
| 什麼時候該由程式固定工作流程，什麼時候該讓模型選擇？ | [工作流程還是模型決定](#workflow-or-model-decision) | 約 1 小時 |
| 規則寫在技能（skill）裡，為什麼代理人沒有遵守？ | [技能載入與強制執行](#skill-loading-and-enforcement) | 約 1.5 小時 |
| 工具呼叫成功了，為什麼結果還是錯的？ | [呼叫成功但結果錯誤](#successful-calls-and-wrong-outcomes) | 約 1 小時 |
| 代理人找不到資料：是哪一層出了問題？ | [診斷缺失的證據](#diagnosing-missing-evidence) | 約 1.5 小時 |
| 要怎麼提供足夠的上下文，又不必載入整個 repository？ | [選擇性上下文](#selective-context) | 約 45 分鐘 |
| 我對提示詞或技能的修改真的改善了行為嗎？ | [檢查一項改進](#checking-an-improvement) | 約 45 分鐘 |

<a id="stopping-and-completion"></a>

### 停止與完成

**區分：** 模型的一個回合結束、任務達到驗收標準，以及預算或迭代上限結束了這次嘗試。控制邊界請參考[代理人執行框架設計](concepts/agent-harness-design.md)。這些案例談的是任務層級的停止；它們不是某個供應商 API 迴圈的參考資料。

1. [Gemini LangGraph 研究迴圈](field-notes/gemini-langgraph-research-agent.md#what-the-code-does)：一份固定版本原始碼研究，區分了由模型判斷的「足夠」與由程式強制的迴圈上限。達到上限時，可能在證據仍有缺漏的情況下就產出最終答案。
2. [影片產出物驗證](field-notes/agent-video-artifact-validation.md#lessons-and-trade-offs)：一個第一手事件，檢查存下來的產出物與實際播放，而不是把計畫或成功的呼叫當成完成。
3. [失敗即關閉（fail-closed）的記憶評論者](field-notes/fail-closed-memory-critic.md#lessons-and-trade-offs)：一個事件與一個小型實驗說明，為什麼用「預設核准」來結束評估者迴圈是不安全的。其中建議的重試／升級政策並不是經過測量的恢復實作。

**套用看看：** 為「已驗證完成」、「預算用盡」與「驗證受阻」分別定義結果。什麼證據能確立任務已完成？想做更長的比較，請用[檢查與結果](#checks-and-outcomes)。

<a id="approval-before-execution"></a>

### 執行前的核准

**區分：** 模型提出一個行動、有效的參數值，以及一個經過授權的操作。從[結構化輸出與驗證](concepts/structured-output-and-validation.md#three-distinct-checks)開始。

1. [有界的警報調查](field-notes/alert-investigation.md#approach-and-evidence)：已部署的工作流程會驗證提出的值、暫停等待人工核准，之後才執行一個由程式控制的執行節點。參數有效並不代表這項建議是恰當的。
2. [程式開發代理人的最小權限](field-notes/least-privilege-for-a-coding-agent.md#lessons-and-trade-offs)：第一手事件對比了指示、指令模式檢查與移除憑證。對某一種指令形式設下的關卡，無法涵蓋通往同一個行動的所有路徑。

**套用看看：** 假設一筆超過門檻的退款需要主管核准，指出程式會在哪裡、於執行前檢查金額、核准者的權限，以及對「這個確切提出的行動」的核准。列出其他也必須強制執行同一規則的執行路徑。這是一個遷移練習，不是這兩篇筆記中任何一篇實作過的退款系統。接著繼續[控制與權限](#control-and-authority)。

<a id="tool-failure-and-recovery"></a>

### 工具失敗與恢復

**區分：** 合理的空結果、被拒絕的存取、暫時性的失敗，以及執行狀態不明的操作。恢復的語意請參考[持久執行與重試](concepts/durable-execution-and-retries.md)。

1. [靜默的資料補充失敗](field-notes/silent-failures-in-a-bug-fixing-pipeline.md#the-turning-point-a-path-that-reports-errors)：一個第一手的權限事件，回傳了成功卻沒有資料。代理人無法從介面隱藏的錯誤中正確恢復。
2. [不明確的派送逾時](field-notes/ambiguous-agent-dispatch-timeout.md#lessons-and-trade-offs)：一個重建的事件確認了重複執行，但重試在其中的因果角色仍是假設。它提出的恢復方式是在重試前先比對操作識別與持久狀態；光是逾時並不能證明什麼都沒執行。
3. [失敗即關閉的記憶評論者](field-notes/fail-closed-memory-critic.md#lessons-and-trade-offs)：無法使用的評估者輸出需要自己的狀態，而不是捏造一個通過的判定。

**套用看看：** 針對每一類錯誤，說明工具必須回報什麼、重試是否有幫助，以及什麼會結束恢復。對有副作用的操作，說明你會如何避免重複執行。這些案例沒有提供通用的錯誤分類，也沒有經過測試的「三次失敗」門檻。

<a id="returning-control-to-a-person"></a>

### 把控制權交還給人

**區分：** 核准一個已經提出的行動，以及系統無法為下一步提出可靠理由的情況。從[代理人執行框架設計](concepts/agent-harness-design.md)開始；這個問題除了客服之外，也適用於程式開發、維運與資料工作流程。

1. [有界的警報調查](field-notes/alert-investigation.md#limits-and-open-questions)：一個第一手經驗，顯示即使有值驗證與技能指示，建議仍然過度自信。其中提出的「有證據支持的行動或有條件的交接」測試尚未實作。
2. [程式開發代理人的驗證關卡](field-notes/agent-pipeline-verification-gates.md)：一個第一手的分階段工作流程，保留未解決的問題、負責人，以及已驗證／未驗證／受阻的主張，而不是默默把缺少的決定當成已經定案。它不是對交接成效的對照評估。
3. [審查—修正迴圈的停止條件](field-notes/review-fix-loop-stop-condition.md#each-stop-ended-with-my-decision)：一個關於代理人審查迴圈的第一手經驗。在後來採用的進度規則下，只要有一輪阻擋性問題的數量沒有下降，就要先檢驗前提並擬定新計畫，才能進行下一次修正；連續兩輪如此，或在第 5 輪仍有阻擋性問題，就會停止這個項目，把下一步交給貢獻者決定。上限結束了迴圈，卻沒有證明工作已經完成。這些規則是在事後修改的，不是在對照比較中改的。

**套用看看：** 定義可觀察的交還控制權的理由，例如人明確提出要求、政策沒有涵蓋的情況、缺少必要的證據，或反覆沒有進展。說明交接時要附上哪些發現、嘗試過的行動與未解決的決定。這些是有待測試的候選政策，不是從案例中歸納出來的既定觸發條件；光靠模型的信心並不能填補它們的證據缺口。

<a id="workflow-or-model-decision"></a>

### 工作流程還是模型決定

**區分：** 由程式選擇允許的下一步，以及由模型提供判斷、再由程式使用。從[工作流程與代理人](concepts/workflows-vs-agents.md)開始。

1. [有界的警報調查](field-notes/alert-investigation.md#approach-and-evidence)：已知的警報到技能對應、規定的檢查、參數處理與核准都仍由程式控制；模型負責解讀證據。
2. [Gemini LangGraph 研究迴圈](field-notes/gemini-langgraph-research-agent.md#what-the-code-does)：模型產生的查詢與「是否足夠」的判斷，會影響一個由程式定義的搜尋迴圈。這是原始碼檢視，不是與警報系統的部署比較。
3. [固定工作流程還是模型決定](field-notes/fixed-workflow-or-model-decision.md#lessons-and-trade-offs)：一個第一手經驗，描述步驟在程式與模型之間移動。取決於使用者意圖的步驟移到了模型；寫入動作及其周圍的檢查留在程式裡；而程式發出的提醒並沒有移動決定權。後來的一個實驗移除了模型周圍十組檢查中的大部分、提高了上限，同時也換了模型，所以無法看出是哪一項改變起了作用。

**套用看看：** 挑一個分支決定。哪些輸入與規則是事先已知的？哪些需要判斷？哪些模型輸出需要驗證？使用同一個框架，不代表決定者也相同。接著繼續[控制與權限](#control-and-authority)。

<a id="skill-loading-and-enforcement"></a>

### 技能載入與強制執行

**區分：** 技能存在、被選中、進入上下文、被遵守，以及其限制被強制執行。參考[上下文工程](concepts/context-engineering.md)與[工具介面與執行邊界](concepts/tool-interfaces-and-execution-boundaries.md#where-agent-skills-fit)。

1. [hooks 與技能](field-notes/hooks-as-guardrails-skills-as-advice.md)：貢獻者模擬的新手執行中，有一個技能沒有被載入；之後重新執行前，修改了兩處路由文字。由宿主執行的 hooks 強制的是不同的邊界，也有明確的缺口與宿主之間的差異。
2. [有界的警報調查](field-notes/alert-investigation.md#lessons-and-trade-offs)：即使載入了整個符合的技能，也不保證能正確推導參數或套用每一個條件。把已知的值往下傳是一項設計觀察，不是經過測量的改進。
3. [個人代理人作業系統的記憶](field-notes/personal-agent-os-memory.md)：貢獻者檢查了預期的檔案是否真的被讀取，並修正了誤導人的次數統計。光是儲存或提到檔名，並不能確立它被使用了。

**套用看看：** 選一個被漏掉的指示，分別追蹤選擇、載入、解讀與強制執行。什麼觀察能定位失敗發生在哪裡？接著繼續[上下文與記憶](#context-and-memory)。

<a id="successful-calls-and-wrong-outcomes"></a>

### 呼叫成功但結果錯誤

**區分：** 工具回應成功、預期的狀態改變，以及最終結果被接受。參考[評估工具使用](concepts/evaluating-tool-use.md#evaluate-at-several-levels)。

1. [影片產出物驗證](field-notes/agent-video-artifact-validation.md#lessons-and-trade-offs)：核准的剪輯計畫、存下來的時間軸與播放出來的影片，需要不同的檢查。
2. [靜默的資料補充失敗](field-notes/silent-failures-in-a-bug-fixing-pipeline.md#lessons-and-trade-offs)：一條管線持續產出修正草稿，而它的上下文補充步驟卻默默地無法存取所需的日誌。
3. [代理人撰寫的標準答案](field-notes/agent-written-answer-keys.md#testing-one-proposed-fix)：一個小型的建構實驗顯示，只看輸出的評分器接受了沒有改動的重構練習；額外的檢查涵蓋了不同的需求，但沒有證明普遍的正確性。

**套用看看：** 說出一個你目前的成功訊號可能錯誤接受的結果。什麼樣獨立的回讀或針對需求的檢查能揭露它？接著繼續[檢查與結果](#checks-and-outcomes)。

<a id="diagnosing-missing-evidence"></a>

### 診斷缺失的證據

**區分：** 無法取得的來源資料、無法讀取的資料、缺少的候選項、不佳的排序，以及從未送到模型面前的證據。從[檢索評估與依據](concepts/retrieval-evaluation-and-grounding.md)開始。

1. [靜默的資料補充失敗](field-notes/silent-failures-in-a-bug-fixing-pipeline.md#the-turning-point-a-path-that-reports-errors)：一個實際的存取失敗看起來像是「沒有符合的結果」；改變查詢路徑後才揭露了權限錯誤。
2. [RAGFlow 檢索](field-notes/ragflow-hybrid-retrieval.md)：一份固定版本原始碼研究，獨立於答案生成之外，追蹤篩選、候選檢索、排序與檢索測試設定。它沒有回報部署環境中的品質實驗。
3. [個人代理人作業系統的記憶](field-notes/personal-agent-os-memory.md)：即使儲存的內容可以取得，也不一定會被載入；關於讀取與上下文注入的證據也有它自己的限制。

**套用看看：** 選擇你能測試的最早邊界，以及一個針對它、答案已知的探測。什麼結果能讓你有理由去調查下一層，而不是重複同樣的搜尋？接著繼續[檢索與停止](#retrieval-and-stopping)。

<a id="selective-context"></a>

### 選擇性上下文

**區分：** 發現相關資料、在對的時間載入它，以及確認必要的證據在選擇後仍然保留。從[上下文工程](concepts/context-engineering.md)開始。

1. [OpenWrt 目錄選擇](field-notes/openwrt-directory-selection.md#approach-and-evidence)：一個第一手除錯案例，使用目錄範圍指示與摘要來縮小調查範圍；它沒有回報對照的 token 或準確度比較，而且靜態的排除規則在其他任務中可能會漏掉相關資料。
2. [技能分層](field-notes/skill-layering.md#after-each-layer-has-a-separate-responsibility)：一個文件結構比較，區分了入口、階段與方法。它提出了選擇性載入，但沒有測量代理人實際的讀取情形或任務品質。
3. [繼承的 CLI 設定](field-notes/cli-calls-inherit-user-config.md#lessons-and-trade-offs)：一個第一手調查發現，宿主加入的個人上下文並沒有出現在應用程式的提示詞日誌中。只檢查你刻意選擇的上下文，可能會漏掉模型實際收到的內容。

**套用看看：** 定義最小的入口上下文、需要載入更多內容的訊號，以及一個確認選擇沒有隱藏必要證據的檢查。不要假設檔案更多或 token 更少本身就證明上下文更好。接著繼續[上下文與記憶](#context-and-memory)。

<a id="checking-an-improvement"></a>

### 檢查一項改進

**區分：** 改變了指示、改變了測量方式，以及在可比較的任務上行為真的改善。參考[以回饋為依據的修正](concepts/feedback-grounded-revision.md)。

1. [植入缺陷的審查測試](field-notes/code-review-rules-planted-defects.md#lessons-and-trade-offs)：一個小型的測試案例比較，區分了發現的分派、重複發現的減少，以及尚未證實的召回率提升。
2. [抽取分數與變動的標準答案](field-notes/extraction-scores-and-changing-ground-truth.md#lessons-and-trade-offs)：私有參考表的審查發現，預期值混雜了來源事實、業務預設值與外部紀錄。一個看似是模型的錯誤，可能反而需要修正標籤或釐清任務。
3. [Tax AI 的改進迴圈](field-notes/tax-ai-feedback-driven-improvement.md)：一個公開的工程案例，把實務人員的修正連結到經過審查的發現、候選修改與評估。它是外部的說法，不是對其回報結果的重現。

**套用看看：** 保留一個失敗的案例，定義預期行為，並用相同的任務與評分政策比較修改前後，搭配回歸案例或保留（held-out）案例。回報哪些改善了、哪些仍未經測試。接著繼續[回饋與改進](#feedback-and-improvement)。

<a id="extended-comparisons"></a>

## 延伸比較

這些較長的順序是選讀的。在你處理完一個聚焦的問題之後，可以用它們做更廣泛的比較。

| 學習重點 | 順序 | 時間 |
| --- | --- | --- |
| 呼叫、檢查與實際的任務成功 | [檢查與結果](#checks-and-outcomes) | 約 1 小時 |
| 什麼進入了上下文、什麼被信任 | [上下文與記憶](#context-and-memory) | 約 1.5 小時 |
| 證據的發現與搜尋迴圈的限制 | [檢索與停止](#retrieval-and-stopping) | 約 1 小時 |
| 決定者與執行邊界 | [控制與權限](#control-and-authority) | 約 5 小時 |
| 回饋、評估與發布決策 | [回饋與改進](#feedback-and-improvement) | 約 3.5 小時 |

<a id="checks-and-outcomes"></a>

### 檢查與結果

**課程起點：** [第 10 講：驗證器](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#verifiers)、[第 12 講：任務驗證](lectures/12-data-selection-and-quality.md#codemidas-validate-generated-coding-environments-by-running-them)與[第 13 講：任務設定](lectures/13-evaluation-fundamentals-and-benchmark-design.md#task-formulation-request-environment-and-verification)。用[評估工具使用](concepts/evaluating-tool-use.md#evaluate-at-several-levels)來區分呼叫、軌跡、結果與可重複性。

| 依此順序閱讀 | 要檢視什麼 | 繼續之前要回答的問題 |
| --- | --- | --- |
| [代理人撰寫的標準答案](field-notes/agent-written-answer-keys.md#testing-one-proposed-fix) | 一個私人家教專案與一個小型建構實驗：只看輸出的評分接受了沒有改動的重構練習；結構檢查與額外輸入則抓到了不同的錯誤提交。 | 原本的檢查缺少了哪一項需求？新的控制仍然無法證明什麼？ |
| [影片產出物驗證](field-notes/agent-video-artifact-validation.md#lessons-and-trade-offs) | 一個第一手事件，區分了核准的剪輯計畫、存下來的時間軸與實際播放。 | 為什麼計畫可能是對的，產出物或觀看體驗卻是錯的？ |
| [抽取分數與變動的標準答案](field-notes/extraction-scores-and-changing-ground-truth.md#lessons-and-trade-offs) | 私有參考表的審查發現，文件事實、業務預設值與外部紀錄混進了預期值。 | 什麼時候應該修正標籤、釐清任務或提供其他來源，而不是更換模型？ |

**套用看看：** 在你自己的系統裡挑一項需求。寫下能確立它的證據、目前的檢查可能接受的一個不完整結果，以及一個應該失敗的控制案例。用假想的系統也可以。

<a id="context-and-memory"></a>

### 上下文與記憶

**課程起點：** [第 2 講：上下文工程](lectures/02-llms-for-builders.md#context-engineering-choosing-what-the-model-sees)、[第 6 講：上下文管理](lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75)與[第 7 講：評估記憶](lectures/07-agent-memory-architectures.md#what-should-a-memory-evaluation-test)，接著是第 7 講關於[診斷記憶失敗的實務延伸](lectures/07-agent-memory-architectures.md#practical-extension-diagnose-where-a-memory-failure-occurred)。從[儲存的歷史與模型上下文](concepts/stored-history-and-model-context.md)開始。

| 依此順序閱讀 | 要檢視什麼 | 繼續之前要回答的問題 |
| --- | --- | --- |
| [個人代理人作業系統的記憶](field-notes/personal-agent-os-memory.md) | 一個第一手調查發現，預期中的自動載入並沒有發生；這篇筆記也說明了它的限制，以及對讀取次數的修正。 | 什麼能顯示內容確實送到了模型？為什麼檔案讀取次數可能漏掉一次注入？ |
| [繼承的 CLI 設定](field-notes/cli-calls-inherit-user-config.md#lessons-and-trade-offs) | 在這個私人開發環境中，CLI 加入了應用程式自己的提示詞日誌沒有顯示的個人設定。 | 即使應用程式的提示詞很小，還有哪些不想要的上下文可能經由宿主進入？ |
| [核准一項記憶修正](field-notes/inferred-attribution-in-durable-memory.md#lessons-and-trade-offs) | 一個第一手的修正事件：授權一整批修改並沒有驗證一個推論出來的行為者，而結構性關卡也無法確立語意上的正確性。 | 一旦上下文送達，哪些主張是觀察、推論，或是逐項驗證過的修正？ |

**套用看看：** 追蹤一個事實從來源經過儲存、載入到解讀的過程。標出你在每個邊界能觀察到什麼，以及你的知識在哪裡結束。不要只因為內容被儲存或檔案被提到，就推論它被使用了。

<a id="retrieval-and-stopping"></a>

### 檢索與停止

**課程起點：** [第 3 講：檢索、排序與測量](lectures/03-rag-and-agents.md#part-3-retrieval-ranking-and-measurement-pdf-pages-40-54)。參考[檢索評估與依據](concepts/retrieval-evaluation-and-grounding.md)與[代理式檢索與停止](concepts/agentic-retrieval-and-stopping.md)。

| 依此順序閱讀 | 要檢視什麼 | 繼續之前要回答的問題 |
| --- | --- | --- |
| [RAGFlow 檢索](field-notes/ragflow-hybrid-retrieval.md) | 一份固定版本原始碼研究，不是部署實驗：把篩選、候選檢索、排序與檢索測試設定和生成分開檢視。 | 一個需要的區塊可能在哪裡消失？哪些設定真的會進入部署的流程？ |
| [Gemini LangGraph 研究迴圈](field-notes/gemini-langgraph-research-agent.md#what-the-code-does) | 另一份固定版本原始碼研究：模型的判斷會影響一個由程式定義、有硬性上限的搜尋迴圈；其中提出的品質測試不是測量結果。 | 達到迴圈上限能確立證據已經足夠嗎？最終答案應該揭露什麼？ |
| [靜默的資料補充失敗](field-notes/silent-failures-in-a-bug-fixing-pipeline.md#the-turning-point-a-path-that-reports-errors) | 一個第一手的權限事件，讓無法存取的日誌看起來像一般的空結果。 | 在調整檢索或要模型再搜尋一次之前，你要怎麼區分「沒有證據」與「無法讀取證據」？ |

**套用看看：** 面對一個缺失的答案，選擇要先檢查的邊界：來源是否可取得／可存取、索引、候選檢索、排序、解讀或停止。說明什麼觀察會讓你轉向下一個邊界。

<a id="control-and-authority"></a>

### 控制與權限

**課程起點：** [第 1 講：複合系統](lectures/01-introduction-to-agentic-systems.md#compound-systems-and-control)、[第 4 講：工具使用](lectures/04-tool-use.md)與[第 8 講：多代理人系統](lectures/08-multi-agent-systems.md)。從[工作流程與代理人](concepts/workflows-vs-agents.md)與[結構化輸出與驗證](concepts/structured-output-and-validation.md#three-distinct-checks)開始。

從安全的角度來看，請繼續閱讀[第 17 講：從設計著手的防禦](lectures/17-safety-and-risks.md#part-5-defense-by-design-pdf-pages-50-62)與[控制流與資料流防禦](concepts/control-flow-and-data-flow-defenses.md)。用[執行期監控與監督](concepts/runtime-monitoring-and-oversight.md)來問：審查者能觀察到什麼、能阻止什麼。下面的案例說明的是執行與審查的邊界；它們不是能抵抗該講中注入或共謀攻擊的證據。

| 依此順序閱讀 | 要檢視什麼 | 繼續之前要回答的問題 |
| --- | --- | --- |
| [有界的警報調查](field-notes/alert-investigation.md) | 第一手實務：程式掌管已知的路由與值；模型解讀證據；系統變更需要人工核准。它的回饋到評估迴圈還在規劃中。 | 哪些決定是固定的？哪些需要判斷？參數驗證器無法確立什麼？ |
| [hooks 與技能](field-notes/hooks-as-guardrails-skills-as-advice.md#lessons-and-trade-offs) | 一位貢獻者的外掛測試，區分了由模型載入的建議與由宿主執行的關卡；新手情境是模擬的，而且各宿主的能力不同。 | 一條規則的哪個部分是被強制執行的、只是提供給上下文的，或是留給人工核准的？ |
| [程式開發代理人的驗證關卡](field-notes/agent-pipeline-verification-gates.md) | 分階段管線、重新驗證，以及分開的已驗證／未驗證狀態的第一手經驗；沒有對關卡成效的對照比較。 | 誰產出產出物？誰檢查它？當驗證無法完成時會發生什麼事？ |

**套用看看：** 把一個有重大後果的行動，從提出、值驗證、授權、執行到回讀整個對應出來。說出每一步的決定者。哪一項缺少的控制，是再加一條技能指示也無法補上的？

<details>
<summary>試試報告分享練習</summary>

一個代理人查詢內部資料、草擬一份報告，並提議用電子郵件寄出。收件地址的格式正確。在寄出之前，系統還應該檢查什麼？

![代理人提出一份報告與一位收件人。政策檢查會評估可信的身分、資料範圍與收件人權限。允許就寄出，拒絕就封鎖，暫停則等待缺少的授權被解決。](resources/policy-before-send.svg)

1. 閱讀[第 17 講的隱私討論](lectures/17-safety-and-risks.md#privacy-leakage-access-does-not-establish-permission-to-share)，了解讀取資料與分享資料的區別。
2. 決定程式化的檢查需要知道哪些關於已驗證使用者、報告資料與收件人的資訊。找出每一條需要套用這項檢查的寄送路徑。
3. 用三個情境測試你的設計：一個有效但未獲授權的地址、一份結合了不同分享限制資料的報告，以及無法取得政策資訊。決定什麼時候要暫停，以及誰可以解決缺少的授權。

這是一個假想的練習。

</details>

<a id="feedback-and-improvement"></a>

### 回饋與改進

**課程起點：** [第 9 講：最佳化](lectures/09-optimization.md)與[第 12 講：資料品質](lectures/12-data-selection-and-quality.md)。參考[以回饋為依據的修正](concepts/feedback-grounded-revision.md)與[由代理人驅動的最佳化迴圈](concepts/agent-driven-optimization-loops.md)。

| 依此順序閱讀 | 要檢視什麼 | 繼續之前要回答的問題 |
| --- | --- | --- |
| [Tax AI 的改進迴圈](field-notes/tax-ai-feedback-driven-improvement.md) | 一個公開的工程案例研究，不是對私有實作的稽核：實務人員的修正變成經過審查的發現，以及經過評估的候選修改。 | 什麼讓一項修正成為正當的工程任務？誰保有評估與發布的權限？ |
| [植入缺陷的審查測試](field-notes/code-review-rules-planted-defects.md#lessons-and-trade-offs) | 一個小型的私有測試案例比較，發現了發現的分派與重複上的變化，但沒有顯示更好的錯誤召回率。 | 哪個指標改善了？要支持不同的主張，還需要哪些額外的例子？ |
| [失敗即關閉的記憶評論者](field-notes/fail-closed-memory-critic.md#lessons-and-trade-offs) | 一個第一手事件，加上一個有公開結果與模擬失敗的小型本地實驗，區分了「評論者無法使用」與「核准」。 | 如果評估者失敗，什麼可以繼續進行？失敗即關閉會讓評估者的判斷變好嗎？ |

**套用看看：** 把一個失敗變成一個候選評估案例。把觀察到的問題、預期行為、提出的修補，以及一個保留或回歸檢查分開。說明什麼結果能讓你有理由保留這項修補；不要把改過的評分器給出較高的分數，自動當成更好的行為。

<a id="use-a-path-with-an-assistant"></a>

## 和助理一起使用路徑

依照 [AI 學習指南](LEARN_WITH_AGENT.md#learn-from-a-field-note)進行。說明你想理解一個概念、做一個設計決策，還是除錯一個失敗。一次讀一個案例，用自己的話解釋它的證據呈現了什麼、沒有呈現什麼，並把你的決定和一個對照案例比較。當你能為一個決定提出理由、並說出仍然缺少的證據時就可以停下來；讀完每一個連結頁面不是目標。

<a id="maintaining-the-paths"></a>
<a id="keeping-the-routes-useful"></a>

<a id="maintaining-this-guide"></a>

## 維護這份指南

- 把每一個新頁面加入 [INDEX.md](INDEX.md)，它一直是完整的目錄。把頁面加入某條路線或路徑，是另一個需要挑選的決定。
- 每條主題路線保持簡短的核心順序，每條問題路徑約三個案例。當一個案例帶來不同的失敗、限制、設計選擇，或更清楚的解釋時，再新增或替換它。替換案例優於讓清單變長。若是服務不同的讀者，可以加一個簡短且清楚標示的選讀替代案例。當順序改變時，更新問題與**套用看看**練習。
- 只有當沒有現有路徑能處理某個學習問題時，才建立新路徑。給它一個課程起點、兩到三個附有限制的案例，以及一個練習，然後加入問題表。即使共用案例，也要把停止、授權、恢復，以及把決定交還給人保持為不同的路徑。需要更深入的閱讀時，請指向延伸比較，而不是複製它。
- 「你應該能夠」這幾行描述的是讀者能解釋什麼。它們不是課程的評分要求，也不是經過驗證的評量。
- 透過連結的筆記，讓每位貢獻者的署名與每個案例的證據限制保持可見。審查者判斷要選擇什麼；CI 只檢查新頁面是否在索引中。PR 可以寫「No curated update needed」並說明原因。
- 當路線或入口改變時，檢查它的連結，並更新 [README](README.md)、[AGENTS.md](AGENTS.md) 與 [AI 學習指南](LEARN_WITH_AGENT.md)，讓它們一致。單純新增一個案例不需要做這些更新。
