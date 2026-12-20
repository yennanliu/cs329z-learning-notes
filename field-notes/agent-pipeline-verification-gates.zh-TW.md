<!-- translated-from: field-notes/agent-pipeline-verification-gates.md @ 96f8bb961ca1e44e95334202e4cd116beee69f0a -->
<a id="gates-that-keep-coding-agents-from-grading-their-own-work"></a>

# 讓程式開發代理人不能為自己的工作打分數的關卡

**貢獻者：** [@lu791019](https://github.com/lu791019)

**來源類型：** 運行、移植並通用化一條由同事設計的多代理人（multi-agent）開發管線的第一手經驗；各元件的作者分別註明，一個採用的技能的量測數據則歸屬其作者

**證據基礎：** 內部的代理人定義與技能、取自個人專案並經翻譯的紀錄，以及沒有日誌、憑記憶的事件。成本數據屬於所採用技能的作者，不屬於本貢獻者；沒有進行過關卡的對照比較。

**課程連結：** [結構化輸出與驗證](../concepts/structured-output-and-validation.md)；[評估工具使用](../concepts/evaluating-tool-use.md)；[代理人執行框架設計](../concepts/agent-harness-design.md)；[工作流程與代理人](../concepts/workflows-vs-agents.md)；[觀察與推論出的記憶](../concepts/observations-and-inferred-memories.md)；[代理式檢索與停止](../concepts/agentic-retrieval-and-stopping.md)；[推論時擴展](../concepts/inference-time-scaling.md)；[第 2 講：語言模型推論](../lectures/02-llms-for-builders.md#part-4-language-model-inference-slides-119-148)

<a id="case-and-context"></a>

## 案例與背景

<a id="the-system-and-who-built-it"></a>

### 系統與建構者

在工作上，我在內部專案上以固定順序運行一條由四個程式開發代理人組成的鏈：**PM** 把需求轉成事件風暴（event storming）文件和業務語言的 Gherkin，**SA** 掃描真實的程式碼庫，用技術用語改寫 Gherkin 並附上測試骨架，**PG** 負責實作，**QA** 撰寫並執行測試。第五個代理人負責 MLOps 品質關卡。每一個都是一份 Claude Code 代理人定義，加上一組它在行動前必須讀取的 Markdown 技能檔。

這條鏈與其技能是我公司兩位 Tech Lead 設計的，最初用於 C# 專案；提問、禁止捏造、釐清與 QA 流程等技能，則來自同一團隊的內部工具包。我把這條鏈移植到 Python 與 FastAPI，用於另一個專案，之後再把它通用化，讓每個專案提供自己的 `PROJECT_PROFILE.md`（技術棧、路徑、測試指令、詞彙表），而不是寫死一條產品線；本文描述的就是這個版本。第 3 層中的派送回合技能是另一位隊友寫的，原封不動地採用。除了移植之外，我的部分是在五到十個內部專案上以兩週一個 sprint 的節奏運行這條鏈：工作項目從內部追蹤系統拉出、推過整條鏈，再連同產出物路徑、工時與 token 用量寫回，另外還有下文的事件與觀察。除非句子另有說明，規則的設計都屬於我的同事。

這條鏈反覆在回答的設計問題是：**如何避免代理人成為自己產出的評審**。規則分三層陸續加入。事後回看，它們正好對應[結構化輸出與驗證](../concepts/structured-output-and-validation.md)中的三種檢查：形式、意義與權限。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="the-chain-as-inputs-and-outputs"></a>

### 以輸入與輸出來看這條鏈

讓這成為代理式工程、而不只是四段提示詞的原因是：每個角色都讀取前一個角色寫下的檔案，產出下一個角色要讀的檔案，沒有任何東西是靠口頭摘要往下傳的。下表列出在以 profile 驅動的版本中，每個角色讀寫的內容；路徑是預設值，專案的 `PROJECT_PROFILE.md` 可以改變它們。

| 角色 | 讀取 | 寫入 | 交接前的關卡 |
| --- | --- | --- | --- |
| **訪談／釐清**（選用，任何角色都可呼叫） | 原樣給出的需求、呼叫者列出的缺口 | 每回合最多三個問題、每個工作階段最多五個，每個問題都附上背景、選項與建議答案；呼叫者要求時寫一份 `clarify-log.md` | 使用者已回答；未回答的項目不做假設 |
| **PM** | `PROJECT_PROFILE.md`（§5 路徑、§6 詞彙表、§7 開關）；規格目錄下的需求檔；前一回合客戶的回答檔；較早的 PM 產出物，會被驗證後沿用而非重做 | `event-storming-{feature}.md`（領域事件、命令、聚合、政策，以及一張**畫面**表，說明每個畫面如何開啟）；`grill-{topic}.md`（每個問題以 `Q-XX` 表示，附答案、決定者、日期，分三種狀態）；業務語言的 `{feature}.feature`；選擇性地產出一份單檔規格 HTML 讓客戶填寫；新的領域用語寫回 `PROJECT_PROFILE.md` §6 | 每個 `Q-XX` 都已決定、已驗證或已移交；每個命令都有事件，每個事件都有情境；交接摘要列出產出物路徑、未決的 `Q-XX` 及其負責人，以及下一個角色必須讀的內容 |
| **SA** | PM 的 `.feature`、`grill-*.md` 與事件風暴；`PROJECT_PROFILE.md` §2；真實的程式碼庫，針對十個目標掃描（router、use case、DTO、entity、service、repository 介面、基礎設施、migration、設定與 DI、middleware）；有提供時，一個唯讀的資料庫 | 掃描產生的技術對照表；設計決策的 `sa/grill-*.md`（架構、介面契約、由真實資料庫回答的舊資料相容性）；帶有 `@api`、`@unit`、`@e2e` 標籤以及錯誤碼對訊息表的 `sa/{feature}.feature`；一份技術設計文件；`sa/{feature}_test_skeleton.py` | 技術 Gherkin 中的每個名稱都來自掃描；設計 `grill` 處於三種狀態之一；前端／後端介面契約在兩個實作角色可以平行執行之前就已決定 |
| **PG／實作** | `sa/*.feature`、骨架、`sa/grill-*.md`；程式碼庫；編排者為這項任務挑選的規則檔（安全、i18n、migration、平台）；QA 的紅燈測試及其在 `qa/{feature}-tdd-log.md` 中的證據 | `dev/{feature}-plan.md`（任務類型、受影響的檔案、建構順序、任何 migration SQL、安全預評估）；專案各層中的正式程式碼；附加到 `qa/{feature}-tdd-log.md` 的綠燈證據；一份偏差清單 | 計畫在寫任何程式碼前已經過人確認；紅燈關卡通過；建構、lint、型別檢查與完整測試套件都是綠燈；偏差有被列出，而不是被吞掉 |
| **QA** | `sa/*.feature`、骨架、`sa/grill-*.md`；用於業務意義的 PM `.feature`；`dev/{feature}-plan.md` 與 tdd-log；專案既有的測試慣例與 `PROJECT_PROFILE.md` §3 | `qa/{feature}-test-plan.md`（來源、測試母體假設、附理由的**不測試清單**、情境對層級表、環境檢查、未決的 `Q-XX`）；依層級放在專案測試目錄中的測試；`qa/{feature}-tdd-log.md`（每個情境的紅燈、綠燈、突變證據）；`qa/{feature}-test-report.md`（四個數字、三種狀態、每列的證據、退回給實作的缺陷清單） | 計畫在寫任何測試前已經過人確認；第 2 層的四個端對端關卡已通過，或受影響的列被標為 `done-unverified`；QA 從未修改正式程式碼 |
| **UAT**（獨立技能，在 QA 之後） | 原樣給出的驗收清單（issue、文件或貼上的清單）；`PROJECT_PROFILE.md` §5 中指名的測試站 | 一份報告，每個項目附一張截圖，每項標為 Pass／Fail／Not verified，並附一份重新驗證用的步驟手冊 | 結果交給人；驗收工單不會自動回寫 |

有三條線索把各角色的產出物串在一起：

- **一套問題編號。** `Q-XX` 只在第一份 `grill` 紀錄中指派一次，之後每個檔案都原封不動地沿用：規格 HTML 的 `data-qid`、UI 原型的標記、SA 的設計紀錄、QA 的計畫。下游出現的新問題取下一個可用的編號，並寫回原本的紀錄。審查者可以從驗收一路追溯任何未決的點到需求。
- **一套狀態詞彙。** 問題用 `decided / verified / transferred`，主張用 `verified / done-unverified / blocked`，驗收用 `pass / fail / not verified`。編排者的交接摘要會把這些往下帶；無法產出其中之一的角色就會停下。
- **一種關卡形狀。** 在派出任何角色之前，編排者會檢查上游的 `grill` 紀錄存在，且處於三種狀態之一。派送提示詞本身是固定的：角色與技能、工作目錄與 profile、輸入產出物路徑、寫入路徑白名單、要讀的規則檔，以及交接摘要必須包含的內容。派出時缺少其中任何一項的角色，就是派錯了。

這條鏈外圍是我運行的專案迴圈：從追蹤系統拉出一個工作項目，鏈產出它的產出物與程式碼，再把項目連同產出物路徑、工時與 token 用量寫回。

並不是每個工作項目都從 PM 進入。小的需求可以從 SA 開始，或在技術 Gherkin 已經涵蓋時從 PG 開始。修正或緊急修正從 QA 開始，以一個失敗的測試或一個未通過的驗收項目作為輸入，接著往回到 SA 處理設計紀錄，再往前到 PG 做變更。編排技能在兩個條件下允許這樣做：單獨執行的角色仍要讀取任何存在的上游產出物，並在交接摘要中列出輸入缺口；而 `grill` 關卡仍然適用於進入點上方的那份紀錄。跳過某個階段要在摘要中記錄為使用者的決定，而不是默默略過。

<a id="layer-1-shape--did-the-test-really-fail-first"></a>

### 第 1 層：形式——測試真的先失敗過嗎？

最早的規則是關於每個角色產出的產出物。

- **寫入路徑白名單。** 在第一個版本中，每個角色都有一個輸出目錄：PM 寫 `pm/`，SA 寫 `sa/`，PG 寫 `dev/` 加上其已確認計畫中指名的原始碼檔，QA 寫 `qa/`。有三種交接會跨越這些界線，每一種都在執行它的技能中指名，而不是交給編排者處理：PM 把新決定的領域用語寫進 `PROJECT_PROFILE.md` §6；QA 把測試程式碼寫進專案既有的測試目錄，而它的計畫、日誌與報告留在 `qa/` 下；PG 把綠燈執行的證據附加到 QA 以紅燈執行開啟的 `qa/{feature}-tdd-log.md`。任何其他跨目錄的寫入，都必須先詢問人。有兩條禁令無論如何都成立：QA 不得修改正式程式碼，PG 不得修改、跳過或刪除 QA 寫的測試；如果 PG 認為某個測試有誤，就要回報給人。
- **禁止捏造。** 每個角色都有一份允許的證據來源清單（上游角色的檔案、掃描過的程式碼庫、使用者明確的回答）。「訓練資料中的常見做法」被明列為禁止的來源。當缺少某項事實時，代理人必須停下，以固定格式列出問題，而不是填入一個看似合理的值。
- **紅燈關卡。** PG 在撰寫正式程式碼之前，會自己重跑 QA 的失敗測試。失敗必須是 `AssertionError`，或是因尚未撰寫的符號造成的 import 錯誤。環境錯誤不算紅燈。
- **突變檢查。** QA 技能的措辭很直接：在交付一組測試之前，隨機弄壞一行正式程式碼（反轉一個布林值、改一個常數、刪掉一行），執行測試，如果沒有任何測試變紅，就把這些測試當成假的，重寫斷言。這個結論比程序所能支持的更強，因為隨機選的那一行可能位於新測試根本沒有走到的路徑上。第 3 層中編排者的重新驗證使用較窄的形式：挑出這一回合最核心的一兩個斷言，弄壞每個斷言所鎖定的實作，確認變紅、還原、確認變綠；當突變存活時，先檢查建構環境，再懷疑測試。在我的執行中，存活的突變會先交給測試和環境檢查；有時被突變的那一行其實位於新測試沒有走到的分支上，而仍未解決的部分則交給對抗回合。技能中附有一份十種「假測試」反模式的清單（只斷言 `is not None`、只斷言某個 mock 被呼叫過、從未紅過的測試）。

這些檢查關心的是證據的形式：有一次紅燈執行、有一次綠燈執行，而且測試能分辨壞掉的程式碼和正常的程式碼。

<a id="layer-2-meaning--is-the-conclusion-grounded-and-was-the-verification-actually-run"></a>

### 第 2 層：意義——結論有根據嗎？驗證真的執行過嗎？

在以 profile 驅動的通用化版本中，規則從「產出物有沒有產出」轉向「產出物是否建立在證據之上」。下文描述的提問回合一開始是選用的，後來在 PM 和 SA 階段改為必要，因為在這些階段沒有決定的需求，會在下游以實作假設的形式重新出現。

- **「（無）」是合法的答案。** `PROJECT_PROFILE.md` 的欄位可以寫「（無）」：沒有 E2E 工具、沒有覆蓋率門檻。空白欄位則不同：技能會停下來詢問。這區分了「專案決定不做」和「沒有人說過」。
- **先查再問。** 提問回合（`grill`）必須列出一個功能每一個未決的分支（範圍、資料模型、值域、權限、舊資料、UI 行為、錯誤處理）。代理人只有在查過程式碼庫、profile、先前的決策紀錄，以及（有提供唯讀連線時）真實的資料庫之後，才可以提問。每個問題都附上建議答案，以及查過哪些東西的紀錄。只有當每個分支都處於三種狀態之一時，回合才會結束：由使用者**決定**、附引用證據而**已驗證**，或**移交**給非工程的負責人。建議答案永遠不等於決定；未決項目在下游每個檔案中都保持標記為 `[pending]`。
- **有上限的訪談。** 釐清技能每回合最多問三個問題、每個工作階段最多五個，依對範圍、資料模型與驗收標準的影響排序。如果五個問題仍無法收斂，它會回報剩餘的風險，而不是繼續問下去。
- **證據與推論。** 實體分析技能要求其決策日誌把 API 規格明確說明的內容，和為了讓 schema 能運作而推論出的內容分開，並為每個被否決的候選實體記錄理由。
- **三態回報。** 交接中的每項主張都標為 `verified`、`done-unverified` 或 `blocked`。技能文字說，最大的損失從來不是錯誤的程式碼，而是「改對了東西卻驗證錯了東西」，以及「把環境問題誤讀成程式碼問題」。*Done-unverified 是合法的狀態；隱藏它則不是。*
- **QA 可以說「通過」之前的四個端對端關卡。** (1) 每個被 mock 的依賴都要用一個真實指令證明它存在。(2) 每條寫入路徑至少要有一個在不 mock 關鍵依賴的情況下執行過的測試。(3) 逐層比較收集到的測試數量與測試計畫，因為大多數框架會默默跳過不符合命名模式的檔案，所以「全綠」可能意味著「跑得比較少」。(4) 每個新的測試群組做一次突變檢查，採用第 1 層描述的隨機形式。未通過任何一個關卡的測試，只能回報為 `done-unverified` 或 `blocked`。

<a id="what-a-questioning-record-looks-like"></a>

#### 一份提問紀錄長什麼樣子

公司的紀錄無法分享，所以以下摘錄來自我自己的業餘專案，在 Claude Code 中使用同樣的技能執行。由中文翻譯而來；已移除平台名稱與數字識別碼。

一份針對社群伺服器小改動、36 行的紀錄（七個問題，一天）長這樣：

```text
## 1. Scope and inputs
- Input documents: HANDOFF.md "waiting on Dex" item 2; the server planning note
- Sources actually checked: the chat platform's API (bot, server id); the app
  repository (migrations, org router, community page, seed); the agent-os
  repository (notifiers, .env, schedules)
- Decision-tree branches: scope (Q-01/02/03), data model (verified), value
  ranges (Q-02a/03a), permissions (Q-05a + an existing to-do), i18n (N/A:
  channel names are Chinese-only), legacy data (verified: the server has only
  two members and the template channels have zero messages), UI behavior
  (Q-03/03a), errors and edge cases (degradation alert; execution details
  not asked)

## 2. Questions
- Q-02a = Push by hand for one week, three posts a day, to check the persona's
  tone in front of students before scheduling it (Dex / 2026-10-07)
...

## 3. Decided or verified (for downstream use)
4. Producer role: an existing HANDOFF to-do (not re-asked) ...
5. Invite link into orgs.settings: the key is already wired end to end.
   **The planning document's SQL was wrong**: the orgs table has no slug
   column; the primary key is id (prod has one org). ...
2. ... Degradation alert: a fallback must raise an alert (global lesson: the
   lite pipeline once degraded silently for two months).

## 4. Open items
### 4.1 Transferred: (none)
### 4.2 Needs a prototype: (none; channel-name wording will be judged by
    real student feedback in the first week, an agreed verification method)
```

這份紀錄中有三件事顯示規則如預期運作。代理人查了真實的 migration，發現規劃文件指名了一個不存在的欄位，所以這個問題根本沒有被提出。一個已在交接檔中的項目被標為「不再重問」。而關於無聲降級的營運教訓，被帶進決策中，成為一個必要的警示。

另外兩份紀錄則顯示規則被變通了。其中一份開頭寫著「這個專案沒有 `PROJECT_PROFILE.md`；紀錄暫時放在這個資料夾」：技能說要停下來詢問，而我卻記下這個缺口後繼續進行。在同一份紀錄中，有一個問題先被標為「由 Claude 規劃，等待 Dex」，之後才標為「Dex 同意」，所以即使 profile 規則沒有守住，建議與決定之間的界線仍守住了。第三份紀錄的編號接續前一份紀錄的最後一個問題（Q-24 到 Q-25），把一個答案標為「推翻了建議」，並列出一個已移交的項目，附有負責人、寄出日期與到期日，之後研究結果回來時再補上。

<a id="layer-3-authority--who-is-allowed-to-say-done"></a>

### 第 3 層：權限——誰可以說「完成」？

第三層來自平行運行代理人的經驗。我遇到了下文派送技能所記錄的同樣三種失效模式（failure mode），每種一兩次：兩個平行的代理人互相覆寫對方的檔案；`git stash` 把一個代理人未提交的變更彈進另一個代理人的工作中；以及殘留的暫存檔差點被一起部署出去。技能自己對這些機制的解釋是：負向檢查會讓兩個代理人同時突變並還原同一個正式程式碼檔案，而 stash 是整個 repo（包括 worktree）共用的。我沒有保留自己這些案例的日誌，所以我把這些類別報告為我的經驗，而把機制歸於技能的說明。

在這些事件之後，我原封不動地採用了一位隊友的「派送回合」技能。它的規則固定了權限的界線：

- 主對話負責規劃、裁決、重新驗證與提交。子代理人執行一個從紅燈到綠燈的回合，不負責提交。**主執行緒不接受子代理人自行回報的數字**：它執行 `git status` 確認只有白名單中的檔案被改動、審查 diff、自己執行建構與測試、比較失敗測試的名稱而不是數量，並對新測試重跑一次有針對性的突變檢查（第 1 層描述的較窄形式）。
- 只有在各代理人的檔案集合互不重疊時，才允許平行派送，**包括它們會暫時突變的檔案**。平行代理人禁止使用 `git stash`（備份改用 `git diff > backup.patch`）。代理人執行期間，主執行緒只以明確指定的路徑提交。結束之前，主執行緒會用 `git status` 清查殘留檔案。
- 子代理人回報的每項偏差都必須被裁決：要嘛作為事實納入下一份指示，要嘛退回修正。不允許只是默默記下。
- 任何之後會被依賴其結論的盤點、調查或防護補完回合，之後都必須接一個**對抗回合**：要求第二個代理人以獨立的證據推翻每個結論，而不是重述它。
- **斷路器。** 如果一個子代理人已經進行了四十次工具呼叫，卻還沒到達紅燈測試階段，它就必須停下，回報它已確認了什麼、還缺少哪項事實。技能把這首先當作品質機制，其次才是成本機制：一個讀了一千個檔案卻還沒寫出一個失敗測試的代理人，幾乎肯定已經建立了錯誤的假設。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="what-the-gates-cost-me"></a>

### 這些關卡讓我付出的代價

這些規則並沒有讓管線慢到停擺。我每個 sprint 都會注意到的一項代價是：**有更多需要判斷的事回到我身上**：提問回合、計畫確認、三態回報與偏差裁決，都需要我閱讀並回答。代理人捏造得比較少，因為它們問得比較多。我沒有量測這項代價；這是日常的印象。

就我的經驗，循序鏈中的規則違反很少見。上文的平行代理人事件，是我記得的那些。

<a id="numbers-i-did-not-measure"></a>

### 我沒有量測的數字

派送回合技能包含一個成本模型。這些數據是技能原作者在他們自己的工作階段日誌上量測的（2026 年中約 2,800 個工作階段，以 API 等價費率計價），而技能本身說明，模型更換後絕對值需要重新量測。我報告它們是因為它們形塑了這些規則，而不是作為我自己的結果：

- 每次工具呼叫的 token 數接近一個常數，約 2.5k。成本取決於代理人讀了多少檔案，而不是它想得多努力。
- 一份寫得很緊的指示（要改什麼、附行號錨點，以及哪些既有測試會變紅）用了 147k 個 token、49 次工具呼叫；一份只給方向的指示，在相當的工作上用了 267k、100 次呼叫。
- 約 91% 的花費是進出的上下文；輸出約占 9%。子代理人每產生一個 token，大約要讀一千個快取的 token。這就是[第 2 講](../lectures/02-llms-for-builders.md#part-4-language-model-inference-slides-119-148)中的 prefill 成本以帳單的形式出現。
- 編排的執行緒約占總成本的 59%，因為重新驗證與裁決都在那裡進行。
- 子代理人工作階段有很長的尾巴：中位數約 $19，最高約 $462，最貴的那一個進行了 1,560 次工具呼叫，回傳的結論還必須重做。
- 對抗回合推翻了它們所檢視結論中的約 37%。

這些數字就是技能預設讓子代理人使用中階模型、要求使用頂階模型時必須寫下理由，以及斷路器存在的原因。

<a id="course-connections"></a>

## 課程連結

<a id="connections-to-the-course"></a>

### 與課程的連結

| 管線中的規則 | 課程概念 |
| --- | --- |
| 白名單、紅燈關卡、突變檢查 | **形式**：產出物存在且可能失敗（[結構化輸出與驗證](../concepts/structured-output-and-validation.md)） |
| 先查再問、三種終止狀態、四個端對端關卡 | **意義**與[結果層級](../concepts/evaluating-tool-use.md)：綠色的測試套件是一個有待驗證的主張，不是結果 |
| 主執行緒重新驗證、子代理人不提交、「done-unverified 是合法的」 | **權限**：誰可以宣告完成；這是[執行框架](../concepts/agent-harness-design.md)的決定，不是模型的特性 |
| 固定的 PM → SA → PG → QA 順序；每個角色只在自己的階段內做決定 | [工作流程與代理人](../concepts/workflows-vs-agents.md)：順序存在於檔案中，判斷存在於模型中 |
| 決策日誌中的證據與推論；被否決的候選保留理由 | [觀察與推論出的記憶](../concepts/observations-and-inferred-memories.md)：保留結論的依據 |
| 必須先查來源、問到五個問題就停的提問回合 | [代理式檢索與停止](../concepts/agentic-retrieval-and-stopping.md)，套用在詢問人而不是搜尋上 |
| 對抗回合、突變檢查 | [推論時擴展](../concepts/inference-time-scaling.md)：只有在驗證器能分辨好壞時，第二次嘗試才有幫助 |
| 斷路器、預設中階模型、指示中的行號錨點 | 在[第 2 講](../lectures/02-llms-for-builders.md#part-4-language-model-inference-slides-119-148)的 prefill 成本下分配預算 |

表格中凡是把課程概念套用到超出課堂所說的範圍之處，那是我的解讀，不是課程的主張。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

<a id="open-questions"></a>

### 開放問題

- 四十次工具呼叫的斷路器門檻，是從長尾反推出來的，不是量測得來的。有原則地設定它，會是什麼樣子？
- 對抗回合要多花一次完整的派送。有沒有更便宜的檢查能抓到那 37% 中的大部分，還是說獨立地重新推導本身就是重點？
- 「done-unverified」是誠實的，但它把工作轉移給人。未驗證主張的比例到多高時，一條管線就不再值得自主運行？

<a id="evidence-boundary"></a>

### 證據範圍

這裡描述的代理人定義、技能檔與規則文件都存在，我可以引用它們；原始設計是我同事的成果，Python 移植與以 profile 驅動的通用化是我的；輸入／輸出表是從那些檔案讀出來的，而不是來自任何人發表的圖。專案、工作項目與工作階段日誌都是內部的，無法分享。提問紀錄的摘錄來自我自己的業餘專案，不是來自內部管線，並經過翻譯。三起平行代理人事件來自記憶，沒有日誌。成本數據屬於技能作者，不屬於我，且是在較早的模型版本上量測的。我沒有對管線在有無這些關卡的情況下進行對照比較。
