<!-- translated-from: field-notes/gemini-langgraph-research-agent.md @ c142ef50d3d3dd2cf6479717cf7645b5bb3cbbae -->
<a id="gemini-langgraph-quickstart-tracing-a-research-loop"></a>

# Gemini LangGraph quickstart：追蹤一個研究迴圈

**貢獻者：** [@bohr109](https://github.com/bohr109)

**來源類型：** 開源實作研究，不是個人部署經驗。

**證據基礎：** 檢視固定版本的後端原始碼。示範的追蹤與評估案例是說明用或提議的；撰寫本筆記時並沒有執行這個應用程式。

**上游快照：** [Gemini Fullstack LangGraph Quickstart commit `e34e569`](https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart/tree/e34e569de465340e42f36cd3cab4fac0c3ce7036)（存取日期 2026 年 10 月 10 日）。下方的程式碼連結都使用這個 commit，讓所描述的路徑保持固定。

**課程連結：** [第 5 講：LangGraph 的狀態、節點與邊](../lectures/05-frameworks-and-orchestration.md#part-3-langgraph---state-nodes-and-edges-pdf-pages-52-77)，特別是[代理人迴圈的邊決策](../lectures/05-frameworks-and-orchestration.md#an-agent-loop-uses-a-different-edge-decision)。另請見[工作流程與代理人](../concepts/workflows-vs-agents.md)以及[代理式檢索與停止](../concepts/agentic-retrieval-and-stopping.md)。

<a id="case-and-context"></a>

## 案例與背景

<a id="the-question-this-implementation-helps-answer"></a>

### 這個實作幫助回答的問題

在一個迭代式的研究代理人（agent）中，由誰決定是否再搜尋一次？又是什麼防止這個迴圈無止盡地執行？[後端圖][graph]提供了一個精簡的例子：在一條由程式碼定義的路徑中，嵌入了一個模型判斷。它是獨立於第 5 講所討論的行事曆與告警工作流程（workflow）的另一個例子，不是課程使用的系統。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="what-the-code-does"></a>

### 程式碼做了什麼

[狀態定義][state]包含訊息、搜尋查詢、研究結果、來源，以及一個研究迴圈計數。查詢與結果等清單欄位使用 reducer 來合併平行搜尋分支的更新。這張圖依循以下路徑：

| 階段 | 從固定版本原始碼觀察到的內容 | 決策者 |
| --- | --- | --- |
| `generate_query` | 模型根據使用者的問題，使用[查詢 schema][schemas] 產生一份結構化的初始查詢清單。提示詞（prompt）允許少於設定的上限。 | 模型選擇查詢文字；程式碼把它設為第一個節點。 |
| `continue_to_web_research` | 程式碼為每個查詢建立一個 `Send`，分散到 `web_research`。 | 程式碼派送各分支。 |
| `web_research` | Gemini 使用它的 Google Search 工具；節點把文字與引用來源收集到狀態中。 | 程式碼為每個查詢呼叫具備搜尋能力的模型。 |
| `reflection` | 模型回傳結構化的 `is_sufficient`、`knowledge_gap` 與 `follow_up_queries`；節點在每一輪反思（reflection）時把 `research_loop_count` 加一，而不是每個搜尋查詢加一。 | 模型判斷證據是否充分，並建議新的查詢。 |
| `evaluate_research` | 如果 `is_sufficient` 為 true，**或**迴圈計數已達 `max_research_loops`，程式碼就導向 `finalize_answer`；否則用 `Send` 派送後續查詢。 | 程式碼掌握分支與硬性的迴圈上限；分支的其中一個輸入是模型的判斷。 |
| `finalize_answer` | 模型把收集到的結果綜合成答案；程式碼把短的引用 URL 替換成原始 URL。 | 模型在程式碼定義的最終步驟中撰寫答案。 |

[圖的接線][graph]固定為 `START -> generate_query -> web_research -> reflection`，並有一條條件邊回到研究，或往前進入最終化，然後是 `END`。[設定][configuration]把 `max_research_loops` 預設為 2。這個上限限制了迭代次數，但達到上限並不代表證據充分，或答案正確。

```mermaid
flowchart TD
  Q["User question"] --> G["Generate initial queries: model"]
  G --> W["Fan out web searches: code"]
  W --> S["Collect summaries and sources"]
  S --> R["Reflect on sufficiency and gaps: model"]
  R --> D{"Sufficient or loop cap reached?"}
  D -- Yes --> A["Finalize answer and restore source URLs"]
  D -- No --> W
```

這張圖顯示主要路徑。最初的分散可以有多個平行搜尋；之後每次分散都使用模型的後續查詢。[設定][configuration]預設最多三個初始查詢，但[提示詞][prompts]要求模型只使用所需的數量。

<a id="worked-example-an-unanswered-comparison"></a>

### 示範：一個沒有得到解答的比較

這是一段說明用的追蹤，不是 quickstart 的實際執行。假設使用者問某個虛構專案的支援政策從 2024 年到 2025 年有什麼變化。最初的搜尋找到了 2024 年的政策，但沒有找到可靠的 2025 年政策。

| 回合 | 反思後的說明用狀態 | 程式碼定義的下一步 |
| --- | --- | --- |
| 1 | `is_sufficient=false`；`knowledge_gap="2025 policy missing"`；一個後續查詢；`research_loop_count=1` | 把後續查詢派送到 `web_research`。 |
| 2 | 新的摘要仍然缺少 2025 年的政策；`is_sufficient=false`；`research_loop_count=2` | 因為已達預設的迴圈上限，導向 `finalize_answer`。 |

第二次的導向遵守了圖的停止規則，即使證據仍然不足。一個可靠的最終答案應該保留這份不確定性；但光靠導向並不能強制做到這一點。[最終化程式碼][graph]要求模型根據收集到的摘要回答，然後把被引用的短 URL 替換成所收集來源的原始 URL。這個 URL 替換並不是在檢查每一項說法是否有其引用來源的支持。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="how-to-evaluate-a-change"></a>

### 如何評估一項變更

在受控的路由測試中，提供已知的搜尋摘要與反思輸出，然後記錄所選的邊。把這些測試與針對答案品質和引用支持的即時搜尋檢查分開：

| 要測試的案例 | 預期行為或問題 |
| --- | --- |
| 第一次反思說 `is_sufficient=true` | 圖是否在沒有多餘的第二次搜尋的情況下完成？答案真的有根據嗎，還是模型太早停止了？ |
| 第一次反思說 `false` 並提供後續查詢 | 這些查詢是否被派送？它們是否針對所陳述的 `knowledge_gap`？ |
| 在預設上限下，第二次反思仍說 `false` | 圖是否照程式碼完成？答案是否承認缺少證據？ |
| 某次反思說 `false` 但沒有提供後續查詢 | 空的分散會發生什麼事？固定版本的程式碼在這裡沒有明確的復原分支；這個行為需要測試。 |
| 答案引用了一個收集到的來源 | 短 URL 是否被還原成原始 URL？該來源是否真的支持被引用的說法？ |

為每個案例記錄初始查詢、每份搜尋摘要與來源、反思欄位、迴圈計數、所選的邊，以及最終引用。只看最終答案，會掩蓋過早停止或沒有幫助的搜尋迴圈。[引用輔助函式][utils]會在搜尋摘要中插入來源標記；最終節點只還原答案用到的 URL，所以引用格式與證據支持需要分開檢查。

<a id="course-connections"></a>

## 課程連結

<a id="connection-to-lecture-5"></a>

### 與第 5 講的連結

課程中的行事曆圖用 Python 檢查必填欄位，並依循固定的分支。在這裡，模型的 `is_sufficient` 結果會影響一條條件邊，而 Python 仍然定義可用的路徑、分散方式與停止上限。這讓控制邊界比把整張圖稱為「模型控制」或「確定性」更精確。

它也與[告警調查實務筆記](alert-investigation.md)形成對比。那個系統以程式把已知告警對應到技能、驗證提議的參數，並在會改變系統的行動之前暫停，等待人工核准。quickstart 的後端研究圖沒有類似的核准節點；它可見的工具活動是網路研究。這是不同的任務與風險邊界，所以這是控制選擇的比較，不是建議把其中一方的政策照搬到另一方。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

<a id="boundaries"></a>

### 邊界

本筆記追蹤的是固定版本的後端原始碼。我們沒有執行這個應用程式、沒有測量答案品質，也沒有驗證它在所有搜尋回應下的行為。上面的評估案例是提議，不是已報告的結果。本筆記並未宣稱 quickstart 實作了人工核准、正式環境等級的引用驗證，或課程中的行事曆工作流程。

[graph]: https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart/blob/e34e569de465340e42f36cd3cab4fac0c3ce7036/backend/src/agent/graph.py
[state]: https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart/blob/e34e569de465340e42f36cd3cab4fac0c3ce7036/backend/src/agent/state.py
[configuration]: https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart/blob/e34e569de465340e42f36cd3cab4fac0c3ce7036/backend/src/agent/configuration.py
[schemas]: https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart/blob/e34e569de465340e42f36cd3cab4fac0c3ce7036/backend/src/agent/tools_and_schemas.py
[prompts]: https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart/blob/e34e569de465340e42f36cd3cab4fac0c3ce7036/backend/src/agent/prompts.py
[utils]: https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart/blob/e34e569de465340e42f36cd3cab4fac0c3ce7036/backend/src/agent/utils.py
