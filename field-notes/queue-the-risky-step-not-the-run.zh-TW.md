<!-- translated-from: field-notes/queue-the-risky-step-not-the-run.md @ eb9136738cb8ff4981ef04e696f81c88cd77118e -->
<a id="queue-the-risky-step-not-the-run-what-a-coding-agent-does-with-risky-steps-while-its-user-is-away"></a>

# 排隊等待的是有風險的步驟，而不是整個執行：使用者不在時，程式開發代理人如何處理有風險的步驟

**貢獻者：** [@21-BreakinCode](https://github.com/21-BreakinCode)

**來源類型：** 個人經驗；對貢獻者自己的 Claude Code 外掛的實作研究

**證據基礎：** 外掛的設計日誌、一次簡短測試的輸出，以及 13 個任務的決策日誌。這些任務是貢獻者自己的，時間從 2026-12-06 到 2026-12-09。外掛和日誌都不公開。筆記會引用它所用到的紀錄。工單編號、名稱和服務名稱都以［方括號］取代。[examples/queue-risky-step](../examples/queue-risky-step/README.md) 中有一個可執行的範例展示這條規則。它是一個簡化的模型，不是外掛的程式碼。數字來自人工清點日誌。沒有進行對照比較。這些經驗是提議，不是量測結果。草稿由 AI 助理協助撰寫，並由貢獻者對照日誌檢查過。

**課程連結：** [第 19 講：持續循環中的一次短暫執行](../lectures/19-proactive-agents.md#one-brief-run-in-an-ongoing-cycle)；[第 17 講：錯誤的行動](../lectures/17-safety-and-risks.md#wrong-action-helpful-intent-can-exceed-appropriate-authority)；[執行期監控與監督](../concepts/runtime-monitoring-and-oversight.md)；[持久執行與重試](../concepts/durable-execution-and-retries.md)

<a id="case-and-context"></a>

## 案例與背景

<a id="the-question"></a>

### 問題

我在離開鍵盤的時候，會讓一個程式開發代理人（Claude Code）執行長時間的任務。有些步驟會改變其他人看得到的東西：push、PR、工單更新。我把這些稱為有風險的步驟。如果代理人停下來詢問某個有風險的步驟，整個任務就要等到我回來。如果它不問，就會有一個我沒有核准的步驟送出去。

這篇筆記的問題是：當沒有人在場核准有風險的步驟時，什麼必須等待，什麼可以繼續執行？

<a id="the-setup"></a>

### 設定

我為 Claude Code 寫了一個外掛，叫做 wStack。這個外掛把每個程式開發任務分成四個階段執行：

1. Spec：代理人寫下它要做什麼，由我核准。
2. Execute：代理人進行修改。
3. Verify：第二個代理人對照 spec 審查修改。
4. Deliver：代理人交付結果，例如一次 push 或一個 PR。

外掛把每個任務顯示為一個 HTML 頁面。每經過一個階段，頁面就多一個區段。下面第二張圖顯示了這個頁面。

每個 repository 中有兩個設定，控制代理人能自行做什麼：

| | 遠端步驟：執行 | 遠端步驟：暫停 |
| --- | --- | --- |
| 由我回答 | 代理人會問我它的問題。有風險的步驟會執行，外掛會記錄下來。 | 代理人會問我它的問題。無法復原的步驟、push 到主分支，以及合併，會先問我。 |
| 由代理人回答 | 代理人自行決定，並記錄每個決定。有風險的步驟會執行，外掛會記錄下來。 | 代理人自行決定，並記錄每個決定。每個其他人看得到的步驟都會在佇列中等待。 |

「由代理人回答」是我不在時的設定。「遠端步驟：暫停」是用於其他人也在使用的 repository。這兩個設定都只有我能變更。下面設計日誌的第 2 項顯示了這一點在哪裡失效。

守門的是一個 hook。hook 是 Claude Code 在每次工具呼叫之前執行的一項檢查。

假設由代理人回答，且遠端步驟為暫停。那麼守門機制會攔下每一個其他人看得到的 shell 指令，並把它存進佇列。這些指令是 git push、PR 或 issue 的寫入、工單寫入、映像檔 push，以及部署。守門機制也會把任何它看不懂的指令放進佇列。

任務保持開啟，代理人繼續進行不需要核准的步驟。到了 Deliver 階段，任務停下來，只問我一個問題：「要交付佇列中的步驟嗎？」（"Ship the queued steps?"）我回來後，選擇 Ship 或 Wait。

<a id="a-contrast-the-whole-run-waits"></a>

### 對照：整個執行都在等待

這個 wiki 中的一個 PR [#247](https://github.com/bohr109/cs329z-learning-notes/pull/247)（撰寫本文時仍開啟中）描述了另一種結果。一個權限提示讓一個持續運作團隊的協調代理人卡住了大約五個半小時。傳給它的訊息和一則稽核通知，都等到那個人回答才處理。其他代理人則繼續工作。那篇筆記把「等待時保存狀態並結束執行」列為尚未嘗試。

![從使用者離開到回來的兩條時間軸。上方：執行停在一個提示上，之後的所有工作都在等待。下方：只有有風險的步驟在佇列中等待，任務的其餘部分繼續執行。使用者回來時，選擇 Ship 或 Wait。](../resources/lecture-19/queue-the-risky-step.svg)

上方的線是被卡住情況的示意圖，不是 #247 中資料的複製。下方的線是我的外掛的設計。

<a id="what-the-person-sees-on-return"></a>

### 使用者回來時看到什麼

![任務頁面在四個時刻的樣子。在 Spec 時，頁面顯示計畫。在 Execute 時，顯示修改，佇列區段出現第一個被暫停的步驟。在 Verify 時，顯示審查結果。在 Deliver 時，頁面只問一個問題「要交付佇列中的步驟嗎？」，使用者選擇立即 Ship 或 Wait。](../resources/lecture-19/queue-review-on-the-task-page.svg)

這張圖是設計的示意，不是 13 個有記錄的任務中的某個頁面。

使用者不需要讀終端機。他們只要開啟一個頁面。佇列區段列出每一個被暫停的步驟。決策區段列出代理人自行做出的每一個選擇。使用者讀完兩者，然後回答一個問題。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="what-i-inspected"></a>

### 我檢視了什麼

1. 外掛的設計日誌：關於那次簡短測試、重新命名的設定，以及變更過的設定的條目。
2. 每個在由代理人回答時執行的任務的決策日誌。每一列包含問題、決定、選項和影響。有 13 個任務資料夾有這份日誌，總共 44 列。
3. 任務資料夾中的佇列檔案。當有步驟在佇列中等待時，Deliver 階段會寫入這個檔案。

<a id="what-the-decision-logs-show"></a>

### 決策日誌顯示了什麼

我人工整理了這 44 列：

| 決策類型 | 列數 | 例子（已一般化） |
| --- | --- | --- |
| 本機的選擇：名稱、格式、程式碼做法，或在沒有某個選用檔案的情況下繼續 | 33 | 「用 annotated 還是 lightweight tag？Annotated。」 |
| 代理人回答了「要交付這個任務嗎？」並交付了 | 7 | 3 列引用了我先前要做到發布為止的指示。1 列只有本機 commit 要交付。3 列只引用了通過的審查。 |
| 留給我的遠端步驟 | 4 | 一次工單狀態變更、對四張相關工單的編輯、一次 PR 描述的編輯，以及在正式環境開啟一個監控代理人 |

在 4 個被暫停的列中，有 3 列代理人選擇了不改變任何遠端狀態的選項。在第四列中，工具沒有可執行該步驟的指令。代理人回報了這個缺口，沒有設法繞過它。以下引用這些列（已遮蔽）：

| 代理人面對的問題 | 它記錄的決定 |
| --- | --- |
| 要在正式環境開啟［監控］代理人嗎？ | 「關閉。只有 development 和 staging 會設 `ENABLED: true`。[...] 關閉能讓工作保持在本機且容易復原。」（"Off. Only development and staging get `ENABLED: true`. [...] Off keeps the work local and easy to undo."）後來我決定在正式環境開啟。 |
| 一個排程工作必須把［工單］移到 In Progress 並指派給［某人］，但工單工具沒有可做這兩件事的指令 | 「讓這個工作只留言，並向使用者回報這個缺口。［工單］技能說要請求［工具］的擴充功能，而不是繞過它」（"Keep the job comment-only and report the gap to the user. The [ticket] skill says to ask for a [tool] extension, not to work around it"） |
| 要起草對相關［工單］的編輯嗎？ | 「現在不要。使用者先要求一個說明，而且不在時不會寫入任何［工單］。」（"Not now. The user asked for an explanation first, and no [ticket] write happens while away."） |
| ［PR］範圍：PR 中有［約 950 行測試案例］ | 「現在不做遠端變更。建議：保留這份 diff，並在 PR 內文中加一行範圍說明 [...]。等待使用者。」（"No remote change now. Recommend: keep the diff and add one scope line to the PR body [...]. Waits for the user."） |

在第一列中，我後來做了和代理人不同的決定。

只引用審查的那 3 列「要交付這個任務嗎？」寫的是：「交付，因為關卡以 0 個阻擋性發現通過（1 個非阻擋性的設計發現仍未解決）」（"Deliver, because the gate passed with 0 blocking findings (1 non-blocking design finding stays open)"）、「交付，因為關卡通過且審查有 0 個阻擋性發現」（"Deliver, because the gate passed and the review has 0 blocking findings"），以及「交付：關卡通過、0 個阻擋性發現、［spec 檢查］通過、完整測試套件 114 個檔案通過。」（"Deliver: gate pass, 0 blocking findings, [spec checks] pass, full suite 114 files pass."）

這裡的「關卡」（"the gate"）指的是 Verify 階段的審查。

13 個資料夾中沒有任何一個有佇列檔案。日誌沒有記錄每個任務中遠端步驟是否為暫停。所以這並不能證明佇列是開著的、只是什麼都沒攔下。日誌記錄的每一次暫停都來自代理人。

<a id="a-runnable-illustration"></a>

### 一個可執行的示意

[examples/queue-risky-step](../examples/queue-risky-step/README.md) 用大約 200 行、不需要額外套件的 Python 模擬這條規則。它是給讀者用的簡化模型，不是外掛的守門機制。它的示範在由代理人回答、遠端步驟為暫停的情況下，執行一個有七個步驟的任務。其中兩個步驟是其他人看得到的：一次分支 push 和一個 PR。第三個步驟 `gh pr checks` 需要那個 PR。

```text
  wait : 2 of 7 steps done, queued for the person: []
  queue: 4 of 7 steps done, queued for the person: ['git push origin feat/retry', 'gh pr create --fill', 'gh pr checks']
```

用「wait」時，第一個看得到的步驟就讓執行停下來，它和之後的四個步驟都在等待。用「queue」時，每一個不需要佇列中步驟的本機步驟都會完成。`gh pr checks` 和它所需要的 PR 一起等待。使用者回來時面對三個排隊的步驟和一個問題。

<a id="what-the-design-log-shows"></a>

### 設計日誌顯示了什麼

1. 當 Claude Code 略過它自己的權限提示時，hook 仍然會攔下指令。一次簡短測試以略過所有權限提示的模式啟動 Claude Code，並搭配一個會詢問的測試 hook。狀態列顯示 `bypass permissions on`。輸出如下：

   ```text
   Bash(echo WSTACK_SPIKE)
    Hook PreToolUse:Bash requires confirmation for this command:
    spike [plugin:guard-ask]
    Do you want to proceed?
    > 1. Yes   2. No
   ```

   所以在一次測試中，會詢問的 hook 在那個模式下仍然觸發了。這次測試沒有執行守門機制本身。
2. 變更設定的指令本身就是一個有風險的步驟。一開始，這個指令要求代理人在 shell 中執行一個腳本。守門機制攔下了那次 shell 呼叫。所以切換在任務進行到一半時失敗了，我必須手動執行腳本。修正方式是在代理人讀取指令之前就先執行腳本。這個修正也打開了一個漏洞：代理人現在能夠自己啟動這個指令，並切換由誰回答。現在有一個旗標關閉了穿過這個漏洞的其中一條路徑。日誌寫道：「`disable-model-invocation: true` 現在是唯一能阻止模型透過這個技能翻轉回答者的東西。」（"`disable-model-invocation: true` is now the one thing that keeps the model from flipping the answer through the skill."）這個旗標阻止代理人自行啟動這個指令。我沒有測試代理人是否能用其他方式變更設定，例如編輯設定檔。所以這個旗標並不是授權規則。那條規則是一項獨立的需求：只有使用者本人能變更由誰回答，不論透過哪一條路徑。這個旗標只在一條路徑上滿足了它。
3. 設定名稱改了兩次。最初的名稱是 `night` 和 `day`。它們描述的是時間，而不是由誰決定。狀態列在下午顯示「night」。第二次的名稱是 `away` 和 `here`。它們仍然沒有說明由誰回答。目前的名稱說清楚了：`answer: me` 或 `answer: llm`。
4. 一個被移除的設定留在檔案中，看起來仍然有效。曾經有一個時鐘會在固定時段切換由誰回答。我移除了這個時鐘，而外掛不發出任何訊息就忽略了那些舊的行。日誌記錄了結果：「由於沒有任何提示，15 個本機 wStack.yaml 檔案中有 14 個保留了 `flip: llm` 或 `away_window:` 這一行，而使用者把它們當成有效的設定。」（"With no note, 14 of 15 local wStack.yaml files kept a `flip: llm` or `away_window:` line, and the user read them as live settings."）之後的一個版本讓狀態指令會指出每一行失效的設定。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

這些是來自單一使用者設定的提議。沒有一項是量測出來的比率。

1. 暫停有風險的步驟，而不是整個執行。讓執行停下來的提示，也會讓之後每一個安全的步驟停下來。佇列讓安全的步驟能夠完成，而有風險的步驟則等待使用者。這有兩個代價。守門機制看不懂的無害指令也會等待。真正的守門機制不會追蹤哪個步驟需要哪個步驟，所以一個需要佇列中某步驟的後續步驟，會在沒有它的情況下執行。模型展示了一種修正方式：這樣的步驟和它所需要的步驟一起等待。
2. 在這 13 個任務中，每一次有記錄的暫停都來自代理人，而不是來自守門機制。它依照自己的規則「選擇容易復原的本機選項」暫停了 3 個有風險的步驟。第四個步驟沒有執行，是因為工具沒有可用的指令，而代理人回報了這個缺口。我無法把這和守門機制的佇列做比較，因為日誌沒有顯示哪些任務開啟了佇列。取捨在於：代理人的規則只有在代理人遵守它時才有效。不論代理人如何決定，Claude Code 都會對它比對到的 shell 指令強制執行守門機制。
3. 由誰回答的設定，本身也是一個有風險的步驟。如果代理人能把它切換成自己，那麼其他每一個守門機制都只差一次呼叫就會被關掉。把這個切換當成合併來對待：只有使用者本人能做。在我的外掛中，一個旗標擋住了一種切換方式，而我沒有測試其他方式。
4. 在這個外掛中，說明由誰決定的設定名稱效果比較好。`night` 描述的是時間，`away` 沒有說明由誰回答。`llm` 指名了由誰回答。凡是需要一張表才能解釋的名稱，我都改了名。
5. 被移除的設定如果會產生錯誤，會比較安全。當外掛不發出任何訊息就忽略舊的行時，我把它們當成仍然有效。
6. 「要交付這個任務嗎？」是一個需要判斷的決定，而代理人做了 7 次。其中 3 列只引用了通過的審查。如果使用者沒有說要做到哪裡，光是審查通過，作為交付的理由是薄弱的。

<a id="course-connections"></a>

## 課程連結

[第 19 講](../lectures/19-proactive-agents.md#one-brief-run-in-an-ongoing-cycle)（[投影片，PDF 第 19 到 20 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=19)）描述了一個需要核准的執行。該執行可以保存它的狀態並結束。當答案到來時，由另一個執行接續。我的外掛做的是另一件事：執行繼續進行，只有有風險的步驟在等待。我認為這兩個想法可以搭配使用。佇列讓安全的工作持續推進，而保存的狀態讓被暫停的步驟之後能夠繼續。

講者也指出，權限和寄件匣（outbox）是需要額外設計的兩個部分（[錄影，15:44](https://youtu.be/qGPH0rxoBwE?t=944)）。佇列加上單一問題「要交付佇列中的步驟嗎？」，是同時針對這兩者的一種設計。

在[第 17 講](../lectures/17-safety-and-risks.md#wrong-action-helpful-intent-can-exceed-appropriate-authority)中，講者說在 1,000 個步驟中的每一步都詢問使用者，大概是行不通的（[錄影，26:11](https://youtu.be/svGRZtwuUs4?t=1571)）。這個案例是一種回答：只針對其他人看得到的步驟詢問，而且只在使用者回來時問一次。

[執行期監控與監督](../concepts/runtime-monitoring-and-oversight.md)涵蓋了在代理人行動時執行的檢查。守門機制就是這樣的檢查。經驗第 2 點補充：在這個案例中，每一次有記錄的暫停都來自代理人，而不是來自這項檢查。

相關筆記：[hook 是防護機制，技能是建議](hooks-as-guardrails-skills-as-advice.md)解釋了為什麼 hook 會強制執行規則，而技能只是給出建議。設計日誌的第 2 項顯示了相反的風險：一個會執行指令的技能，可能讓代理人變更 hook 的設定。[代理人階層中的核准所有權](approval-ownership-in-agent-hierarchies.md)探討的是哪個工作階段擁有一項核准。這篇筆記探討的則是核准在什麼時候發生。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

- 一個人、一個外掛、四天內的 13 個任務。這些數字只描述這四天。
- 我沒有讀取守門機制的佇列儲存。如果守門機制在任務進行到一半、Deliver 階段之前，把一個有風險的 shell 指令放進佇列，上面的數字不會包含它。
- 守門機制只監看 shell 指令。透過其他工具發出的貼文，例如聊天或工單訊息，不會經過佇列。那 4 個被暫停的列之所以留下，是因為代理人的選擇。
- 日誌沒有記錄被暫停的步驟等了多久，也沒有記錄我後來是交付了它還是放棄了它。
- 決策日誌沒有記錄每個任務的遠端步驟設定。所以我無法說出 7 個已交付的任務中，哪些是在佇列開啟的情況下執行的。
- 待解問題：代理人是否應該回答「要交付這個任務嗎？」，還是那必須永遠等待使用者，就像合併一樣？
- 尚未嘗試：如第 19 講所描述的，在佇列中的步驟等待時，保存工作階段狀態並結束執行。
