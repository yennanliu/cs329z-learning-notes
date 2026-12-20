<!-- translated-from: field-notes/personal-agent-os-memory.md @ 57991b05514d14a76807d4a815209a7f4d62e329 -->
<a id="a-personal-agent-oss-memory-what-was-designed-and-what-was-read"></a>

# 個人代理人作業系統的記憶：設計了什麼，實際讀了什麼

**貢獻者：** [@lu791019](https://github.com/lu791019)

**來源類型：** 建構並運行一套個人代理人系統八個月的第一手經驗，數據取自其 repo 與工作階段日誌；設計細節可從公開 repo 引用

**證據基礎：** repo 歷史，以及以腳本掃描仍保留在本機的對話紀錄。這些數據不涵蓋管線實際運作的那幾個月，也不涵蓋內容可能送達模型的每一種途徑；提議的改動並非量測結果。

**課程連結：** [第 7 講：代理人為什麼需要記憶](../lectures/07-agent-memory-architectures.md#part-1-why-agents-need-memory-pdf-pages-8-13)；[第 7 講：時機：由誰發起記憶操作？](../lectures/07-agent-memory-architectures.md#when-who-initiates-a-memory-operation)；[第 7 講：模式 3，反思式整併](../lectures/07-agent-memory-architectures.md#pattern-3-reflective-memory-consolidation-pdf-pages-50-56)；[第 7 講：模式 4，記憶維護](../lectures/07-agent-memory-architectures.md#pattern-4-memory-maintenance-pdf-pages-57-66)；[第 7 講：診斷記憶失效發生在哪裡](../lectures/07-agent-memory-architectures.md#practical-extension-diagnose-where-a-memory-failure-occurred)；[代理人記憶的類型與表示方式](../concepts/agent-memory-types-and-representations.md)；[記憶更新與遺忘](../concepts/memory-updates-and-forgetting.md)；[觀察與推論出的記憶](../concepts/observations-and-inferred-memories.md)；[儲存的歷史與模型上下文](../concepts/stored-history-and-model-context.md)；[上下文工程](../concepts/context-engineering.md)

<a id="case-and-context"></a>

## 案例與背景

<a id="the-system"></a>

### 系統

[dex-agent-os](https://github.com/lu791019/dex-agent-os) 是我在 2026 年 2 月建構的個人代理人系統：一個包裝多支 Python 腳本的 Bash CLI（`bin/agent`），每支腳本都以系統提示詞（system prompt）呼叫 `claude --print`，並把 Markdown 寫進一個編號的資料夾樹（`000_Inbox/` 到 `800_System/`）。它的計畫描述了四層：資料（每日工作日誌、螢幕活動紀錄、閱讀匯入）、人格（規則檔）、工具（腳本），以及工作流程（觸發詞與 `launchd` 排程）。第二個 repo [daydreamdex](https://github.com/lu791019/daydreamdex) 加入了一組角色人格（「CXO」），以 Claude Code 子代理人（subagent）的形式派出，每個都有自己的知識資料夾和一個短期上下文檔案。

兩個 repo 在設計時都明確考慮了記憶。本筆記比較設計對記憶的說法，以及 repo 歷史和我的 Claude Code 工作階段日誌所顯示的、這些記憶實際如何被寫入與讀取。以下數據是 2026-10-15 在運行這套系統的機器上取得的；公開 repo 比本機版本落後幾個月，所以有些日期與 GitHub 上顯示的不同。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="what-was-designed"></a>

### 設計了什麼

<a id="a-three-stage-consolidation-pipeline"></a>

#### 三階段的整併管線

每日的鏈是 `work-log → journal → extract`：

1. **L1 工作日誌**（`~/work-logs/YYYY/MM/DD.md`）：從 Claude Code 對話、git commit 和螢幕活動追蹤器收集。
2. **L2 日記**（`100_Journal/daily/DD.md`）：LLM 依照範本把 L1 濃縮到原本長度的三分之一到五分之一。範本區分**我學到什麼**（事實與技巧）、**洞見與想法**（標註可能用在哪個內容頻道）、**我卡在哪裡**，以及**明天的優先事項**。
3. **萃取**（`scripts/extractors/journal_knowledge_extract.py`）：所有未處理日記中「學到」與「卡住」的段落，由 LLM 合併成 Claude Code 專案記憶目錄下的兩個檔案：`memory/learnings.md` 和 `memory/reflections.md`。

合併提示詞對維護有明確的要求：「把重複的知識點合併成更完整的版本；移除過時或已解決的部分；濃縮版有硬性的行數上限，必須嚴格遵守」（learnings 120 行，reflections 80 行）。原始條目會加上日期，附加到 `800_System/knowledge/` 下的封存檔。寫進 `510_Insights/` 的洞見卡片帶有 `source:` 欄位，指向它們來源的日記。

`--global` 旗標會改寫使用者層級 `CLAUDE.md` 中的「累積學習」段落，加入讀取觸發條件：

```text
P1 required  — before entering Plan Mode or writing an implementation plan,
               read memory/learnings.md and memory/reflections.md
P2 optional  — after the same problem fails twice in a row, read reflections.md
Do not read  — ordinary coding, content writing, git operations
```

設計也假設執行框架（harness）會自己載入這些檔案。`GUIDE.md` 把 `learnings.md` 和 `reflections.md` 標為「由 Claude 自動載入」，並說 `extract` 寫進記憶目錄的任何內容「會在每段新對話中自動帶入」；`implementation_plan.md` 把 `learnings.md` 標為「在專案內自動載入」。計畫的第 9 節把自動載入的記憶預算定為「200 行以內（由系統截斷）」。

<a id="a-loading-budget"></a>

#### 載入預算

計畫的 token 策略規定了哪些內容一直在上下文中、哪些按需載入：`CLAUDE.md` 在 200 個 token 以內，`AGENTS.md` 在 400 個以內（一直載入）；Claude Code 記憶檔在 200 行以內（一直載入，由系統截斷）；技能在比對成功前只載入名稱與描述；規則檔和上下文筆記在需要時用工具讀取。

<a id="role-memory-in-daydreamdex"></a>

#### daydreamdex 中的角色記憶

每個 CXO 子代理人被派出時，提示詞會要它讀取自己的人格、知識資料夾，以及 `state/cxo-context/{cxo}-latest.md`（一個包含「關鍵決策／待辦／下次留意」的範本）。子代理人回報後，編排者應該更新那個檔案；一個 `PostToolUse` hook 會提醒它這麼做。CTO 角色有三層設計：同一主題累積三筆紀錄就會觸發萃取出一條原則。後來的修訂又加入了一個共用的 `situation-board.md`，記錄跨角色的承諾。

<a id="what-the-logs-show"></a>

### 日誌顯示了什麼

<a id="the-consolidation-pipeline-ran-for-two-months"></a>

#### 整併管線運作了兩個月

日記存在的期間是 2026-02-05 到 2026-04-06；最後幾個動到管線的 commit 是「daily-all pipeline verified end to end」（2026-03-29）和「integrate as an Obsidian vault」（2026-04-07）。`memory/learnings.md` 有 41 行，`memory/reflections.md` 有 32 行，最後修改日期都是 2026-04-01。P1/P2 讀取觸發段落仍在使用者層級的 `~/.claude/CLAUDE.md` 中（計數時位於第 121-129 行），所以會被注入這台機器上的每個工作階段。`com.dex.agent-os.*` 底下有四個 `launchd` 工作（每日鏈、早晨保持喚醒，以及兩個通知推送）仍處於載入狀態，但從 4 月以來沒有產出任何日記。

我停止餵資料給這條鏈，是因為相對於得到的回報，它不夠有效率，而且我已經找到更直接的方式取得同樣的價值。下文描述的各專案檔案，就是實務上取代它的東西。那些排程工作從未卸載；我的解讀是它們一直在對著空的輸入觸發，因為日記步驟需要 L1 日誌，但我沒有查看它們的日誌。

<a id="what-the-transcripts-can-and-cannot-show"></a>

#### 對話紀錄能顯示什麼、不能顯示什麼

Claude Code 把工作階段的對話紀錄存在 `~/.claude/projects/<project>/*.jsonl`，並在保留期過後刪除舊的。這台機器上仍保留的對話紀錄全部來自 2026 年 9 月和 10 月（249 和 695 個檔案），所以 2 月到 4 月這條鏈還在寫入記憶檔的期間無法觀察；以下數據描述的是最近兩個月，其中包括 dex-agent-os 專案中的 40 個工作階段。

以腳本掃過這些對話紀錄（只看頂層的工作階段檔案；排除子資料夾中的子代理人對話紀錄）得到：

| 量測項目 | 工作階段數 |
| --- | --- |
| 觀察期間內的工作階段 | 936 |
| 對話紀錄中包含路徑 `memory/learnings.md` | 240（26%） |
| 對該路徑呼叫 `Read` 工具 | 4 |
| 提到該路徑的 Bash 指令（`cat`、`grep` 等） | 5 |
| 以上任一 | 8（0.9%） |
| 對該路徑執行 `Write` 或 `Edit` | 0 |
| 以上任一發生在 dex-agent-os 專案內 | 40 個中 0 個 |

這 240 次提及，是 `~/.claude/CLAUDE.md` 注入每個工作階段的 P1/P2 段落；這個段落仍在，標題是「deep knowledge base」。段落的觸發條件是「進入 Plan Mode 或撰寫 `implementation_plan.md` 之前」。如果把分母縮小到觸發條件確實發生的工作階段，結果就不一樣了：觀察期間內有 8 個工作階段以 `Write` 或 `Edit` 寫了 `implementation_plan*.md`（都沒有使用 `ExitPlanMode`），分布在 2026-09-26 到 2026-10-16 之間的五個專案，而**這 8 個全都開啟了 `learnings.md`**，其中四個用 `Read`，五個透過 Bash。這 8 個中沒有一個在 dex-agent-os。所以觸發條件發生時，指示是會被遵守的；只是在可觀察的期間內，觸發條件從未在這份記憶所服務的那個專案中發生。

<a id="correction-automated-calls-in-the-session-count"></a>

#### 更正：工作階段數包含自動化呼叫

之後的一次檢查（2026-10-17）發現，工作階段數包含了不屬於開發工作的呼叫。我建構的一個應用程式會從它的專案目錄執行 `claude --print`，用來起草貼文、挑選引言和翻譯逐字稿，每次呼叫都會留下一份沒有工具使用的對話紀錄。該專案的主目錄有 83 份這樣的對話紀錄，它的 worktree 目錄還有另外 94 份。這些呼叫也會載入 `~/.claude/CLAUDE.md`，所以可能計入那 240 次提及。因此，表中的兩個百分比是以包含自動化呼叫的分母計算的。8 個中 8 個的結果不受影響，因為那 8 個規劃工作階段都是使用了工具的互動式工作階段。百分比尚未重新計算；排除沒有工具使用之工作階段的重新計數，預計在 #67 的後續追蹤中進行。[CLI 設定實務筆記](cli-calls-inherit-user-config.md)描述了那些應用程式呼叫以及修正方式。

<a id="the-expected-injection-never-existed"></a>

#### 預期中的注入從未存在

設計並不只依賴那條指示。它預期 `learnings.md` 會自動出現在上下文中（見「設計了什麼」）。Claude Code 的記憶文件說明，工作階段開始時只會載入 `MEMORY.md`，且限於前 200 行或 25 KB，而記憶目錄中的其他檔案「會在需要時用它的標準檔案工具讀取」（"are read on demand using its standard file tools"）。這台機器上的記憶目錄有 `MEMORY.md`（67 行）和 19 個主題檔；`MEMORY.md` 沒有提到 `learnings.md`，只有一個主題檔有提到。所以設計所依賴的自動載入途徑從來就不是一條真正的途徑，而會被載入的索引檔也從未指向管線所維護的那個檔案。設計假設的兩條檢索（retrieval）途徑，一條不存在，另一條則從未在關鍵的地方被觸發。

<a id="the-archive-duplicated-what-the-merge-correctly-skipped"></a>

#### 封存檔重複了合併步驟正確跳過的內容

`learnings-archive.md` 中 02-05、02-07 和 02-08 的條目各出現兩次，後面接著 LLM 的合併摘要：「所有新加入的紀錄都與既有條目重複；沒有新的知識點；濃縮知識庫不變（17 行，遠低於 120 行上限）」。合併步驟對濃縮視圖做出了正確的 NOOP 決定，但封存檔的附加仍然執行了。紀錄和視圖有不同的維護規則，而只有視圖有規則。

<a id="memory-entries-recorded-their-own-failure-modes"></a>

#### 記憶條目記下了自己的失效模式

`learnings.md` 中有三行由管線寫下、關於管線本身的內容，值得引用：

- 「某個規格工具在 `CLAUDE.md` 中的受管區塊會吃掉原本的內容：當檔案沒有其他錨點時，一次更新就會覆寫整個檔案。」一個工具的寫入摧毀了一直載入的記憶檔。
- 「Claude Code 在工作階段開始時載入 `/command` 檔案；編輯之後需要開新的工作階段。」程序的更新在執行中的工作階段裡沒有生效。
- 「平行執行六個子代理人會瞬間耗盡配額。」我現在使用的派送規則也因為同樣的原因限制了平行數量。

<a id="the-role-memory-was-never-written"></a>

#### 角色記憶從未被寫入

在 daydreamdex 中，`cxo-context/cto-latest.md` 和 `cpo-latest.md` 仍然是 2026-03-25 的初始化佔位內容（「尚未記錄任何決策」）。決策改而寫進了 `state/decisions.md`（一個日期為 2026-03-27 的四列表格），產品工作則寫進各專案的決策紀錄。提醒編排者更新上下文檔案的 hook 有寫在指南中；但檔案沒有被更新。

<a id="what-was-used-in-practice-per-project-handoff-files"></a>

#### 實務上實際使用的：各專案的交接檔

當集中式記憶沒人讀的時候，每個進行中的專案都長出了一個檔案，第一行告訴下一個工作階段要讀什麼。我沒有為這些檔案寫過任何規則；以下的規律來自 2026-10-15 以腳本掃過五個專案的交接檔及其 git 歷史。模型是否真的開啟了這些檔案是另一個問題，後文會用同樣的對話紀錄方法回答。

| 專案 | 檔案 | 模式 |
| --- | --- | --- |
| castflow-app（一個社群內容 SaaS） | `HANDOFF.md`，64 行，28 KB | 一個持續更新的檔案；第一行說「讀這個，然後讀 `task.md`，再讀實作計畫」；三天內編輯 21 次，+69/-5 行，所以主要是靠把行加寬而變長（最長的一行約 3,500 個字元） |
| channel-learn（一個教學平台） | `HANDOFF.md`，191 行，44 KB，另有一個封存檔 | 持續更新的檔案；每個工作階段都會改寫開頭，整個檔案也被重寫過三次（-86、-70、-61 行），並在 2026-10-12、達到 123 行／23 KB 時拆分，那時舊的進度快照已開始讓新的工作階段混淆 |
| photosearch（一個接案的照片搜尋工具） | `HANDOFF_2026-08-09.md` 到 `HANDOFF_2026-09-14.md`，六個檔案，31 到 311 行 | 每個階段一份標日期的快照；每份開頭都寫「前一份是 X；這一份涵蓋期間 Y」，開檔時寫得很大（202 行），之後只做附加（+110/-9）；其中一份包含在另一台機器上接手的步驟 |
| podmind（一個 podcast 產品） | `SESSION-RESUME.md`，128 行 | 自稱「第一個要讀的檔案」，註明最後更新日期，指出下一個工作階段的第一個動作，並要求在工作階段結束時更新 |
| blog | `HANDOFF-2026-10-02.md`，28 行 | 沒有讀取指示；開頭是一張網站與服務的表格 |

**每個檔案都包含的內容：** 一行狀態、讀取順序、已完成與進行中的事項、依優先順序排列的下一步，以及等我處理的事項，每一項都附上專案的部署版本或 commit hash（castflow-app 中有 74 處，channel-learn 中有 43 處），而在兩個較大的專案中還附上測試數量。陷阱在 photosearch 和 channel-learn 中以「症狀、根本原因、不要再犯」的條目出現；castflow-app 則把它們併入一份「工作紀律」清單。機密的存放位置會被記錄，但不記錄其值。

**沒有任何檔案包含的內容：** 逐項的進度與逐檔的變更。在 castflow-app 中，2026-10-01 以來的 291 個 commit（47 個修正、34 個測試變更）只產生了 21 次交接檔編輯，大約每次部署一次，而檔案總共只提到九個原始碼路徑；`task.md` 有 979 行、581 個已勾選項目，沒有一項被複製過去。規格與設計理由（各實作計畫合計 556 行，加上提問紀錄）是以連結呈現，而非重述。失敗的嘗試只有在變成陷阱時才會出現。

**模式失靈的地方：** 兩份 photosearch 快照在檔案中記錄了一個展示帳號的帳密，標註「展示後輪替」。交接檔是專案中被讀得最多的產出物，這也讓它成為放機密最糟糕的地方。

**這些檔案如何送達模型。** 我的習慣是在工作階段開頭輸入像「先讀 HANDOFF.md」這樣的指示。用同樣的對話紀錄掃描、同樣的 9 月到 10 月期間，可以看出這樣做的結果：148 個工作階段在對話紀錄中某處提到交接檔，這個數字高估了我或模型的提及（見下文）；17 個工作階段中，我自己的訊息提到了交接檔（91 則訊息，其中 53 則超過 3,000 個字元，這表示我有時是貼上內容而不是指名檔案；沒有一則使用 `@file` 形式）；9 個工作階段中，模型用 `Read` 或 Bash 讀取開啟了交接檔。本筆記較早的版本把社群媒體產品目錄中的 83 份對話紀錄（沒有一份有開啟紀錄）當作關於開發工作階段的證據。其實不是：這 83 份全都是上面更正中描述的自動化應用程式呼叫，它們不使用工具，本來就不會開啟任何東西。其中 63 份對 `HANDOFF.md` 唯一的提及，是 Claude Code 在工作階段開始時附上的 git status 快照，被修改的檔案會顯示為 `M HANDOFF.md`；以這種方式計入的提及，完全無法說明檔案是否被讀取。那個專案的開發工作階段是從我的家目錄啟動的，所以它們的對話紀錄位於另一個專案資料夾下。那裡的四個工作階段中，有兩個是在做這個專案，兩個的開場訊息都指名了一個交接檔。其中一個，模型接著完整讀取了指名的檔案；另一個，它讀了另一個專案交接檔的前 40 行。這段期間的一份提問紀錄引用 `HANDOFF.md` 作為某個標記為「既有待辦，不再重問」之項目的來源，所以檔案內容至少送達了那個工作階段。

所以交接檔是我在實務上使用的記憶，證據是它們的結構、編輯歷史，以及我自己的開場訊息。在我指名之後模型多常開啟它們，這些數據無法定論：9 個工作階段顯示有開啟，17 個顯示我指名了檔案，我沒有計算兩者的重疊，而那些長訊息表示內容有時是貼上的，不需要開啟。這些數據只排除了一件事：指名檔案並不能可靠地產生一次有紀錄的開啟。

計數當天，我根據上述分析寫下了第一條明確的交接規則：讀者是決策者，應該能在一分鐘內從上半部了解狀態、待決事項與風險；檔案最多列出三個要先讀的檔案；每個待決事項都附上建議的答案，以及沒有回覆時的預設做法；逐項進度、設計理由、逐檔變更和機密值都不放進來；持續更新的檔案在 150 行或 25 KB 時拆分，並在階段、客戶或機器變更時開一份新的標日期快照；帳密只能以「項目、用途、存放位置、負責人、輪替日期」的表格形式出現。這些門檻是根據 channel-learn 的拆分設定的，尚未經過測試。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="what-i-would-change"></a>

### 我會改變的地方

- 在設計已經指名的同一個時點，讓讀取由事件驅動，並先對照文件驗證機制。對濃縮記憶來說，這表示要嘛把它的索引行放在會被載入的 `MEMORY.md` 中，要嘛用一個 `SessionStart` hook 注入它。對交接檔來說，這表示在工作階段開頭使用 `@HANDOFF.md`（這會把內容放進訊息中），或在專案的 `CLAUDE.md` 中以 `@HANDOFF.md` 匯入，而不是輸入「read HANDOFF.md」；文件對 `AGENTS.md` 也做了同樣的建議。之後我已改用 `@` 形式，並有一個專案現在在其 `CLAUDE.md` 的第一行匯入 `@HANDOFF.md`（2026-10-17）。有紀錄的開啟次數無法衡量這項改變，因為透過匯入或 `@` 參照帶入的內容不需要 `Read` 呼叫。後續的計數應該改為檢查交接內容是否在工作階段開始時就存在，並排除 git status 快照與沒有工具使用的工作階段。在這次計數完成之前，這仍只是一個提議。
- 給進度一個有固定結構的專屬儲存位置，以專案為單位而不是集中式。每個專案最後都自然收斂到這樣的做法；我在 2026-10-15 寫的規則就是那個結構，接下來要測試的是，遵循它的工作階段是否需要較少的重問。
- 讓帳密遠離被讀得最多的檔案。兩份交接快照存有一個展示帳號的密碼；新規則只允許一張包含項目、位置、負責人與輪替日期的表格。
- 當排程的鏈停止產出時發出警示。四個工作載入了六個月卻毫無產出。另外，RSS 轉聊天的通知工作（`discord-lite`）退回降級模式大約兩個月我才發現；我將此歸因於 API 中斷或排程工作之間的資源爭用，而沒有任何東西告訴我，因為備援路徑沒有警示。針對那個工作下一次變更的提問紀錄，把「備援必須發出警示」列為需求。
- 把去重規則同時套用到封存檔和視圖，或者停止從合併步驟附加到封存檔。

這些是來自單一系統的提議，不是結果。

<a id="course-connections"></a>

## 課程連結

<a id="reading-this-against-lecture-7"></a>

### 對照第 7 講來讀

**程序、知識、進度。**[第 1 部分](../lectures/07-agent-memory-architectures.md#what-needs-to-survive-between-sessions)區分了代理人可能遺失的三種東西。這套設計涵蓋了程序（工作流程與技能檔，選擇性載入）和知識（濃縮的學習內容）。進度，也就是未完成工作的狀態，沒有指定的儲存位置，而它正是每個專案最後都自己發明一個檔案來存放的東西。

**由誰發起讀取。**[第 3 部分](../lectures/07-agent-memory-architectures.md#when-who-initiates-a-memory-operation)區分了按需、背景與事件驅動的記憶操作。寫入是事件驅動的（一條排程的鏈），運作了兩個月。讀取則以兩種方式交給模型，兩者結果不同。假設中的自動載入並不是執行框架會對主題檔執行的動作，所以那條途徑從未發起任何事。常設指示則確實發起了讀取：在可觀察的期間內，它的觸發條件在 8 個工作階段中發生，而檔案在這 8 個中全都被開啟了，所以樣本顯示指示是有效的，而不是失效；它沒有做到的是在那個專案內觸發。交接檔是由人按需指名的；對話紀錄顯示 9 個工作階段有開啟紀錄，相對於 148 個提到檔案的工作階段（如上方更正所述，這個數字被 git status 快照灌水）以及 17 個我指名了檔案的工作階段；而因為那 17 則訊息中有些似乎帶有貼上的內容，這些數字無法得出指示的失效率。證據能支持的結論比較窄：假設的注入應該對照執行框架加以驗證，而在必須確定載入的地方，由執行框架執行的注入（`MEMORY.md` 中的索引條目、`@` 參照、hook）是確保載入的一種方式。這是一個提議，不是量測過的比較。

**紀錄與視圖。**[儲存的歷史與模型上下文](../concepts/stored-history-and-model-context.md)區分了持久的紀錄與選取出的視圖。封存檔是紀錄，120 行的檔案是視圖。重複的情形顯示兩者需要各自的維護規則；視圖的上限並不代表紀錄也有任何規則。

**觀察與推論。** 日記範本已經把「我學到什麼」與「洞見與想法」分開，而洞見卡片帶有 `source:` 路徑，這正是[觀察與推論出的記憶](../concepts/observations-and-inferred-memories.md)所建議的出處標記。設計的這個部分是成立的。

**以整檔改寫進行維護。**[模式 4](../lectures/07-agent-memory-architectures.md#pattern-4-memory-maintenance-pdf-pages-57-66) 把 ADD、UPDATE、DELETE 和 NOOP 描述為對個別記憶的操作。我的合併步驟則要求一次 LLM 呼叫，在行數上限下一次對整個檔案套用這四種操作。這樣做很簡單，也產生了正確的 NOOP，但也意味著一次錯誤的合併就可能改寫每一行，而且沒有逐項的歷史。受管區塊事件是來自另一個工具的同一種風險。

**以上限遺忘，而非以相關性遺忘。**[第 5 部分](../lectures/07-agent-memory-architectures.md#choosing-what-to-remember-and-what-to-forget)指出，在寫入時無法得知未來的相關性。硬性的行數上限是依數量遺忘。設計中唯一要求在刪除任何東西之前先有證據的地方，位於記憶系統之外：一份 3 月的決策紀錄說，在刪減功能之前要先稽核 30 天的 git 歷史，而同一天的 commit 在估計 215 個同步檔案中有三分之二沒被使用之後，移除了三個同步規則樹中的兩個。

**儲存的記憶是一種暴露風險。**[第 5 部分](../lectures/07-agent-memory-architectures.md#privacy-and-user-control-knowing-is-different-from-disclosing)區分了「知道某件事」與「被允許揭露它」。兩份交接快照中的帳密條目，就是這個問題最直白的版本：我讓每個工作階段第一個去讀、有時還會貼進開場訊息的那個檔案，也是最可能被 commit 或寄出的檔案，而寫在那裡的機密，預設就會揭露給之後的每一位讀者。

**診斷這次失效。** 第 7 講的[診斷順序](../lectures/07-agent-memory-architectures.md#practical-extension-diagnose-where-a-memory-failure-occurred)區分了保留、檢索、詮釋與結果。依照這個順序，保留是有效的（檔案存在且有被維護），而檢索在執行框架這一層失效了：設計預期的自動載入對主題檔並不存在，而備援指示在可觀察的期間內只在專案外觸發。詮釋與結果則從未走到。如果沒有對話紀錄的計數和文件的查核，自然會得出的診斷是記憶內容沒有用。但內容其實從未被測試過。

另一篇相關筆記[從觀察到規則](observation-to-rule-promotion.md)描述了另一套個人系統，它具備這套系統缺少的東西：提升門檻、依記憶角色分流，以及一個量測使用情形的獨立階段。

上文中凡是把課堂概念套用到這套系統的段落，那種套用是我的解讀，不是課程的主張。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

<a id="open-questions"></a>

### 開放問題

- 一條常設的「規劃前先讀這個」指示，是否有可能成為可靠的檢索觸發條件？還是檢索永遠需要是一次工具呼叫，或是由執行框架執行的注入？
- 交接檔是我在工作階段開始時指名的那些檔案，而對話紀錄顯示只有部分工作階段開啟了它們。要怎樣才能讓同樣的檔案送達一個排程的、無人看管的執行，那裡根本沒有人會指名它們？
- 行數上限容易執行，也容易稽核。針對個人學習內容、以相關性為基礎的保留規則，需要什麼才能同樣容易查核？

<a id="evidence-boundary"></a>

### 證據範圍

設計方面的說法可以從公開 repo 引用。使用數據來自以腳本掃過仍存在的本機工作階段對話紀錄，只涵蓋 2026 年 9 月和 10 月；管線實際運作的那幾個月無法觀察。讀取的計算方式是 `Read` 工具呼叫加上提到該路徑的 Bash 指令，所以透過其他途徑的讀取會被漏掉。關於工作階段開始時載入什麼的文件說法，來自 2026-10-16 讀到的 Claude Code 記憶頁面；我沒有查證該頁面在 2 月時怎麼寫。日記日期與記憶檔大小來自本機版本，它比公開 repo 更新。交接檔位於私人 repo；結構、大小、編輯次數與行數增減來自以腳本掃過這些檔案及其 git 歷史，除了段落名稱之外，我沒有引用其內容。我對通知工作無聲降級所給的原因，是事後的歸因，不是根本原因分析。我沒有進行過在上下文中有、無濃縮記憶的工作階段之間的對照比較。發表之後發現了計數上的兩個問題，已在上方的更正中說明：工作階段總數包含一個應用程式透過 CLI 發出的自動化呼叫，而提及次數包含 Claude Code 在工作階段開始時附上的文字。
