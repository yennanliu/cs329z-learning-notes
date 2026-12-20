<!-- translated-from: field-notes/hooks-as-guardrails-skills-as-advice.md @ 7bd5b8ddf06062c96157886a48c1695a0b7a6d4e -->
<a id="hooks-as-guardrails-skills-as-advice-deciding-where-a-rule-lives"></a>

# Hook 是防護機制，skill 是建議：決定一條規則該放在哪裡

**貢獻者：** [@ishoplus](https://github.com/ishoplus)

**來源類型：** 設計並測試一個開源程式開發代理人外掛（[vibe-guard](https://github.com/ishoplus/vibe-guard)，0.6.0–0.7.0 版，2026 年 9 月至 10 月）的個人經驗，加上一次模擬的端到端執行。

**證據基礎：** 外掛的 hook 與 skill 原始檔、它的單元測試、一次在 2026-09-21 記錄下來的模擬執行（Claude Code `claude -p`、Sonnet、一位照腳本扮演的「新手」使用者、十一個階段），以及 2026-10-10 在 Claude Code 與 Codex 0.155.1 上進行的端到端 hook 檢查。目前還沒有真人新手使用過它；這次執行中的「使用者」訊息，是由另一個扮演新手的程式開發代理人工作階段（Claude Code）撰寫並送出的，所以迴圈中沒有任何真人。Codex 的 hook 能力於 2026-11-02 依官方 hooks 參考文件與版本說明重新確認過（最新版本 0.166.0）。原始檔與執行紀錄都公開在 repository 中；工作階段的完整對話紀錄沒有公開。

**課程連結：** [第 6 講：比較決策的擁有者](../lectures/06-agent-design-patterns-and-scaffolds.md#compare-the-decision-owners)（控制流程在程式邏輯中，或在模型決策中，PDF 第 9–10 頁）；[第 6 講：上下文管理](../lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75)（skill 檔案作為漸進式揭露，PDF 第 70 頁）；[第 6 講：Pi 案例研究](../lectures/06-agent-design-patterns-and-scaffolds.md#part-5-pi-case-study-pdf-pages-76-83)（沒有權限檢查，PDF 第 78 與 82 頁）；[代理人執行框架設計](../concepts/agent-harness-design.md)；[工具介面與執行邊界](../concepts/tool-interfaces-and-execution-boundaries.md#where-agent-skills-fit)；[結構化輸出與驗證](../concepts/structured-output-and-validation.md)；[工作流程與代理人](../concepts/workflows-vs-agents.md)。

<a id="case-and-context"></a>

## 案例與背景

<a id="the-problem"></a>

### 問題

vibe-guard 是一個外掛，給沒有程式背景、靠著和 Claude Code 或 Codex 對話來打造軟體的人使用。同一組檔案可以在兩個宿主上安裝為外掛。它的前提是：程式開發代理人（agent）讓*寫*程式變得便宜，但*判斷*程式仍需要工程師的習慣：別把機密放進 repository、執行不可逆指令前先確認、部署前先檢查、兩次修正失敗後就別再亂猜。

這篇筆記關心的設計問題是：當我希望其中一個習慣能確實成立時，**這條規則應該寫成模型讀取的指示（skill），還是寫成宿主在模型周圍執行的程式（hook）？**

<a id="the-two-mechanisms"></a>

### 兩種機制

兩個宿主都提供同樣的兩個擴充點：

| | Hook | Skill |
| --- | --- | --- |
| 它是什麼 | 宿主在固定事件（工作階段開始、工具呼叫之前、代理人停止時）執行的腳本 | 一個帶有 `description` 的 Markdown 檔案；由模型決定是否載入並遵循 |
| 由誰決定它執行 | 宿主，每次事件觸發時都會執行 | 模型，在讀過使用者訊息與 skill 描述之後 |
| 它能做什麼 | 檢查提議的工具呼叫；允許、阻擋（exit code 2，原因回傳給模型），或詢問使用者（僅限 Claude Code） | 影響模型如何規劃、解釋與檢查自己的工作 |
| 失效模式 | 漏掉它的模式沒預料到的情況 | 從未被載入，或載入後部分被忽略 |

[代理人流水線驗證閘門](agent-pipeline-verification-gates.md)筆記描述了一條流水線，它的閘門全都寫成代理人「行動前必須讀」的 skill 檔案，並回報了一個「停下來詢問」規則被扭曲、工作仍繼續進行的案例。這個來自不同系統與貢獻者的觀察，正是這種分工想要解決的失效。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="how-the-rules-were-split"></a>

### 規則如何分配

我用的經驗法則是：**如果違規能以機械方式偵測，而且事後很難復原，就放進 hook；如果遵循它需要對情境做判斷，就放進 skill。**

Hook（4 個），讀自 `plugins/vibe-guard/hooks/`：

| 事件 | 它做什麼 | 強度 |
| --- | --- | --- |
| 寫入檔案時的 `PreToolUse` | 以十種已知的金鑰格式（Anthropic、OpenAI、AWS、GitHub、Stripe、私鑰、含密碼的資料庫 URL……）掃描新內容，略過明顯的佔位符；阻擋寫入未被 `.gitignore` 排除的 `.env` 檔案 | 阻擋（exit 2） |
| Shell 指令的 `PreToolUse` | 存在未被忽略的 `.env` 時執行 `git add -A`／`git commit -a` | 阻擋（exit 2），唯一的無條件阻擋 |
| | `git reset --hard`、在建置資料夾以外的 `rm -r`、`DROP TABLE`、`curl … \| sh`、`sudo`、強制推送，以及類似指令 | 詢問使用者，附上它會做什麼、為什麼需要確認，以及較安全的替代方案 |
| | 正式環境部署指令，或 `git push` 到被記錄為會自動部署的分支 | 詢問，並附上上線前檢查（`ship-check`）是否通過，以及之後程式碼是否有變更 |
| `Stop` | 掃描未提交的變更中是否有機密；在 Codex 上還會提交一個存檔點，找到機密時則略過 | 阻擋第一次停止，並把問題交回給模型；重複停止時發出警告並讓工作階段結束（見下文） |
| `SessionStart` | 把工作規則與 skill 清單注入上下文 | 僅負責傳遞 |

Skill（9 個）：需求訪談、專案設定、小步開發、除錯救援、白話解釋、健康檢查、上線前檢查、首次部署指南，以及事故應變。這些全都需要解讀情境：使用者的意思是什麼、某個變更算不算「小」、網站是不是真的掛了。

Hook 層中有四個選擇，比表格看起來的更不直觀：

- **大多數危險指令是詢問而非阻擋。** `git reset --hard` 與 `DROP TABLE` 都有正當用途。目標是讓使用者在後果發生前先看到它，而不是讓指令永遠不能執行。直接阻擋會讓使用者學會繞過外掛。
- **部署閘門也是詢問。** 它在確認文字中回報上線前檢查的狀態，而不是拒絕。要不要帶著已知問題上線，是使用者的決定。
- **輸入格式錯誤時，hook 會放行（fail open）。** 如果 hook 無法解析工具呼叫的內容，它就允許這次呼叫。原始碼註解寫道：防護機制不能讓正常工作卡住。這意味著 hook 的可靠程度取決於它的解析器。
- **Stop hook 只阻擋一次。** 找到機密時，hook 會略過自動存檔，並以「請把機密移到 `.env`」的要求阻擋這次停止。如果代理人再次停止，宿主會設定 `stop_hook_active`，此時 hook 會顯示警告並成功結束，即使機密仍然存在（[`autosave.py` 中的 `block_on_secret`](https://github.com/ishoplus/vibe-guard/blob/4a4941741d1ed3638afb7c801dec0ee3969e8b92/plugins/vibe-guard/hooks/autosave.py#L49-L61)；單元測試 `test_secret_second_time_does_not_block` 檢查這一點）。這是一個防止無限迴圈的出口：沒有它，一個無法或不願移除機密的代理人將永遠無法停止。這個 hook 強制執行的範圍，比它在表格中那一列看起來的更窄：機密永遠不會被自動提交，而模型會被要求移除它一次。它不會強制在工作階段結束前移除機密；那部分取決於模型是否遵循要求。

<a id="what-the-simulated-run-showed-about-skills"></a>

### 模擬執行對 skill 的揭示

2026-09-21，我執行了一個十一階段的情境，由一個程式開發代理人扮演新手使用者：新手從一個空資料夾開始做一個個人記帳網頁，接著遇到 bug、要求健康檢查、準備分享它等等。每個階段都是一個全新的 `claude -p` 工作階段（Sonnet），工具呼叫與載入的 skill 都以 stream-JSON 記錄。完整表格在 repository 的[執行紀錄](https://github.com/ishoplus/vibe-guard/blob/4a4941741d1ed3638afb7c801dec0ee3969e8b92/docs/%E8%AF%95%E8%B7%91%E8%AE%B0%E5%BD%95-2026-09-21.md)中（中文）。

八個階段載入了預期的 skill，另有兩個是在已載入的 skill 內的後續追問。沒有載入任何 skill 的那兩個階段才是有用的部分：

- **第 6 階段，應該載入卻沒有載入的 skill。** 使用者貼上一則錯誤訊息，問它是什麼意思。模型直接且正確地回答了，但沒有使用解釋 skill 的結構。表面上沒有任何東西失敗；只是 skill 的程序從未執行。修正改的是兩個地方的路由文字，skill 本身的內容沒有動：skill 的 `description` 現在寫明，貼上原始錯誤文字（`Error`、`TypeError`、`Uncaught`、`Traceback`……）時應先載入它；工作階段開始 hook 注入的 skill 清單也加上同樣的說明（"use it first when the user pastes raw error text or asks what it means"）。重新執行時它被載入了。那次重新執行同時測試了兩項變更，所以無法看出哪一項才是關鍵，而且它只是一次重新執行，不是量測過的觸發率。
- **第 9 階段，不該載入也確實沒有載入的 skill。** 使用者說「網站打不開」。事故應變 skill 是候選之一，但這個專案從未部署過；真正的原因是本機伺服器沒有在執行。模型改為檢查連接埠與程序。我判斷這是正確的。以「打不開」這幾個字為觸發條件的 hook 在這裡就會被觸發。

另一個觀察則指向相反的方向：小步開發 skill 說，一個步驟驗證後就要提交，但模型等使用者先試過才提交。它偏離 skill 的方向是更謹慎，所以我沒有動它。

<a id="what-the-hook-checks-showed"></a>

### Hook 檢查的揭示

單元測試涵蓋了兩種語言版本中的每一條 hook 規則（81 與 78 個測試，各自單獨執行時都會通過；兩個測試套件一起收集時會互相干擾，這是我還沒修的測試隔離問題）。2026-10-10，我在兩個宿主上對繁體中文版本執行端到端檢查：機密攔截、危險指令確認，以及 Codex 在停止時的存檔點，行為都符合規格。

模擬執行*沒有*以真人走過「詢問」路徑：在非互動模式下，允許清單以外的指令會被拒絕，而不是顯示在確認對話框中。

<a id="the-host-that-could-not-ask"></a>

### 無法詢問的宿主

Codex 的 `PreToolUse` 不支援「詢問」這個決定。[官方 hooks 參考文件](https://developers.openai.com/codex/hooks)寫道 `permissionDecision: "ask"` 是 "parsed but not supported yet"（已解析但尚未支援）：Codex 會把這次 hook 執行標記為失敗、回報錯誤，然後繼續執行工具呼叫。這和我在建構外掛時看到的一致，而在 2026-11-02 重新確認參考文件與版本說明時（最新版本 0.166.0）也仍然如此。因此，在 Codex 上回傳「詢問」的 hook 會讓指令照樣執行。我在 Codex 上的變通做法是：以 exit code 2 阻擋，告訴模型在對話中解釋風險並詢問使用者，只有當指令加上 `VIBE_GUARD_CONFIRMED=1` 前綴時才允許重新執行。

這個前綴由 hook 檢查，但 **「只有在使用者同意後才加上它」這條指示，是模型讀取的文字**。因此在 Codex 上，每一條「詢問」規則都從防護機制（guardrail）降級成在保證時機送達的建議。Hook 仍然保證模型會被打斷並被告知；但它不再保證會徵詢使用者。機密掃描的阻擋則不受影響，因為它們本來就不需要使用者同意。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

- **Skill 的失效是無聲的。** 解釋 skill 沒有載入時，回答仍然合理。輸出中沒有任何東西顯示有一個程序被略過了。我之所以發現，只是因為這次執行記錄了載入了哪些 skill。如果一條規則缺席時不會在輸出中被注意到，它要嘛需要 hook，要嘛需要 skill 載入的遙測紀錄。
- **Skill 的觸發條件存在於它的路由文字中。** 第 6 階段的修正改的是 skill 的描述與工作階段開始時的 skill 清單，沒有改任何指示。實務上，寫一個 skill 是兩份工作：程序本身，以及模型用來判斷程序是否適用的路由文字（無論模型在哪裡看到它）。
- **Hook 可以強制執行規則的一部分，再把其餘交回。** Stop hook 保證機密永遠不會被自動提交，但阻擋一次之後就讓工作階段結束，所以真正移除機密是留給模型的。對停止做無條件阻擋，則會用這個缺口換來可能的無限迴圈。把一個 hook 描述為防護機制時，值得明確說出到底強制執行了哪一部分。
- **Hook 只能強制執行程式能偵測的東西。** 「不要提交符合金鑰模式的檔案」是可檢查的。「用白話解釋風險」或「兩次修正失敗後就停下」則不是，所以這些留作工作階段開始時注入的規則與 skill 的程序。把判斷型規則搬進 hook，意味著要把判斷編碼成模式，而第 9 階段顯示了這會如何誤判。
- **阻擋、詢問與告知是不同的強度。** 只有一條 shell 規則會無條件阻擋。大多數 hook 是*詢問*，把決定從模型移到人身上。工作階段開始的 hook 只負責*告知*：它保證規則會進入上下文，而不保證規則會被遵循。
- **防護機制的強度取決於宿主。** 同一個 hook 檔案，在一個宿主上是硬性閘門，在另一個宿主上則是強烈的建議。在不同執行框架之間移植規則時，要檢查每個宿主的 hook API 實際支援哪些決定。
- **放行（fail-open）是有代價的選擇。** 解析錯誤時放行，能避免壞掉的 hook 讓新手的工作停擺，代價是無聲地失去保護。我是為這群使用者這樣選擇的；風險更高的系統可能會選擇拒絕（fail-closed）（比較 [fail-closed 記憶評論者](fail-closed-memory-critic.md)）。

<a id="course-connections"></a>

## 課程連結

<a id="where-control-flow-lives-applied-to-rules"></a>

### 控制流程在哪裡：套用到規則上

[第 6 講](../lectures/06-agent-design-patterns-and-scaffolds.md#compare-the-decision-owners)以控制流程所在之處對比工作流程（workflow）與代理人：工作流程比較可預測，因為控制流程在程式邏輯中；代理人比較有適應性，因為控制流程在模型的決策中（[PDF 第 9–10 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=9)）。課堂問的是*下一步*。這篇筆記則對*規則*問同樣的問題：hook 規則在固定事件時於程式邏輯中執行，skill 規則則只有在模型判斷適用時才會執行。取捨也延續了下來：hook 可預測，但只能比對模式；skill 在第 9 階段正確地隨機應變，卻在第 6 階段無聲地漏掉了。把這個光譜套用到規則上，是我的延伸，不是課堂的主張。

<a id="skills-are-a-context-mechanism-not-an-enforcement-mechanism"></a>

### Skill 是上下文機制，不是強制機制

第 6 講在上下文管理的段落介紹 skill 檔案，將其定位為**漸進式揭露**（progressive disclosure）：詳細指示不放在初始提示詞中，而是在需要時才揭露（[PDF 第 70 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=70)；Pi 的部分見 [PDF 第 81 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=81)）。這個框架解釋了第 6 階段：漸進式揭露仰賴模型辨認出時機已到，所以 skill 的 `description`，以及任何放在上下文中的 skill 清單，扮演的是路由文字的角色。Skill 控制的是*什麼能進入上下文*；這個機制中沒有任何東西保證程序會被遵循，甚至保證它會被載入。

<a id="what-pi-leaves-out-and-what-a-hook-layer-adds"></a>

### Pi 省略了什麼，而 hook 層補上了什麼

同一講的 Pi 案例研究把「No Permission Checks」（沒有權限檢查）列為 Pi 省略的功能之一（[PDF 第 78 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=78)），而它的安全性投影片說 Pi 有 "no popups to ask for permission"（沒有詢問權限的彈出視窗），所以應被視為 "always on auto-mode with no protections"（永遠處於沒有保護的自動模式）（[PDF 第 82 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=82)；另見[第 5 講，PDF 第 84 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=84)）。Claude Code 與 Codex 確實附帶權限層，而 `PreToolUse` hook 讓外掛能在其中加入規則。vibe-guard 是一個例子，展示這一層為特定使用者族群撰寫時的樣貌；而 Codex 的「詢問」缺口顯示，外掛能用上多少取決於宿主。[代理人執行框架設計](../concepts/agent-harness-design.md)頁面把*控制與停止*以及*權限*列為執行框架要決定的事項；hook 正是這兩個面向變得可由使用者設定的地方。

<a id="where-the-hook-sits-relative-to-a-tool-call"></a>

### Hook 相對於工具呼叫的位置

[工具介面與執行邊界](../concepts/tool-interfaces-and-execution-boundaries.md#where-agent-skills-fit)指出，skill 提供特定任務的指示，但不授予權限；而模型產生的呼叫只是一個請求，並不能證明操作已經執行。`PreToolUse` hook 正好位在這個請求上，介於模型的提議與執行之間。

[結構化輸出與驗證](../concepts/structured-output-and-validation.md)區分了形式、意義與權限三種檢查。用這些詞來說，機密掃描是以程式完成的**意義**檢查：一次寫入可以格式正確，卻仍含有不該寫入的東西。該頁面上的其他幾篇實務筆記回報沒有以程式進行的意義檢查；這一個範圍很窄（它只認得已知的金鑰格式），但是確定性的。「`DROP TABLE` 之前先詢問」是**權限**檢查，把決定從模型移到人身上。這個對應是我的，不是課程的。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

<a id="evidence-boundary"></a>

### 證據邊界

- 沒有真人新手使用過這個外掛。在十一階段的執行中，使用者是由程式開發代理人扮演的，不是真人；它使用單一模型、非互動模式，確認對話框從未顯示給任何人看。扮演新手的代理人提出請求的措辭，可能比真正的新手更清楚，這會讓 skill 觸發的結果看起來更好。
- Skill 觸發的觀察都是單次執行。「重新執行時有載入」指的是一次重新執行，不是比率；我沒有跨模型或跨措辭的觸發統計。
- Codex 只測試了 hook 行為與單一問題，沒有跑完整情境。Codex 的「詢問」限制以 2026-11-02（版本 0.166.0）的文件為準；參考文件說未發布的 schema 可能會新增欄位，所以這點可能會改變。
- 只在 macOS 上測試過。專家模式、實際部署與瀏覽器端 UI 都沒有測試到。

<a id="open-questions"></a>

### 未解問題

- 在正常使用中，skill 未能載入的頻率有多高？量測這點需要真實使用者的工作階段紀錄，而不是我寫好腳本的那些。
- Skill 的路由能不能像程式一樣被檢查？一個小型評估（eval），把使用者的各種措辭對照預期載入的 skill，就能把第 6 階段的修正從一次性處理變成回歸測試。我還沒有建立它。
- 在「hook 模式」與「模型判斷」之間，是否存在中間層？例如一個 hook 在決定是否詢問之前，先呼叫一個小型分類器。它能比正規表示式抓到更多情況，但它自己的失效又會是無聲的。
- 在沒有「詢問」功能的宿主上，有沒有辦法要求使用者同意，而不依賴模型遵守某個慣例？
- 課程進度表列出了之後關於代理人安全與防護機制，以及程式開發代理人的課堂（[第 5 講，PDF 第 13 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=13)）。等那些課堂的筆記寫好後，應該對照它們重讀這篇筆記；它的課程連結可能需要修訂。
