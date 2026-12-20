<!-- translated-from: field-notes/cli-calls-inherit-user-config.md @ ac515ae514f46dd9a05d7d65c885969b689889f3 -->
<a id="an-apps-claude---print-calls-inherited-my-personal-claude-code-configuration"></a>

# 一個 app 的 `claude --print` 呼叫繼承了我個人的 Claude Code 設定

**貢獻者：** [@lu791019](https://github.com/lu791019)

**來源類型：** 個人經驗；實驗或比較。

**證據基礎：** 該 app 的原始碼與 commit 歷史（私人 repository）、2026-10-17 在開發機器上所做的工作階段紀錄計數，以及同一天執行的一次凍結提示詞 A/B 測試，其摘要記錄在專案的交接檔中。A/B 紀錄本身（各提示詞的數字與驗收檢查）是本機檔案，沒有在這裡重現；以下數字是交接檔中記載的摘要。未經獨立驗證。

**課程連結：** [上下文工程](../concepts/context-engineering.md)；[代理人執行框架設計](../concepts/agent-harness-design.md#what-the-harness-decides)；[預填、解碼與 KV 快取](../concepts/prefill-decode-and-kv-cache.md#why-it-matters-for-agents)；[第 2 講：語言模型推論](../lectures/02-llms-for-builders.md#part-4-language-model-inference-slides-119-148)；[個人代理人作業系統的記憶](personal-agent-os-memory.md)

<a id="case-and-context"></a>

## 案例與背景

<a id="the-system"></a>

### 系統

我開發並營運的一個 web app 會用語言模型產生文字：它把使用者口述或輸入的筆記轉成一篇短文和幾個社群媒體版本、挑選引言，並翻譯逐字稿。模型用戶端會在執行時選擇供應者：如果有設定 API 金鑰（在資料庫或環境變數中），就呼叫 Anthropic API；如果沒有，就以子行程方式執行 Claude Code CLI 的 `claude --print`。正式環境有 API 金鑰。本機開發環境沒有，所以開發時的每一次生成都經過 CLI。

<a id="what-i-did-not-know"></a>

### 我原本不知道的事

這個 CLI 和我互動使用的是同一個程式，每次呼叫時都會載入同樣的使用者層級設定：我的 `~/.claude/CLAUDE.md`、技能、外掛、hooks、MCP 伺服器與自動記憶。這些都不是為這個 app 寫的。app 的提示詞是自成一體的；使用者層級的檔案描述的是我希望自己的程式開發工作階段如何運作。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="how-it-surfaced"></a>

### 問題是怎麼浮現的

我是在為[記憶實務筆記](personal-agent-os-memory.md#what-was-used-in-practice-per-project-handoff-files)（#68）重新計算工作階段紀錄時發現的。那篇筆記把 app 專案目錄中的 83 份紀錄算作沒有人打開交接檔的開發工作階段。2026-10-17，我檢查了這些紀錄到底是什麼：每一份都沒有工具使用，而且都以 app 的某個生成提示詞開頭。它們是 app 自己的 `claude --print` 呼叫，不是對話；工作樹目錄中還有另外 94 份。每一次這樣的呼叫都載入了 `~/.claude/CLAUDE.md`，這就是那個檔案的文字會出現在其中的原因。

<a id="the-change"></a>

### 所做的變更

CLI 有一個 `--safe-mode` 旗標，會保留訂閱登入狀態，但略過使用者層級的設定：CLAUDE.md、技能、外掛、hooks、MCP 與自動記憶。用戶端現在在一個函式中組出 CLI 參數，除非環境變數 `CLAUDE_CLI_SAFE_MODE` 設為 `0`，否則都會加上 `--safe-mode`。三個單元測試涵蓋了參數清單：預設情況、選擇退出，以及該變數的任何其他值（視為開啟）。這個變更在 2026-10-17 以單一 commit 上線。正式環境從未受到影響，因為它使用的是 API。

<a id="what-was-measured"></a>

### 量測了什麼

同一天進行的一次凍結提示詞 A/B 測試，記錄在專案的交接檔中：

| 衡量項目 | 記錄的結果 |
| --- | --- |
| 執行次數 | 涵蓋 app 的 4 種提示詞類型，共 10 次執行，分別有與沒有 `--safe-mode`，提示詞凍結 |
| 驗收檢查 | app 的三項檢查在兩組中全部通過（定義不在此摘要；見下文） |
| 每次呼叫的輸入 token | 使用 `--safe-mode` 時約少 74,000 個，依提示詞類型減少 66% 到 84% |
| 預估每月輸入量 | 約 2,080 萬 token，依據 2026-10-08 到 2026-10-16 之間的呼叫頻率 |

各提示詞的數字與三項驗收檢查的定義都在本機的 A/B 紀錄中，沒有在這裡重現。由於沒有描述這些檢查，這篇筆記只宣稱它們通過了，並不宣稱輸出的任何特定性質（例如結構或內容品質）被保留下來。我自己的任務筆記中先前有一個估計，認為可以省下 950,000 個 token；當我去找它的依據時找不到，所以交接檔把它記為來源不明，這個數字也沒有被採用。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

**我沒有選擇的執行框架，仍然是一個執行框架。** app 的作者（我）決定了提示詞的內容。CLI 則決定了還有什麼會進入上下文：每次呼叫約 74,000 個 token、原本為其他用途而寫的設定。app 的程式碼中沒有任何地方引用那些檔案，所以讀 app 的程式碼看不出來。只有工作階段紀錄看得出來。

**成本在我查看的地方是看不見的。** app 自己的紀錄記下的是它送出的提示詞，而不是 CLI 在它周圍組出的上下文。揭露問題的那次計數，本來是在計算別的東西（交接檔的讀取次數），而多出來的 token 是在分母算錯時附帶浮現的。

**一行就能修好，但修正是經過量測的。** 加一個旗標很便宜。做 A/B 測試，是為了讓省下的量是一個數字，而不是猜測。app 的三項驗收檢查在兩組中都通過了；這篇筆記沒有描述它們，所以不對輸出品質做更廣泛的宣稱。我保留了選擇退出的變數，以防未來某個提示詞依賴安全模式所略過的東西。

**同樣的路徑在其他地方也存在。** 我的個人代理人系統也在腳本中包裝了 `claude --print`。這些腳本沒有為這篇筆記做任何變更或量測。

<a id="course-connections"></a>

## 課程連結

[上下文工程](../concepts/context-engineering.md)問的是什麼內容會送達模型，以及為什麼。在這裡，答案有兩個作者：app 寫了提示詞，而 CLI 加上了我的個人設定。檢查組合後的上下文，而不是程式碼送出的提示詞，才找到了這個落差。

[代理人執行框架設計](../concepts/agent-harness-design.md#what-the-harness-decides)列出了執行框架（harness）所決定的事，包括模型看到什麼。在這個案例中，CLI 扮演了一個不是由 app 設計的執行框架，而它的預設值是為互動使用而設定的。

[預填、解碼與 KV 快取](../concepts/prefill-decode-and-kv-cache.md#why-it-matters-for-agents)解釋了為什麼輸入長度本身就有成本。66% 到 84% 的減少是輸入端的節省；模型的生成沒有任何改變。

這些是我的解讀；課程並沒有討論 Claude Code CLI。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

這次 A/B 測試只有一天、10 次執行、一個 app，在開發機器上進行，而且紀錄存在本機；上面的表格回報的是交接檔中的摘要，不是各提示詞的資料。驗收檢查是 app 自己的，並不是為這次比較設計的。每月的預估是從九天的呼叫頻率外推而來。除了那三項檢查之外，我沒有比較輸出品質，也沒有量測延遲。

- 我另一個系統中呼叫 `claude --print` 的腳本，是否帶有同樣的額外負擔？`--safe-mode` 是否會略過它們所依賴的東西？
- 一個 app 需要記錄什麼，才能從 app 這一端看見這類額外負擔，而不必去讀 CLI 的工作階段紀錄？
- 當一個為互動使用而設計的工具被程式呼叫時，它的哪些預設值應該要求程式主動選擇加入，而不是選擇退出？
