<!-- translated-from: concepts/workflows-vs-agents.md @ 408795fb2212c46c26bb7ac514eafb291da8601a -->
<a id="workflows-versus-agents"></a>

# 工作流程與代理人

**課程來源：** [第 1 講：複合系統與控制](../lectures/01-introduction-to-agentic-systems.md#compound-systems-and-control) | [PDF 第 56 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=56)；[第 6 講：工作流程與代理人](../lectures/06-agent-design-patterns-and-scaffolds.md#part-1-workflows-versus-agents-pdf-pages-1-12) | [PDF 第 9–12 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=9)

<a id="the-question"></a>

## 問題

由誰選擇下一步？依照第 1 講的區分，在工作流程（workflow）中由程式碼固定步驟順序，而代理人（agent）則讓模型決定步驟。兩者都可以把語言模型與工具及其他元件結合。這個區分描述的是*控制權在哪裡*，而不是系統是否使用 LLM。

<a id="why-it-matters"></a>

## 為什麼這很重要

當任務有已知的路線和可重複的檢查時，程式碼可以一致地執行這些決策。當下一步取決於如何詮釋模糊的證據時，模型就派得上用場。實務上的系統可以結合這兩種做法，並明確定義模型可以做哪些決策。

例如，一個事故處理系統可以用程式碼把告警導向一份 runbook、執行規定的檢查，並用模型解釋結果。如果模型提議一個會改變系統的行動（action），可以由另一個獨立的核准步驟決定它是否繼續。一個實作範例請見[告警調查實務筆記](../field-notes/alert-investigation.md)。

這張圖說明了這種混合式安排；它是對課程區分的詮釋，不是課程投影片的重製：

![一個混合式事故處理系統：程式碼選擇技能並執行規定的檢查，模型詮釋證據，提議的系統變更交由人工核准。被核准的變更會被執行；被拒絕的變更，以及沒有提議變更的情況，都以一份發現報告作結。](../resources/workflow-agent-hybrid.svg)

[PDF 擷取實務筆記](../field-notes/pdf-document-extraction.md)探討了另一個決策邊界：當擷取出的資訊不確定時，應該由程式碼規定下一項檢查，還是由模型根據證據選擇？它取材自實作經驗，並用一個簡化的教學範例說明程式碼與模型如何分擔驗證決策。

<a id="lecture-1s-examples"></a>

## 第 1 講的例子

[PDF 第 56 頁的投影片](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=56)列出了三個系統。**Agentless** 與 **AlphaCode 2** 是工作流程：由程式碼固定步驟。**SWE-agent** 是代理人：由 LLM 決定步驟。Agentless 與 SWE-agent 在同一個基準測試（benchmark）SWE-bench 上接受評估，其中每個問題都是一個要解決的真實 GitHub issue。[第 1 講延伸導讀：工作流程與代理人的例子](../lectures/01c-workflow-and-agent-examples.md)逐一介紹了這三個來源及其結果。

<a id="lecture-5s-langgraph-examples"></a>

## 第 5 講的 LangGraph 例子

[第 5 講的 LangGraph 章節](../lectures/05-frameworks-and-orchestration.md#part-3-langgraph---state-nodes-and-edges-pdf-pages-52-77)用同一個函式庫呈現這個區分的兩面。在它的行事曆工作流程中，一個程式碼註解寫著「plain Python decides where to go next」的路由函式，決定擷取之後是否繼續（[PDF 第 69–70 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=69)）。它的代理人大綱則在一個 LLM 節點與一個工具節點之間循環，所以模型的輸出會參與選擇路線（[PDF 第 58 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=58)）。

<a id="lecture-6s-version"></a>

## 第 6 講的版本

第 6 講第 1 部分問：「控制流程在哪裡？」（"Where does the control flow lie?"），並把模型、工作流程或複合 AI 系統，以及代理人放在一條光譜上（[PDF 第 9–12 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=9)）。[第 6 講第 1 部分](../lectures/06-agent-design-patterns-and-scaffolds.md#part-1-workflows-versus-agents-pdf-pages-1-12)逐一說明了這些投影片。

<a id="practical-extension-anthropics-definitions"></a>

## 實務延伸：Anthropic 的定義

第 6 講介紹了一個「Anthropic Workflow Taxonomy」，並附上 Anthropic 的 [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) 連結（2024 年 12 月；[PDF 第 14 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=14)）。[組合工作流程模式](workflow-composition-patterns.md)涵蓋了這個分類法的五種模式。這篇文章也定義了這兩個詞。它把兩者都歸在「代理式系統」（"agentic systems"）之下，並劃出「一個重要的架構區別」（"an important architectural distinction"）：

- 「工作流程是透過預先定義的程式碼路徑來編排 LLM 與工具的系統。」（"Workflows are systems where LLMs and tools are orchestrated through predefined code paths."）
- 「另一方面，代理人是由 LLM 動態主導自身流程與工具使用、並掌控如何完成任務的系統。」（"Agents, on the other hand, are systems where LLMs dynamically direct their own processes and tool usage, maintaining control over how they accomplish tasks."）

這篇文章建議「找出最簡單的可行解法，只在需要時才增加複雜度」（"finding the simplest solution possible, and only increasing complexity when needed."）。當確實需要更多複雜度時，「對於定義明確的任務，工作流程提供可預測性與一致性；而當需要大規模的彈性與由模型驅動的決策時，代理人是較好的選擇」（"workflows offer predictability and consistency for well-defined tasks, whereas agents are the better option when flexibility and model-driven decision-making are needed at scale."）。

<a id="lecture-8s-extension-to-multiple-agents"></a>

## 第 8 講延伸到多個代理人

[第 8 講的開頭](../lectures/08-multi-agent-systems.md#what-changes-when-we-add-another-agent)把模型、工作流程或複合 AI 系統，以及代理人放在一個從簡單到複雜的尺度上，然後在代理人之後加入第四個位置：多代理人（multi-agent）系統（[PDF 第 8–9 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=8)）。在[它的工程群集案例研究](../lectures/08-multi-agent-systems.md#orchestration-persistent-execution-with-decentralized-task-choice)中，控制權位於兩個層級：一個 shell 迴圈持續啟動代理人工作階段並記錄它們的輸出，而代理人自己選擇要認領哪些任務（[PDF 第 85 與 87 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=85)）。

<a id="connection-to-practice"></a>

## 與實務的連結

其他實務筆記把邊界劃在不同的地方：

- [驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md#connections-to-the-course)以固定的 PM、SA、PG、QA 順序執行四個程式開發代理人，每個角色只在自己的階段內做決定：「順序存在檔案裡，判斷存在模型裡。」（"the sequence lives in files, the judgment lives in the model."）
- [Auditor 實務筆記](../field-notes/auditor-event-extraction.md#what-i-learned)讓模型選擇要讀取哪個欄位，因為只靠程式碼的解析器需要事先為每一種上游事件格式寫好規則。作者把這個選擇與因案例而異的證據連結起來，「而不是因為擷取的每個部分都需要交給模型」（"not because every part of extraction needed to move to the model."）。
- [修 bug 代理人](../field-notes/bug-fixing-agent.md#skill-files-as-bounded-instructions)在 Markdown 技能檔中規定了[可重複的程序](learning-and-reusing-procedures.md#from-an-episode-to-a-reusable-method)，而由代理人詮釋 QA 報告並提議修正：「技能文字引導模型，但不會像寫成程式碼的工作流程那樣控制執行。」（"The skill text guides the model but does not control execution the way a coded workflow would."）
- [hooks 與 skills 實務筆記](../field-notes/hooks-as-guardrails-skills-as-advice.md#where-control-flow-lives-applied-to-rules)把「控制權在哪裡」的問題套用到一個程式開發代理人外掛的規則上，作者註明這是自己的延伸：每當事件觸發，主機都會執行 hook；而 skill 只有在模型決定載入並遵循它時才會生效。在一次模擬執行中，模型默默跳過了一個適用的 skill。它也略過了一個不適用的 skill，作者認為這是正確的；如果是以使用者用詞為觸發條件的 hook，在那裡就會被觸發。
- [Gemini LangGraph quickstart 研究](../field-notes/gemini-langgraph-research-agent.md#what-the-code-does)展示了由模型判斷研究證據是否充分，而由程式碼定義路線、分散方式與硬性的迴圈上限。這篇筆記主張，這種分工比把整張圖稱為模型控制或確定性都更精確。[代理式檢索與停止](agentic-retrieval-and-stopping.md#connection-to-practice)把這個迴圈的結束條件解讀為一條停止規則：在筆記的說明用追蹤中，迴圈上限在證據仍不充分時就被達到，而程式碼像證據充分時一樣，導向最終答案的步驟。
- [兩階段路由實務筆記](../field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md#the-two-stage-hybrid-harness-architecture)以確定性的規則路由部分回合，其餘的則由一個小模型在有上限的逾時內分類，之後才給主模型一組縮減過的工具。

這些是貢獻者的系統，不是課程的例子。

<a id="check-your-understanding"></a>

## 檢查你的理解

針對一個你熟悉的系統，列出它做的三個決策。哪些是寫死在程式碼裡的？哪些取決於模型的判斷？如果你把其中一個決策移到邊界的另一側，會發生什麼事？
