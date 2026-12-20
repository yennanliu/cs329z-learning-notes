<!-- translated-from: concepts/agent-harness-design.md @ 9540d1307f2785feae14500b46d2011633e20791 -->
<a id="agent-harness-design"></a>

# 代理人執行框架設計

**課程來源：** [第 5 講：開源代理人執行框架](../lectures/05-frameworks-and-orchestration.md#part-4-open-source-agent-harnesses-pdf-pages-78-89) | [PDF 第 80–89 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=80)

<a id="the-question"></a>

## 問題

如果兩個代理人（agent）使用同一個模型，為什麼它們可能採取不同的行動，或得到不同的結果？

<a id="what-the-harness-decides"></a>

## 執行框架決定了什麼

執行框架（harness）是包在模型「觀察－行動」迴圈外面的軟體。課程強調了關於工具、記憶（memory）、上下文（context）管理與執行方式的選擇（[PDF 第 80–81 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=80)）。比較執行框架時，可以問：

| 設計選擇 | 對代理人而言改變了什麼？ |
| --- | --- |
| **工具介面** | 它能要求哪些行動，以及這些行動如何被描述。 |
| **歷史與上下文** | 哪些先前的訊息、事件、檔案或記憶會進入下一次模型呼叫。 |
| **執行環境** | 指令是共用一個持續存在的工作階段，還是各自獨立執行。 |
| **控制與停止** | 迴圈何時繼續、結束、逾時，或請求核准。 |
| **權限** | 在主機的政策下，哪些被要求的行動實際上可以執行。 |

課程中的 Mini SWE-Agent、OpenHands、Pi Agent 與 OpenClaw 範例，在這些面向上做了不同的選擇（[PDF 第 82–85 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=82)）。這些範例是課程當時的快照，不是當前的功能排名。[Terminal-Bench 2 圖表（PDF 第 86 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=86)顯示，即使是同一個模型，成功率與成本也會因執行框架而異。這個結果與特定任務和設定有關；選擇執行框架之前，請用你自己的工作負載加以比較。

[第 10 講的共同詞彙](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#a-shared-vocabulary)區分了代理人執行框架，即「讓模型能作為代理人行動的系統」（"system that enables a model to act as an agent"），以及評估執行框架，即「端到端執行評估的基礎設施」（"infrastructure that runs evals end-to-end"）（[PDF 第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=42)）。本頁談的是代理人執行框架。

[第 13 講的評估協定](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#evaluation-protocol-how-the-system-is-allowed-to-attempt-the-task)會問：代理人執行框架是固定的，還是可以自備？允許使用哪些工具？是否允許存取網際網路（[PDF 第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=37)）？課程的檢核清單會問，一次評估是否使用了基準測試（benchmark）的執行框架，以及模型快照與執行框架的版本是否「固定並記錄下來」（"pinned and recorded"）（[PDF 第 69 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=69)）。固定執行框架與自備執行框架的比較分別回答什麼不同的問題，請見[基準測試任務與評估協定](benchmark-tasks-and-evaluation-protocols.md#state-which-system-is-being-compared)。

執行框架設計與[工作流程與代理人](workflows-vs-agents.md)互補：後者問的是*由誰選擇下一步*，而執行框架決定有哪些選擇與觀察（observation）可用，以及它們如何執行。它也與[上下文工程](context-engineering.md)和[工具執行邊界](tool-interfaces-and-execution-boundaries.md)相交。

[第 18 講的 SWE-agent 案例](agent-computer-interfaces-for-coding.md)更仔細地檢視了執行框架中的代理人－電腦介面。它展示了代理人的搜尋結果、檔案檢視與編輯回饋如何改變，以及研究者如何測試它們的影響。

<a id="sustaining-a-team-across-sessions"></a>

## 跨工作階段維持一個團隊

[第 8 講的工程群集](../lectures/08-multi-agent-systems.md#part-6-case-study---engineering-swarm)把執行框架設計延伸到多個工作者（[PDF 第 85–89 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=85)）。一個程式化的迴圈維持執行，而代理人自行選擇要做的工作。透過 Git 同步的任務認領傳達了所有權；各自的 clone 提供編輯空間；README 與進度檔案則把知識帶進之後的工作階段。

投影片的心得強調了紮實的迴歸測試、可切分的工作、簡潔的錯誤摘要、可搜尋的紀錄，以及快速的測試子集。只有當代理人能辨識進展時，持續執行才有用。光是一個重新啟動的迴圈，並不能決定哪些工作有價值，或專案何時完成。

**實務延伸：** 為長時間執行加上明確的上限與升級路徑。把快速測試子集當作迭代時的回饋，在接受整合後的變更之前再做更廣泛的檢查。團隊專屬的邊界，請見[共享狀態與任務所有權](shared-state-and-task-ownership.md)與[工作區隔離與整合](workspace-isolation-and-integration.md)。

<a id="training-can-teach-harness-specific-habits"></a>

## 訓練可能教會特定於執行框架的習慣

[第 11 講：執行框架過擬合](../lectures/11-what-data-do-agents-need.md#harness-overfitting-learning-the-interface-along-with-the-skill)說明了為什麼軌跡（trace）教給模型的不只是解決任務的能力（[PDF 第 69–71 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=69)）。行動格式、工具名稱、觀察的慣例與完成訊號，都和有用的決策一起出現。一個被訓練成輸出帶標籤指令區塊的模型，可能在期待結構化函式呼叫的部署執行框架中重複那種格式，即使它想下的指令合理，也無法執行。

課程建議混合多個執行框架的推演（rollout）、在訓練前把軌跡正規化，或讓訓練與部署的介面一致。這些做法處理的是介面不一致的問題；沒有一種能保證遷移到每一個新的設定。請把模型和它預定使用的執行框架一起評估，並區分任務能力與對行動介面的相容性。請見[代理人軌跡](agent-trajectories-and-loss-masking.md)與[資料來源](synthetic-demonstrations-and-data-provenance.md)。

<a id="connection-to-practice"></a>

## 與實務的連結

在[告警調查實務筆記](../field-notes/alert-investigation.md)中，由程式碼選擇相符的技能並沿用已知的參數；驗證器（verifier）檢查提議的值，而會改變系統的行動則由人核准。這些周圍的規則在不改變模型本身的情況下，形塑了模型的行為。這篇實務筆記描述的是一個真實的系統，不是課程投影片中的案例研究。

[驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md)展示了一個多代理人程式開發流程中的執行框架選擇：依角色區分的寫入路徑、工具呼叫上的斷路器、平行代理人之間不重疊的檔案集合，以及只有負責編排的執行緒可以提交的規則。這些都是上表中的權限與停止決策，寫在檔案裡，而不是寫在模型裡。

更多實務筆記展示了這些設計選擇的實際應用：

- [兩階段路由實務筆記](../field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md#timeout-scope-and-cancellation)透過分類每則訊息的意圖，為旗艦模型挑選工具，而逾時會改變這個工具介面。如果第二階段分類器花了超過 1.0 秒，路由器就會指派 `CHAT`，「這會移除所有工具（`[]`），讓旗艦模型以對話方式回答」（"which strips all tools (`[]`) and allows the flagship model to answer conversationally."）。作者稱這個逾時為「預分類階段的有界取消門檻，而不是嚴格的即時保證」（"a bounded cancellation threshold for the pre-classification stage rather than a hard real-time guarantee."）。
- [CLI 設定實務筆記](../field-notes/cli-calls-inherit-user-config.md#course-connections)描述了一個網頁應用程式，它在本機開發時透過 Claude Code CLI 執行模型呼叫。應用程式撰寫了提示詞（prompt），但 CLI 做了上表中一項關於歷史與上下文的決定：它把作者的個人設定載入了每一次呼叫。作者的解讀是：「CLI 扮演了一個應用程式沒有設計過的執行框架，而它的預設值是為互動式使用而設定的。」（"the CLI was acting as a harness that the app had not designed, and its defaults were set for interactive use."）
- [修 bug 代理人](../field-notes/bug-fixing-agent.md#approach-and-evidence)在它的執行框架中設定了兩項控制與停止的上限：代理人在 30 分鐘的時間限制內修改程式碼，「以避免過度消耗 token」（"to prevent excessive token consumption"）；另有一個輕量的審查代理人檢查修正，最多兩輪。先前使用完整程式碼審查技能的嘗試「耗掉了太多 30 分鐘的預算」（"consumed too much of the 30-minute budget"），因此作者簡化了審查者。作者問：要怎麼判斷這樣的取捨是否值得？
- [hooks 與 skills 實務筆記](../field-notes/hooks-as-guardrails-skills-as-advice.md#the-host-that-could-not-ask)在 Claude Code 與 Codex 上安裝了同樣的 hook 檔案，其中 `PreToolUse` hook 會在各主機的權限層加上規則。截至 0.166.0 版，Codex 不支援 hook 的「ask」決定，所以在那裡回傳「ask」的 hook 會讓指令照常執行。作者的變通做法是擋下指令，並告訴模型在對話中詢問使用者：「hook 仍然保證模型會被中斷並被告知；它不再保證使用者會被徵詢。」（"The hook still guarantees the model is interrupted and told; it no longer guarantees the user is consulted."）

<a id="check-your-understanding"></a>

## 檢查你的理解

一個代理人重複執行同一個不成功的指令。哪些執行框架的選擇能幫助你檢視這個迴圈並讓它停下來？為什麼光是更換模型，會讓某些原因原封不動？
