<!-- translated-from: concepts/tool-interfaces-and-execution-boundaries.md @ 7e89b2f2464646305996213c8d05a11526085549 -->
<a id="tool-interfaces-and-execution-boundaries"></a>

# 工具介面與執行邊界

**課程來源：** [第 4 講：標準介面](../lectures/04-tool-use.md#part-4-standard-interfaces-pdf-pages-47-56) | [PDF 第 47-56 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=47)

<a id="the-question"></a>

## 問題

當模型提議一個工具呼叫時，是什麼在描述這個工具？由誰執行它？又由誰決定它是否被允許？

<a id="separate-the-layers"></a>

## 把各層分開

| 層級 | 它做什麼 | 例子 |
| --- | --- | --- |
| **後端 API** | 在某個服務上執行一項操作。 | 一個天氣 REST 端點回傳目前的天氣狀況。 |
| **面向模型的工具定義** | 描述一個可呼叫的操作及其參數。 | `get_weather` 接受一個 `city` 字串。 |
| **宿主應用程式** | 公開選定的工具，檢查被提議的呼叫、執行它，並把結果回傳給模型。 | 宿主在檢查參數後呼叫 `get_weather`。 |
| **MCP 用戶端與伺服器** | 在宿主與公開工具的伺服器之間，提供標準的探索與呼叫途徑。 | `tools/list` 描述工具；`tools/call` 呼叫其中一個。 |

這些層級可以並存：一個 MCP 伺服器可以透過呼叫 REST API 來實作 `get_weather`。模型生成的函式呼叫是一個**請求**，而不是該操作已經執行的證據。宿主決定模型可以請求什麼；執行路徑與服務決定實際發生什麼。工具名稱、描述與結構描述（schema）幫助模型選擇並填寫呼叫，但有效的結構描述並不能證明這次呼叫是恰當或經過授權的。關於形狀、意義與權限這幾項各自獨立的檢查，請見[結構化輸出與驗證](structured-output-and-validation.md)。關於一篇外部文章對描述與結果如何讓工具變得可用的看法，請見[讓工具易讀且可操作](tool-legibility.md)。

<a id="where-agent-skills-fit"></a>

## 代理人技能放在哪裡

以下是與[警報調查實務筆記](../field-notes/alert-investigation.md)相關的**實務延伸**，不是第 4 講投影片中的主張。代理人技能（agent skill）提供任務專屬的指示：要執行哪些檢查、要收集什麼證據，以及如何解讀結果。MCP 提供探索與呼叫各種能力的介面。一個技能可以引用透過 MCP 公開的工具、直接的應用程式整合，或其他介面。技能本身不需要是 MCP 伺服器，而使用 MCP 也不會自動驗證指示或授予權限。

在警報調查系統中，程式碼為已知的警報選擇技能，並處理確定性的步驟。模型解讀回傳的證據。由哪一個工具介面承載某項檢查，與由誰選擇該項檢查，是兩個分開的選擇；請見[工作流程與代理人](workflows-vs-agents.md)。

<a id="connection-to-practice"></a>

## 與實務的連結

[hooks 與 skills 實務筆記](../field-notes/hooks-as-guardrails-skills-as-advice.md#where-the-hook-sits-relative-to-a-tool-call)描述一個程式開發代理人外掛，它加入了由宿主執行的檢查：一個 `PreToolUse` hook 會「在模型提議與執行之間」檢視被提議的 shell 指令或檔案寫入。它可以允許這次呼叫、阻擋它並把原因回傳給模型，或者（僅限 Claude Code）詢問使用者。這類 hook 為宿主的權限層加入規則，而[代理人執行框架設計](agent-harness-design.md#what-the-harness-decides)把權限列為執行框架的設計選擇之一。相對地，skills 是由模型決定是否載入與遵循的指示；作者稱它們為「一種上下文機制，而不是強制機制」。這是一位貢獻者的系統，不是第 4 講投影片中的主張。

<a id="access-authorization-and-disclosure-are-separate"></a>

## 存取、授權與揭露是分開的

**延伸課程來源：** [第 17 講：GitHub MCP 漏洞利用](../lectures/17-safety-and-risks.md#github-mcp-exploit-repository-content-crosses-into-authority) | [PDF 第 4 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=4)與[架構性防禦，第 53-57 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=53)。

工具的憑證可以讓一項操作在技術上變得可行，卻不會因此讓它適合使用者的任務。在 GitHub 的例子中，由攻擊者控制的 issue 文字導向了對私人內容的讀取與一次公開寫入。工具結果的通道承載了這次攻擊；它並沒有授予 issue 作者任何權限。

要區分憑證是否允許存取、所請求的操作是否經過授權，以及產生的資訊是否可以揭露給它的目的地。有效的參數或成功的讀取，都無法確立後兩者。關於對執行與資訊流動的限制，請見[控制流與資料流防禦](control-flow-and-data-flow-defenses.md)；關於回傳內容如何試圖取得權限，請見[提示詞注入與信任邊界](prompt-injection-and-trust-boundaries.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個 MCP 伺服器公開了 `post_grade` 工具，其參數符合結構描述。哪一個元件可以決定是否呼叫它？哪一個系統執行成績更新？在執行之前還剩下哪些檢查？
