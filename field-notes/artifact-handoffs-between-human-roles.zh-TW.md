<!-- translated-from: field-notes/artifact-handoffs-between-human-roles.md @ 072c44b08eb3af77a8d58fbaef41fb19f2150b8f -->
<a id="what-crosses-the-role-boundary-when-each-person-brings-their-own-agent-artifacts-and-handoff-records-across-a-software-development-lifecycle"></a>

# 每個人各自帶著自己的代理人時，什麼會跨越角色邊界？軟體開發生命週期中的產出物與交接紀錄

**貢獻者：** [@max9159](https://github.com/max9159)

**來源類型：** 個人經驗，附上我自己開源工具的簡短導覽。

**證據基礎：** 這是我在公司內部多人開發工作中使用 Agent Context Store（ACS，我自己寫的工具）的第一手紀錄。業務分析師（BA）、系統分析師（SA）、開發者（DEV）與 QA 這幾個角色由不同的人擔任，每個人都搭配自己的程式開發代理人工作。以這種方式在不同人之間傳遞的真實任務不超過五件，涵蓋 BA 到 SA、SA 到 DEV、DEV 到 QA。每次交接我都是兩方之一，或是在場。任務、工單與程式碼屬於公司資訊，不在此描述。我沒有記錄後續提問或重工，也沒有做任何比較，所以這篇筆記不報告任何經過量測的效益。關於工具的描述，來自它在 [v0.3.1](https://github.com/max9159/agent-context-store/tree/v0.3.1) 的公開原始碼。

**課程連結：** [第 8 講：交接](../lectures/08-multi-agent-systems.md#handoff-transfer-ownership-of-the-interaction)（PDF 第 37 頁）；[第 8 講：團隊的成本](../lectures/08-multi-agent-systems.md#what-the-team-costs)（PDF 第 12 頁）；[共享狀態與任務所有權](../concepts/shared-state-and-task-ownership.md#give-different-records-different-jobs)；[代理人溝通與委派](../concepts/agent-communication-and-delegation.md#communication-does-not-settle-ownership-or-authority)。

<a id="case-and-context"></a>

## 案例與背景

<a id="the-question"></a>

### 問題

在我們團隊裡，一項需求會依序經過 BA、SA、DEV、QA。每個角色都是一個人，每個人都在自己的工作階段（session）裡搭配一個程式開發代理人。

BA 完成時，BA 的代理人工作階段已經知道很多事：需求本身、過程中出現的問題、被淘汰的選項。SA 的代理人則從一個全新的工作階段開始，可能還是不同的工具，對這些一無所知。那麼，什麼應該跨越這道邊界？

<a id="two-ways-to-do-it"></a>

### 兩種做法

**傳遞對話。** 交出聊天紀錄，或讓每個角色的代理人都在同一個共享上下文中。我沒有做這個。共享上下文會隨著每個角色不斷變大，而且無法告訴你哪幾行是決定、哪些是做到一半被放棄的。這是設計上的判斷，不是我試過並量測的結果。

**傳遞紀錄。** 每個角色留下一組固定的文件。預設情況下，BA 撰寫需求規格、使用者故事（user story）和驗收條件；SA 撰寫設計文件、決策紀錄和 API 設計；DEV 撰寫實作說明和單元測試說明；QA 撰寫測試計畫和簽核。接著由一份交接紀錄把下一個角色指向這些文件。它們是放在 Git 裡的純 Markdown 檔案，所以會比寫下它們的工作階段活得更久，可以像程式碼一樣做 diff 和審查，任何代理人工具都能讀取。這就是我做的東西。

<a id="what-actually-crosses"></a>

### 實際跨越的是什麼

ACS 是一個命令列工具，加上每個角色一份技能（skill）檔案。技能告訴代理人該執行哪些指令；人負責描述工作並審查產出。所有東西都落在一個資料夾，也就是 store。store 可以放在專案的 repository 裡，也可以放在獨立的 repository。無論哪種，它都是 Git 裡的純檔案：ACS 不執行任何 Git 指令，所以把 store 交給下一個人，就是一般的 push 和 pull。

```mermaid
flowchart LR
    subgraph S["Sender, e.g. BA, with their agent"]
        C1["Chat session<br/>stays here"]
    end
    subgraph ST["Store: plain files in Git"]
        A["Artifacts"]
        H["Handoff record"]
        P["Context package"]
    end
    subgraph R["Receiver, e.g. SA, with their agent"]
        C2["New chat session"]
    end
    C1 -->|"agent writes"| ST
    ST -->|"agent reads"| C2
    C1 -.->|"handoff prompt, pasted by a person"| C2
```

*傳送方的對話從未離開他的工作階段。接收方的代理人從 store 開始，再加上一段由人貼上的簡短提示詞。*

| 跨越的東西 | 它是什麼 |
| --- | --- |
| **產出物（Artifacts）** | 上面列出的那些文件，依範本撰寫。每份都有一個標頭，包含狀態和核准狀態。 |
| **交接紀錄（Handoff record）** | 一個小檔案，寫明傳送角色、接收角色，以及該任務的文件。 |
| **上下文套件（Context package）** | 為接收角色挑選的文件路徑清單。它指向檔案，不複製檔案。 |
| **交接提示詞（Handoff prompt）** | 傳送方代理人完成時印出的一段簡短訊息：什麼已就緒、套件在哪裡、還有什麼未決。它的用途是貼進接收方代理人的工作階段。 |

對話留在原地。store 裡沒有任何東西保存聊天紀錄。

檔案是看得見的部分。在檔案之外，工具會處理人們常常略過的簿記工作：

- **告訴接手的角色目前處境。** 一個指令就能列出哪些上游文件存在、哪些缺少，以及這個角色預期要產出什麼。
- **讓一個任務的文件集中在一起且可追溯。** 每份文件都有穩定的 ID，放在該任務的資料夾裡，標頭中有一欄記錄它所依據的來源。技能會告訴代理人填寫這一欄。
- **交接過大時發出警告。** 套件會回報估計大小與預算的比較。超過門檻時，技能會告訴代理人把工作拆成各自完整的階段文件，絕不依任意長度切分，也絕不依賴聊天記憶。
- **讓任務可以從接力的中途開始。** 不是每個任務都從 BA 開始。後面的角色也可以作為起點，它的技能會讓代理人記錄一筆來自「system」的交接，讓 store 顯示前面的角色並未執行。
- **記錄發生了什麼。** 工具建立的每份文件、每次交接和每個套件，都會在各任務下留下一筆帶時間戳記的紀錄，本機看板則顯示每個任務正在等哪個角色。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="what-the-tool-checks-and-what-it-leaves-to-people"></a>

### 工具檢查什麼，又把什麼留給人

簡單說：工具檢查文件是否存在，以及它們的狀態欄位寫了什麼。其他一切都要靠人。

- **以程式碼檢查。** `acs handoff check --from <role> --to <role> --task <id>` 在缺少必要的文件類型，或文件不在要求的狀態時會失敗（[CLI](https://github.com/max9159/agent-context-store/blob/v0.3.1/src/packages/cli/src/index.ts#L589-L601)、[`checkHandoffPolicy`](https://github.com/max9159/agent-context-store/blob/v0.3.1/src/packages/core/src/index.ts#L1815-L1853)）。接收方的技能使用的就是這種形式（[SA 技能](https://github.com/max9159/agent-context-store/blob/v0.3.1/src/packages/cli/agent-config/skills/acs-sa/SKILL.md#L35-L40)）。另一種形式 `acs handoff check <id or path>` 只檢查交接紀錄的結構，以及它列出的檔案是否存在（[CLI](https://github.com/max9159/agent-context-store/blob/v0.3.1/src/packages/cli/src/index.ts#L603-L611)、[`checkHandoff`](https://github.com/max9159/agent-context-store/blob/v0.3.1/src/packages/core/src/index.ts#L1189-L1225)）。
- **是指示，不是強制。** 當存在上游交接時，接收角色的技能會告訴代理人在開始前執行 `--from --to --task` 檢查。如果代理人略過它，或檢查失敗，也沒有任何東西會擋下下一個指令。
- **留給人。** 內容是否正確，以及誰核准了它。在 BA、SA 和 QA 的交接點，技能會告訴代理人去問一個人，然後由代理人自己設定核准欄位（[BA 技能](https://github.com/max9159/agent-context-store/blob/v0.3.1/src/packages/cli/agent-config/skills/acs-ba/SKILL.md)）。工具會讀取這個欄位。對於這些文件核准，它不會記錄是誰說了好。另外，`acs handoff approve` 會把一筆交接紀錄標記為已核准，並蓋上時間戳記，如果呼叫者有提供，也會寫上審查者名稱（[CLI](https://github.com/max9159/agent-context-store/blob/v0.3.1/src/packages/cli/src/index.ts#L628-L644)、[`approveHandoff`](https://github.com/max9159/agent-context-store/blob/v0.3.1/src/packages/core/src/index.ts#L1310-L1317)）。沒有任何角色技能會呼叫它。這個名稱沒有經過身分驗證，所以它顯示的是呼叫者提供的內容，而不是誰核准了。

還有一個缺口：交接紀錄有一個摘要欄位和一個未決問題欄位，兩者一開始都是佔位文字。ID/路徑形式的檢查會接受這些佔位文字，而 `--from --to --task` 形式根本不讀交接紀錄。

<a id="what-i-saw"></a>

### 我看到了什麼

在不同人之間傳遞的任務不超過五件，跨越三道邊界：BA 到 SA、SA 到 DEV、DEV 到 QA。

在這些任務中，接手工作的人開啟新的代理人工作階段，並從交過來的東西開始：提示詞、套件，以及套件列出的文件。工作從那裡順利展開。這是我親眼所見。

我能主張的就只有這些。我沒有記錄接收方代理人實際開啟了哪些檔案、兩個人在 store 之外彼此說了什麼，也沒記錄是否有東西遺漏而之後才被發現。「接收方能夠開始」不等於「接收方擁有一切」。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

- **刻意決定什麼要跨越。** 每個人的代理人工作階段都握有下一個人的代理人不會有的上下文。如果你不去選擇要交接什麼，預設就是某人記得貼上的東西。我們選擇文件而非對話：接收方拿到的是決定，而不是得出決定的過程。預期的好處是更小、更乾淨的起始上下文，但我沒有量測。代價很明顯：傳送方沒寫下來的，就不見了。
- **問清楚「已核准」實際證明了什麼。** 在我們的設定中，一份文件的核准只證明某個欄位寫著已核准。理論上應該先問過一個人，但一個沒問就設定欄位的代理人，也會通過同樣的檢查。我們也用過工具的交接核准指令。它可以記錄審查者名稱，但那個名稱是呼叫者提供的任何內容。如果簽核對你的團隊很重要，請弄清楚你的流程是否記錄了是誰簽核的。
- **區分程式碼強制的事，和代理人被告知要做的事。** 以我們的交接檢查為例。檢查本身是程式碼：如果缺少必要的文件類型，或文件不在要求的狀態，它每次都會失敗。但沒有任何東西強制它執行。一份技能檔案告訴接收方代理人先執行它，如果代理人略過它或忽略失敗，下一個指令仍然可以執行。所以我們擁有的是一個藏在提醒背後的可靠檢查，而不是一道關卡。你透過提示詞或技能檔案交給代理人的任何規則，都有同樣的缺口。
- **交接不是免費的，所以要挑選邊界。** 每一道邊界都意味著文件、一筆紀錄和一個套件。我沒有量測成本，而這些證據也無法說明哪些邊界值得付出這些成本。在把每一道邊界都正式化之前，值得先問一問。

<a id="course-connections"></a>

## 課程連結

[第 8 講的交接](../lectures/08-multi-agent-systems.md#handoff-transfer-ownership-of-the-interaction)把控制權轉移給接收方代理人，相關的對話紀錄與任務細節也隨之移交（[PDF 第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=37)）。在這裡，兩個代理人屬於不同的人，而且我選擇不轉交紀錄，所以由文件代替它。把人與人之間的接力稱為課程意義上的交接，是我的解讀，不是課程的主張。

[課程列出的團隊成本](../lectures/08-multi-agent-systems.md#what-the-team-costs)包含資訊遺失：一次交接可能漏掉下一個代理人需要的證據或限制（[PDF 第 12 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=12)）。傳遞紀錄是刻意接受這個風險。至於遺失了什麼（如果有的話），我沒有統計。

[共享狀態與任務所有權](../concepts/shared-state-and-task-ownership.md#give-different-records-different-jobs)讓不同的紀錄承擔不同的工作。依我的解讀，交接紀錄是 ACS 中最接近任務帳本（task ledger）的東西，而且完全沒有任務認領（task claim）：沒有任何東西記錄是哪個人接下了任務。

[代理人溝通與委派](../concepts/agent-communication-and-delegation.md#communication-does-not-settle-ownership-or-authority)指出，一則訊息並不能確立權限。這裡也一樣：一個「已核准」欄位回報了一次核准，但它不是核准確實發生的證明。

兩篇相關的實務筆記：

- [從截圖規格到兩人團隊的 UAT 瓶頸](visual-contracts-for-a-two-person-agent-build.md)中，兩個人先就一個規格 PR 達成共識，工程師才把工作交給代理人執行框架（harness）。這篇筆記則有四個角色，每個角色各有自己的代理人。
- [每一層只以自己的身分簽署](approval-ownership-in-agent-hierarchies.md)探討在多層代理人工作階段之間，誰可以記錄核准、又以誰的名義記錄。我的工具在人與人之間也有同樣的缺口。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

<a id="evidence-boundary"></a>

### 證據邊界

- 這是一個團隊使用一個工具、不超過五個任務的經驗。請把它當成單一案例，而不是這種做法普遍有效的證據。
- 工具是我寫的。我傾向於看到它運作良好，請據此衡量我的陳述。
- 觀察是第一手的，但沒有記錄：沒有後續提問、遺漏項目或重工的紀錄。
- 沒有與傳遞聊天紀錄的做法比較，也沒有與不使用此工具的做法比較。
- 工具描述是我對 v0.3.1 原始碼的解讀，不是任何檢查在真實任務中執行或失敗了幾次的統計。

<a id="open-questions"></a>

### 未解問題

- 能讓接收方開始工作的最小交接紀錄是什麼？
- 傳送方是否應該在建立交接之前，以程式碼執行同樣的檢查？那仍然無法證明有人核准過。
- 能否把核准綁定到一個經過身分驗證的人，而不是任何代理人都能編輯的欄位，或任何呼叫者都能提供的名稱？
- 哪些邊界小到不值得留下一筆紀錄？
