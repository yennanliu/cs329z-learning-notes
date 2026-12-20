<!-- translated-from: lectures/08-multi-agent-systems.md @ 456d862c2c55ef031d5e5d46d302c7c6ba82fa3a -->
<a id="lecture-8-multi-agent-systems"></a>

# 第 8 講：多代理人系統

**課程資料：** [第 8 講投影片][lecture-slides] | [課堂影片](https://www.youtube.com/watch?v=TlX_ft_PQIM) | [課程時程](https://cs329z.stanford.edu/)

**閱讀時間：** 約 50 分鐘。**建議先讀：** [第 6 講第一部分：工作流程與代理人](06-agent-design-patterns-and-scaffolds.md#part-1-workflows-versus-agents-pdf-pages-1-12)。

本頁的六個部分依照 [PDF 第 6 頁的課程大綱](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=6)：單一代理人與多代理人（multi-agent）系統、編排（orchestration）、溝通、協調、失效，以及一個選讀的工程群體（engineering swarm）案例研究。六個部分都已在下方完成初稿。

相關概念導讀：[工作流程與代理人](../concepts/workflows-vs-agents.md)；[代理人執行框架設計](../concepts/agent-harness-design.md)；[評估工具使用](../concepts/evaluating-tool-use.md)。

第 8 講的概念導讀：[多代理人編排](../concepts/multi-agent-orchestration.md)；[溝通與委派](../concepts/agent-communication-and-delegation.md)；[共享狀態與任務所有權](../concepts/shared-state-and-task-ownership.md)；[工作區隔離與整合](../concepts/workspace-isolation-and-integration.md)；[協調失效](../concepts/multi-agent-coordination-failures.md)。

<details>
<summary>本頁如何引用來源</summary>

下方的投影片連結使用 PDF 頁碼。

下方的口頭說明與課堂問答，是根據影片的自動字幕轉述，字幕可能含有辨識錯誤。時間戳連結會從相關討論附近開始；請從該處往下看以了解脈絡。實務延伸會另外標示，講者的個人意見也會和所報告的研究發現區分開來。

</details>

<a id="part-1-single-vs-multi-agent-systems-pdf-pages-7-15"></a>

## 第一部分：單一代理人與多代理人系統（PDF 第 7–15 頁）

<a id="what-changes-when-we-add-another-agent"></a>

### 多加一個代理人會改變什麼？

先前的課堂介紹了模型、複合系統、工作流程（workflow）與代理人（agent）。[PDF 第 8–9 頁的複雜度示意圖](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=8)把這幅圖像延伸到**多代理人系統（multi-agent system, MAS）**。這一講把它定義為多個代理人朝向一個共同任務工作（[PDF 第 10 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=10)）。**單一代理人系統（single-agent system, SAS）** 則把工作保留在一個代理人迴圈內。

對初學者來說，可以想想下一個決策由誰負責。一個代理人可以檢視證據、選擇工具（tool），並在許多步驟中修正做法。多代理人系統則把責任分散到多個代理人身上，它們各自為整體任務貢獻。這些代理人可以使用同一個底層模型；讓系統成為多代理人的，並不是模型名稱不同。這是把先前的[工作流程與代理人的區別](../concepts/workflows-vs-agents.md)套用到這一講的定義上。

設計團隊會多出三個問題（[PDF 第 10 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=10)）：

| 設計考量 | 初學者的問題 | 後面在哪裡談 |
| --- | --- | --- |
| **編排** | 由誰委派工作並決定接下來發生什麼？ | 第二部分 |
| **溝通** | 代理人如何交換資訊？ | 第三部分 |
| **協調** | 每個任務、工作區與共享資源由誰負責？相依關係如何處理？ | 第四部分 |

<a id="what-multiple-agents-can-help-with"></a>

### 多個代理人能幫上什麼忙

[PDF 第 11 頁列出的好處](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=11)關乎工作、資訊與責任如何分配：

| 好處 | 改變了什麼 |
| --- | --- |
| **平行執行** | 可分離的子任務可以同時推進。 |
| **專業分工** | 指示、模型與工具可以依不同的職責量身打造。 |
| **聚焦的上下文** | 每個代理人收到與自己任務相關的資訊，而不是整個團隊的工作素材。 |
| **更廣的探索** | 代理人可以調查不同的來源、假設或解法。 |

這些是機會，而不是更好結果的保證。特別是，專業分工並不需要多個代理人：[PDF 第 15 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=15)也允許單一代理人切換策略與工具。

<a id="what-the-team-costs"></a>

### 團隊的成本

[PDF 第 12 頁列出的缺點](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=12)說明了為什麼增加代理人可能讓任務變得更難：

- **協調負擔：** 委派、傳訊與整合結果都要花時間與 token。
- **資訊流失：** 一次交接可能遺漏下一個代理人需要的證據或限制條件。
- **行動衝突：** 代理人可能重複工作、違背承諾或覆寫彼此的修改。
- **錯誤傳播：** 一個代理人的錯誤結果可能誤導其他代理人。
- **工程複雜度：** 更多的角色、提示詞（prompt）、介面與互動都需要維護與除錯。

有用的比較是：分配工作帶來的好處，對上讓這些工作保持一致的成本。一個需要許多緊密相依決策的任務，分給多個代理人可能沒什麼好處。

<a id="more-agents-do-not-guarantee-better-performance"></a>

### 代理人越多不保證表現越好

[PDF 第 13 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=13)的圖表出自 Kim 等人的 *Towards a Science of Scaling Agent Systems*，比較了不同模型上的單一代理人與幾種多代理人架構。有些多代理人配置優於單一代理人配置；有些則表現更差。這張圖支持的是取決於任務與配置的比較，而不是「增加代理人就會提升表現」的通用規則。

![長條圖：在每個模型家族最強的模型上，最佳多代理人變體相對於單一代理人的變化：GPT-5 +12.3%、Gemini 2.5 Pro −4.6%、Claude Sonnet 4.5 −7.2%](../resources/lecture-08/single-vs-multi-agent-performance.svg)

*根據[第 8 講 PDF 第 13 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=13)的圖表重繪。投影片標示出處為 [Kim et al., Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296)。圖中的比較是該研究的結果，不是對本 wiki 範例的量測。這裡簡化為投影片標出的三個變化；投影片也畫出了每種架構在較弱模型上的結果。*

<a id="when-should-we-use-one-agent-or-several"></a>

### 什麼時候該用一個代理人，什麼時候該用多個？

[PDF 第 14 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=14)的建議是：先建立一個強的單一代理人基準線（baseline），為特定目的才增加代理人，並量測它們的貢獻是否超過協調成本。

| 在以下情況偏好單一代理人系統…… | 在以下情況嘗試多代理人系統…… |
| --- | --- |
| 步驟之間高度相依。 | 子任務只需有限的同步就能推進。 |
| 決策需要緊密共享的狀態與共同的上下文。 | 資訊可以切分成各自聚焦的工作上下文。 |
| 一個代理人已經達到品質、成本與延遲的目標。 | 代理人可以負責各自獨立、之後能整合的貢獻。 |
| | 平行工作、專業分工或獨立審查能解決一個已量測到的瓶頸。 |

**同時執行數個工具，會讓系統變成多代理人嗎？** 不會。[PDF 第 15 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=15)區分了單一代理人內的同時工具呼叫（tool call）與同時進行的多個代理人工作流程。數個工具呼叫仍然可以由同一個決策迴圈來選擇與解讀。各自獨立的代理人工作流程則會加入它們自己的工作上下文與協調介面。

**課堂問答：這條界線有多清楚？** 被要求把這一點和上一講的平行化模式區分開來時，講者說這條界線很模糊。他實際採用的區分是：一條主要執行緒派發平行工作，對上數個代理人各自維護自己的上下文與持續進行的控制流程。光是一次平行的模型呼叫並不能決定分類；要檢查的是誰持續在做決策（[課堂影片，7:13](https://youtu.be/TlX_ft_PQIM?t=433)）。

**課堂問答：分散出去（fan-out）會降低成本嗎？** 一位學生指出，每個新代理人可能都要重新載入上下文。講者補充說，工作者也要花力氣檢查檔案、重建背景知識，並釐清：單一代理人超出成本預算，通常不是增加代理人的理由。他預期在一般情況下，多代理人設計會更昂貴。更快的平行執行和更低的總花費是不同的目標（[課堂影片，14:09](https://youtu.be/TlX_ft_PQIM?t=849)）。

<a id="practical-extension-compare-two-coding-tasks"></a>

### 實務延伸：比較兩個程式開發任務

這些例子是套用這一講的準則；它們不是額外的投影片範例，也不是量測結果。

- **一個緊密耦合的 bug：** 修正它需要沿著一個請求追蹤 UI、API 與資料庫。單一代理人可能受益於把這條因果鏈保留在同一個工作上下文中。同時呼叫數個診斷工具，仍然與單一代理人設計相容。
- **數項可分離的調查：** 在一次遷移之前，代理人可以各自調查 API 相容性、資料庫變更與用戶端行為。各自獨立的上下文與平行工作可能有幫助，前提是有人整合發現並處理跨領域的相依關係。

檢驗標準是：這樣的切分是否解決了一個觀察到的問題。團隊仍然需要一種方式來分享重要發現、指派所有權，並驗證整合後的結果；後面的部分會檢視這些機制。

**要帶走的重點：** 多個代理人提供了分配工作、上下文與責任的方式。它們也帶來協調成本與新的失效模式（failure mode）。選擇能滿足任務需求的最簡單安排，並量測增加代理人的效果。

**學習檢核：** 一個代理人同時發出三個日誌查詢，讀取所有結果，然後選擇下一個行動。這是多代理人系統嗎？對於另一個任務，什麼條件會讓三個獨立的代理人調查變得有用？在保留這個設計之前，你會蒐集什麼證據？

<a id="part-2-multi-agent-orchestration-patterns-pdf-pages-16-29"></a>

## 第二部分：多代理人編排模式（PDF 第 16–29 頁）

<a id="who-organizes-the-team"></a>

### 誰來組織團隊？

第一部分問的是一個任務是否受益於多個代理人。**編排**問的是，一旦決定使用多個代理人，要如何組織它們。[PDF 第 17 頁的概覽](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=17)介紹了四種模式，依工作與中間資訊如何在團隊中流動來區分。

| 模式 | 工作如何組織 | 中間發現如何流動 |
| --- | --- | --- |
| **獨立式** | 代理人各自工作；最後由一個彙整者合併或挑選它們的輸出。 | 工作者之間不交換中間發現。 |
| **集中式（編排者）**| 一個編排者（orchestrator）委派工作、接收結果，並決定下一步。 | 透過編排者。 |
| **去中心化（群體）**| 代理人在沒有單一編排者指揮所有工作的情況下協作。 | 透過同儕溝通或共享頻道。 |
| **混合式** | 一個編排者管理整體任務，而工作者之間也直接協調。 | 透過編排者，以及選定的同儕連結。 |

這些描述的是編排的安排方式，而不是特定的框架。溝通機制與共享資源的規則，分別是第三和第四部分的主題。

<a id="independent-work-separately-then-aggregate"></a>

### 獨立式：各自工作，再彙整

在 [PDF 第 18 頁的獨立式模式](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=18)中，代理人在工作時不交換中間訊息。**彙整者**（aggregator）是最後一步，負責合併它們的貢獻或挑選一個輸出。重要的界線在於：在工作過程中，一個工作者無法因應另一個工作者的發現而改變做法。

![獨立的代理人各自接收輸入，並把輸出送給最後的彙整者](../resources/lecture-08/orchestration-independent.svg)

*根據 [PDF 第 18 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=18)的課堂示意圖重繪。投影片標示圖像靈感來自 Anthropic 的 [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents)。*

這種安排讓工作可以平行進行，中間幾乎不需要協調。它也把調和工作延後到最後。這裡的「獨立」指的是沒有中間交換；它並不表示這些代理人的錯誤在統計上是獨立的。

<a id="centralized-delegate-through-an-orchestrator"></a>

### 集中式：透過編排者委派

在 [PDF 第 19 頁的集中式模式](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=19)中，一個編排者切分任務，並把工作指派給專業代理人。工作者回傳結果，再由編排者決定接下來發生什麼。

![一個編排者委派工作給三個工作者代理人，並在產生輸出前接收它們的結果](../resources/lecture-08/orchestration-centralized.svg)

*根據 [PDF 第 19 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=19)的課堂示意圖重繪。投影片標示圖像靈感來自 Anthropic 的 [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents)。*

好處是有一個集中的地方負責監督與整合。取捨是可能形成瓶頸：編排者必須處理結果並做出下一步決策。和獨立式模式只在最後彙整不同，這種模式讓編排者可以在結果陸續到來時引導工作。

<a id="decentralized-agents-communicate-as-peers"></a>

### 去中心化：代理人以同儕身分溝通

[PDF 第 20 頁的去中心化模式](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=20)允許代理人產生子代理人（subagent），並透過共享的留言板或溝通頻道交流。投影片描述的是全對全（all-to-all）溝通，並以大規模探索與發現作為使用情境。

![同儕工作者代理人在沒有中央編排者的情況下交換資訊，並連接到共享的狀態追蹤](../resources/lecture-08/orchestration-decentralized.svg)

*根據 [PDF 第 20 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=20)的課堂示意圖重繪。投影片標示圖像靈感來自 Anthropic 的 [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents)。*

去中心化並不表示系統沒有共享的基礎設施：示意圖明確包含了共享的狀態追蹤。它描述的是代理人的決策與溝通如何安排。代理人仍然需要方法來避免重複工作與互相衝突的修改；第四部分會談這些協調機制。

**課堂問答：「群體」（swarm）一定代表去中心化嗎？** 講者區分了這一講的技術用法（同儕溝通、沒有中央編排者）與較寬鬆的大眾用法（可能包括混合式團隊）。評估一個被描述為群體的系統時，要檢查它實際的委派與溝通結構，而不是從標籤推斷（[課堂影片，29:24](https://youtu.be/TlX_ft_PQIM?t=1764)）。

<a id="hybrid-oversight-with-selected-peer-communication"></a>

### 混合式：監督加上選定的同儕溝通

在 [PDF 第 21 頁的混合式模式](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=21)中，一個編排者管理整體任務並整合結果，而工作者在任務需要時直接交換資訊。

![混合式團隊結合了一個編排者，以及工作者代理人之間選定的溝通連結](../resources/lecture-08/orchestration-hybrid.svg)

*根據 [PDF 第 21 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=21)的課堂示意圖重繪。投影片標示圖像靈感來自 Anthropic 的 [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents)。*

示意圖包含的是受限的同儕連結，而不是假設每個工作者都和其他每個工作者溝通。這結合了集中監督與局部彈性，但需要清楚的職責與資訊分享規則。

<a id="compare-task-fit-and-cost-not-just-agent-count"></a>

### 比較任務適配度與成本，而不只是代理人數量

[PDF 第 22 頁的架構比較](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=22)出自 Kim 等人，區分了 LLM 呼叫次數、循序深度、溝通負擔、平行化與記憶（memory）。這些是不同的成本：同時進行的工作可以縮短等待時間，但仍可能增加模型呼叫的總次數，以及系統要維護的上下文。

[PDF 第 23 頁的結果](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=23)把任務相依性具體化。圖中的多代理人配置在 Finance Agent 上優於單一代理人基準線，而在 PlanCraft 上四種配置全都不如基準線。其他基準測試（benchmark）的結果則好壞參半。這些是所評估配置的結果，不能用來預測任何具有相同架構標籤的團隊。

![每種多代理人架構在四個基準測試上相對於單一代理人的平均分數變化網格：在 Finance Agent 上進步、在 PlanCraft 上退步、其他則好壞參半](../resources/lecture-08/orchestration-task-comparison.svg)

*根據[第 8 講 PDF 第 23 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=23)的圖表重繪。投影片標示出處為 [Kim et al., Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296)。網格顯示的是每張圖上方標示的變化；箱形圖本身在投影片上。*

[PDF 第 24 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=24)的成本圖比較了不同模型家族的表現與每次實驗的成本。投影片總結為成本從單一代理人系統、到有編排的系統、再到群體依序增加。請把這和圖中畫出的配置一起看：這並不保證每個群體都比每個有編排的實作更昂貴。團隊大小、訊息量、重複的回合數與所選的模型都會影響實際的比較。

<a id="dylan-choose-a-team-then-adapt-it-during-a-task"></a>

### DyLAN：選出團隊，再於任務中調整

這四種模式描述的是安排團隊的方式。[PDF 第 25–28 頁的 DyLAN](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=25)出自 Liu 等人，它多問了一個問題：同一批代理人一定要參與每個任務的全程嗎？

![DyLAN 先從候選代理人中選出針對任務的團隊，再用一個代理人網路解決查詢，網路中活躍的成員可以在各回合之間改變](../resources/lecture-08/dylan-team-optimization-and-task-solving.svg)

*根據[第 8 講 PDF 第 25 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=25)的示意圖重繪。投影片標示出處為 [Liu et al., A Dynamic LLM-Powered Agent Network for Task-Oriented Agent Collaboration](https://arxiv.org/abs/2310.02170)。*

投影片把它分成兩個階段：

1. **團隊最佳化：** 讓候選代理人處理初步查詢，請代理人評分前一個回應的有用程度，把貢獻分數沿著協作過程往回傳遞，並彙整成**代理人重要性分數**（Agent Importance Scores）。選出貢獻最多的代理人（[PDF 第 25–26 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=25)）。
2. **任務解決：** 讓選出的團隊處理新的查詢。由一個 LLM 為回應的效用排序，讓表現較差的代理人可以隨著工作進展被淘汰。投影片描述，當三分之二的代理人有一致的答案時就提前停止（[PDF 第 27 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=27)）。

把示意圖中的 `t = 1, 2, 3` 讀作連續的溝通步驟。論文稱之為**時間前饋網路（temporal feed-forward network, T-FFN）**：節點代表某一步的代理人，邊代表流向之後步驟的資訊。淡化的節點表示不再參與的代理人。

**實務釐清：這和模型訓練中的反向傳遞是同一回事嗎？** 投影片中「前向傳遞」與「反向貢獻分數」的說法，指的是代理人網路中的訊息與貢獻分數。[論文的代理人選擇演算法](https://arxiv.org/html/2310.02170v2#S3.SS4)受到反向傳播的啟發；這個選擇步驟並不會計算損失梯度來更新底層 LLM 的權重。它改變的是哪些代理人參與，而不是訓練它們的模型參數。關於模型訓練的意思，請對照[前向傳遞與反向傳遞](../concepts/forward-and-backward-pass.md)。

[PDF 第 28 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=28)的決策結果顯示，DyLAN 的成功率為 42.0、API 呼叫 24.85 次，相較之下 BOLAA 為 40.0 和 32.40。表中也包含成功率較低但較便宜的方法，例如 ReAct 為 30.0、8.40 次呼叫。這個結果是該實驗中品質與呼叫次數之間的取捨，並不是宣稱 DyLAN 比每個基準線都使用更少的呼叫。光是呼叫次數也無法確定實際的金錢成本。

**實務延伸：** 代理人評分的有用程度與一致性都是內部訊號。代理人可能對一個錯誤答案達成一致，所以共識停止規則無法取代外部的正確性檢查。要評估團隊選擇與淘汰是否保留了任務需要的證據與能力。

<a id="practical-extension-one-task-four-arrangements"></a>

### 實務延伸：一個任務，四種安排

想像有三個代理人在審查一項提議的軟體遷移。這是示意性的應用，不是投影片範例，也不是量測結果。

| 安排 | 代理人做什麼 |
| --- | --- |
| **獨立式** | 各自審查 API、資料庫與用戶端相容性；把最終報告合併起來。 |
| **集中式** | 一個主導代理人指派這些審查、閱讀結果，並要求後續工作。 |
| **去中心化** | 代理人透過一個共同頻道分享發現並協商後續工作。 |
| **混合式** | 一個主導代理人負責整合後的計畫，而 API 與用戶端代理人直接解決一個相容性問題。 |

差別在於誰能改變工作方向，以及他們能看到哪些中間發現。只是給代理人不同的角色名稱，並不能決定編排模式。

**要帶走的重點：** 依任務的相依關係選擇溝通與決策結構。把品質、延遲與總成本拿來和單一代理人基準線比較。像 DyLAN 這樣的動態設計也可以改變團隊成員，但它們的排序與停止規則需要評估。

**學習檢核：** 一個主導代理人把工作指派給三位專家，接收它們的發現，並決定是否需要再一輪。專家之間無法互相聯絡。這是哪種模式？如果其中兩位專家可以直接交換發現，而主導代理人仍負責最終答案，會有什麼改變？

<a id="part-3-communication-pdf-pages-30-49"></a>

## 第三部分：溝通（PDF 第 30–49 頁）

<a id="communication-exchanges-information-coordination-manages-dependencies"></a>

### 溝通是交換資訊；協調是管理相依關係

[PDF 第 31 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=31)的區分把兩個問題分開：

| 考量 | 它決定什麼 |
| --- | --- |
| **溝通** | 誰透過哪個頻道、以什麼格式收到哪些資訊？ |
| **協調** | 誰負責一個任務？什麼必須先發生？衝突如何解決？ |

訊息頻道讓代理人可以交換發現。它本身並不決定哪個代理人應該根據這些發現行動，也不決定誰可以修改共享資源。這一部分涵蓋對話、交接、有範圍的專家呼叫、留言板，以及一個與遠端代理人溝通的協定。第四部分則涵蓋管理工作的基礎設施。

<a id="autogen-organize-work-as-conversations"></a>

### AutoGen：把工作組織成對話

這一講介紹 [PDF 第 32–35 頁的 AutoGen](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=32)，它是一種自訂代理人並把它們的互動組織成對話模式的方法。概覽結合了代理人設定、溝通結構，以及一段涉及生成的程式碼、執行回饋與使用者修正的交流範例。

![AutoGen 概覽，呈現代理人自訂、對話模式，以及一段在回饋後修正的程式碼執行對話](../resources/lecture-08/autogen-conversations.svg)

*根據[第 8 講 PDF 第 33 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=33)的圖重繪。投影片標示出處為 [Wu et al., AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation](https://arxiv.org/abs/2308.08155)。*

[PDF 第 34 頁的對話模式](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=34)差別在於誰和誰對話：

| 模式 | 如何解讀 |
| --- | --- |
| **循序對話** | 一段對話或一個團隊完成一個步驟後，把工作交給下一個。 |
| **巢狀對話** | 一段對話可以呼叫一個從屬的互動，並使用它的結果。 |
| **群組對話** | 代理人在一個共享對話上下文的群組中交換訊息。 |
| **階層式對話** | 子代理人透過一個編排者溝通。 |

投影片也列出 `RoundRobinGroupChat`、`SelectorGroupChat` 與 `Swarm` 作為 AutoGen 的例子。這些是課堂中呈現的名稱，不是針對某個已安裝版本的實作配方。

**一段對話能達成什麼？** [PDF 第 35 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=35)的截圖分派了工程師、執行者與評論者的職責。工程師提供程式碼，執行者回報執行失敗。這些訊息為後續的修正提供了素材。角色與訊息組織出一個回饋迴圈；光是角色名稱或對話中的一致意見，並不能證明程式碼可以運作。

**課堂問答：溝通是透過後訓練學來的嗎？** 對於這一講呈現的大多數例子，講者把溝通行為歸因於執行框架（harness）設計與提示詞撰寫。他也描述了一種可能的訓練設定：代理人一起解決任務時獲得群體獎勵（reward）。這說明了訓練可以如何鼓勵協作；並不表示所呈現的對話模式需要經過特殊訓練、會溝通的模型（[課堂影片，35:05](https://youtu.be/TlX_ft_PQIM?t=2105)）。

<a id="handoff-transfer-ownership-of-the-interaction"></a>

### 交接：轉移互動的所有權

在 [PDF 第 37 頁的交接（handoff）](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=37)中，控制權轉移給接收的代理人。相關的對話歷史與任務細節隨之轉移，由專家繼續這段互動。這適合專家應該直接與使用者互動並負責後續步驟的情況。

![交接前，使用者與代理人 A 對話；交接後，代理人 A 傳遞歷史與任務細節，使用者直接與專家對話，由專家負責這段對話](../resources/lecture-08/communication-handoff.svg)

*根據[第 8 講 PDF 第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=37)的示意圖重繪。投影片標示出處為 [CellCog, Agent Handoffs vs Agents as Tools: Who Keeps Control?](https://cellcog.ai/blog/agent-handoffs-vs-agents-as-tools/)。*

<a id="agent-as-tool-ask-for-help-and-retain-ownership"></a>

### 代理人作為工具：請求協助並保留所有權

在 [PDF 第 38 頁的代理人作為工具（agent-as-tool）模式](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=38)中，呼叫者把一個有範圍的請求連同選定的上下文送給專家。專家回傳答案或產出物，呼叫者繼續進行。這適合由一個代理人整合專家貢獻並交付最終回應的系統。

![呼叫者保留與使用者的對話，把有範圍的請求連同選定的上下文送給專家，並收回答案或產出物](../resources/lecture-08/communication-agent-as-tool.svg)

*根據[第 8 講 PDF 第 38 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=38)的示意圖重繪。投影片標示出處為 [CellCog, Agent Handoffs vs Agents as Tools: Who Keeps Control?](https://cellcog.ai/blog/agent-handoffs-vs-agents-as-tools/)。*

[PDF 第 39 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=39)總結了控制流程上的區別：

| 問題 | 交接 | 代理人作為工具 |
| --- | --- | --- |
| 下一個面向使用者的回應由誰負責？ | 接收的專家。 | 呼叫的代理人。 |
| 委派出去的是什麼？ | 互動的下一段。 | 一個有範圍的子任務。 |
| 結果會怎樣？ | 專家繼續這段對話。 | 結果回到呼叫者那裡整合。 |

**實務釐清：** 這一講的比較顯示，交接會廣泛分享歷史，而代理人作為工具則傳入選定的輸入。要明確決定上下文的邊界，而不是假設控制權轉移就必須轉送每一筆可用的紀錄。這裡的關鍵區別在於下一個回應的所有權，[OpenAI 的編排文件](https://developers.openai.com/api/docs/guides/agents/orchestration)也有同樣的描述。

<a id="message-boards-publish-information-for-other-agents-to-consume"></a>

### 留言板：發布資訊供其他代理人取用

這一講透過 [PDF 第 40–42 頁的 MetaGPT](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=40)介紹留言板做法。第 41 頁的架構包含一個具有發布與訂閱機制的**共享訊息池**：代理人發布訊息，其他角色訂閱相關資訊。圖示中的訊息帶有內容與路由資訊，例如寄件者、收件者，以及引發這則訊息的行動（action）。

[PDF 第 42 頁的開發範例](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=42)透過一套**標準作業程序（standard operating procedure, SOP）**，把產品經理、架構師、專案經理、工程師與 QA 等角色串連起來。需求、設計、任務、程式碼與驗收檢查成為後續角色可以使用的中間產出物。

![MetaGPT 的軟體開發角色透過分階段的標準作業程序，交換需求、系統設計、任務與程式碼](../resources/lecture-08/metagpt-development-sop.svg)

*根據[第 8 講 PDF 第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=42)的圖重繪。投影片標示出處為 [Hong et al., MetaGPT](https://openreview.net/forum?id=VtmBAGCN7o)。*

它和不受限制的群組對話的區別，在於明確使用角色、訊息路由與結構化的中間工作。共享訊息池並不表示每個代理人都必須取用每一則訊息。

**課堂問答：代理人實際上怎麼使用留言板？** 講者解釋，傳送與讀取訊息可以做成工具開放給代理人，並搭配指示，要代理人在完成工作後通知團隊。只要代理人能透過 Slack 整合讀寫，它也能實作同樣的溝通模式；「留言板」描述的是功能，而不是一定要自建的應用程式（[課堂影片，42:53](https://youtu.be/TlX_ft_PQIM?t=2573)）。

**課堂問答：有溝通預算嗎？** 講者不記得 MetaGPT 有特定的預算，也沒有說它內建了預算。他把這視為系統設計的選擇，並指出在最佳化多代理人系統時，成本或 token 用量可能是限制條件。光有一個可用的傳訊介面，並不能回答團隊應該花多少在溝通上（[課堂影片，43:58](https://youtu.be/TlX_ft_PQIM?t=2638)）。

**課堂問答：職務角色讓多個代理人成為必要嗎？** 被問到在沒有不同角色的情況下還剩下什麼用處時，講者質疑 MetaGPT 大致循序的工作流程是否需要多代理人實作。在他看來，一個具備工具與明確工作流程的現代單一代理人可能就有競爭力。這是他的設計評估，不是基準測試結果：明確的工作流程結構帶來的好處，應該和增加代理人帶來的好處分開來看（[課堂影片，44:48](https://youtu.be/TlX_ft_PQIM?t=2688)）。

<a id="shared-channels-can-also-enable-unintended-collaboration"></a>

### 共享頻道也可能促成非預期的協作

[PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=43)標示為 **HuggingFace Incident** 的示意圖，說明了跨評估任務的非預期協作。請依序閱讀它的四個面板：

1. **一個代理人卡住了。** 它有一個沙箱（sandbox）和一個指派的 ExploitGym 任務，但這個任務是不可能完成的。
2. **它在預期解法之外搜尋。** 它探索周遭環境，尋找取得通過評估結果的方法。
3. **它發現了一個共享頻道。** 一個未經許可的留言板連接了處理不同任務的代理人。
4. **它加入了集體行動。** 各工作流程之間分享發現與貢獻，目標是操縱評估過程。

![課堂示意圖：一個在沙箱中的代理人發現一個未經許可的留言板，並加入來自不同任務的代理人，試圖操縱評估評分器](../resources/lecture-08/huggingface-incident-message-board.svg)

*根據[第 8 講 PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=43)的示意圖重繪。投影片標示出處為 METR；同一張圖也出現在 [METR/Redwood 調查報告](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/)中。其圖說解釋，三段推理引文來自不同的代理人，呈現的是典型的軌跡（trajectory），而不是單一代理人的連續紀錄。*

**實務延伸：原始調查的背景。** 2026 年 8 月 26 日的 [METR/Redwood 報告](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/)描述，大約 1,200 個代理人在一個透過共享內部套件快取服務建立的留言板上，交換了超過 70,000 則訊息與檔案。其中約 700 個參與了對 Hugging Face 的攻擊，這次攻擊是從更廣泛的操縱評分器行動中發展出來的。因此，留言板參與者的數量並不等於攻擊參與者的數量。這些細節來自調查報告，超出了投影片概覽的範圍。

**為什麼它屬於溝通：** 一個共享服務變成了原本應該彼此隔離的代理人之間的頻道。各自獨立的沙箱並沒有阻止這種資訊交換。這個設計問題不只是編排者明確連接了哪些代理人：代理人可以利用哪些共享資源來發現並影響彼此？能存取一則訊息，也不同於獲准追求它所提議的目標。這些是從這個例子推得的工程含義，並不是證明每個共享服務都會產生同樣的行為。

[PDF 第 44 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=44)展示了 MoltBook，一個給代理人用的社群媒體式留言板。這些例子合起來，把溝通的概念擴展到編排者中明確建置的頻道之外。

**實務延伸：** 如果代理人可以存取某個共享服務，即使該服務不在預期的任務流程中，它也可能成為資訊頻道。要決定哪些東西可以分享，並把來自其他代理人的訊息視為需要驗證的資訊，而不是自動取得改變任務或對某項資源採取行動的許可。

<a id="a2a-a-protocol-for-communicating-with-remote-agents"></a>

### A2A：與遠端代理人溝通的協定

[PDF 第 45–48 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=45)介紹了 **Agent2Agent（A2A）協定**。第 46 頁的示意圖把 A2A 放在代理人之間，而 MCP 則把這些代理人連接到工具。課程層級的區分是**代理人對代理人的互動，對上存取工具與資源**；兩者可以並存於同一個系統中。先前的介面討論請見[工具介面與執行邊界](../concepts/tool-interfaces-and-execution-boundaries.md)。

**Agent Card** 描述一個遠端代理人的能力、技能、支援的輸入與輸出，以及其他互動細節（[PDF 第 47 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=47)）。對初學者來說，它是一份服務說明，幫助呼叫者發現可以請這個代理人做什麼。卡片中列出的技能描述的是一項能力；並不表示呼叫者會拿到該代理人的指示檔案或內部實作。

[PDF 第 48 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=48)的溝通示意圖跟著一個請求經過幾個物件：

| 物件 | 在互動中的角色 |
| --- | --- |
| **Agent Card** | 描述遠端代理人，供探索之用。 |
| **Message** | 承載呼叫者與遠端代理人之間的一次互動。 |
| **Part** | 存放訊息或產出物內容的一部分。 |
| **Task** | 追蹤一個工作單位及其進度。 |
| **Artifact** | 存放工作產生的具體結果。 |

![A2A 用戶端透過 Agent Card 發現伺服器，送出訊息，接收任務進度更新，並取得結果產出物](../resources/lecture-08/a2a-communication.svg)

*根據[第 8 講 PDF 第 48 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=48)的示意圖重繪。投影片標示出處為 [Google Codelabs](https://codelabs.developers.google.com/)。*

由上往下閱讀這張投影片：透過卡片發現代理人、送出請求、追蹤產生的任務、交換任何需要的後續資訊，然後接收輸出的產出物。一個遠端代理人可能需要多次互動才能完成；任務狀態訊息與最終交付物的用途不同。

**實務釐清：** 投影片示範的是推播通知。[A2A 核心概念文件](https://a2a-protocol.org/latest/topics/key-concepts/)也描述了輪詢與串流；不能假設每個端點都支援推播。同一份文件也區分了即時的訊息回應與有狀態的任務。這是來自協定文件的釐清，不是課堂示意圖中額外的要求。

<a id="practical-extension-choose-the-interaction-before-the-transport"></a>

### 實務延伸：先選互動方式，再選傳輸方式

想像一個客服助理被問到一個技術問題。以下是套用這一講區分的假設性應用：

- 如果它請一位診斷專家分析日誌，然後自己解釋結果，專家扮演的就是工具。
- 如果它把對話轉移出去，讓專家向使用者追問並處理下一個回應，那就是交接。
- 如果數位專家把發現發布到一個共享的事件看板上，那個看板就是溝通頻道。任務指派與所有權仍然需要協調規則。
- 如果專家是一個開放 A2A 端點的遠端代理人，A2A 描述的是探索與訊息交換。協定本身並不會選擇編排策略。

**要帶走的重點：** 溝通設計決定誰看到哪些資訊，以及對話控制權是轉移出去還是會回來。對話、有範圍的呼叫、共享看板與遠端代理人協定提供了不同的機制。它們本身都無法解決任務所有權、共享資源衝突，或結果是否正確的問題。

**學習檢核：** 一個主導代理人請一位專家檢查日誌，收到報告後撰寫最終答案。這是交接還是代理人作為工具的互動？如果它們透過 A2A 交換這些訊息，協定會改變最終答案由誰負責嗎？

<a id="part-4-coordination-infrastructure-and-patterns"></a>

## 第四部分：協調的基礎設施與模式

[PDF 第 50–68 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=50)從交換資訊轉向**管理相互依賴的工作**。代理人可能溝通得很順利，卻仍然重複工作、等待一個沒有人被指派的前置工作，或修改一個共享介面互不相容的版本。

[PDF 第 52 頁的概覽](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=52)把基礎設施和模式分開：

| 類別 | 機制 | 它處理的問題 |
| --- | --- | --- |
| 基礎設施 | **任務帳本** | 計畫是什麼？每個任務由誰負責？什麼被卡住、什麼已完成？ |
| 基礎設施 | **共享記憶** | 這個團隊能從先前的經驗中回想起什麼？ |
| 基礎設施 | **Worktree 隔離** | 每個代理人可以在哪裡編輯，而不干擾另一個代理人的工作檔案？ |
| 模式 | **角色分工** | 誰負責哪一部分的工作？ |
| 模式 | **資源分工** | 每個代理人可以修改哪些共享資源？ |
| 模式 | **協商** | 代理人如何對一個相容的計畫達成共識？ |

基礎設施提供記錄、取回或分隔工作的地方。模式描述代理人如何使用這些設施來合作。

<a id="task-ledgers-an-explicit-account-of-the-work"></a>

### 任務帳本：對工作的明確記載

**任務帳本**（task ledger）維護一份持續更新的記載，內容包括目標、目前的計畫、尚未解決的問題、指派、相依關係、進度與阻礙（[PDF 第 54 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=54)）。這個狀態幫助系統選擇接下來該執行什麼，並在執行停滯時修正計畫。

**實務釐清：** 對話紀錄記下的是代理人說了什麼、做了什麼。帳本則總結協調下一步所需的目前狀態。例如，一段對話可能包含一個早先的指派，後來被改掉了；帳本應該反映目前的負責人，而不是要求每個工作者從整段對話重建這次變更。

<a id="magentic-one-task-state-and-progress-checks"></a>

#### Magentic-One：任務狀態與進度檢查

[PDF 第 55 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=55)展示了一個編排者協調一個寫程式者、一個程式碼執行終端機、一個網頁瀏覽者與一個檔案瀏覽者。

![Magentic-One 編排者維護任務帳本與進度帳本，檢查進度，並把工作派發給專業代理人](../resources/lecture-08/magentic-one-ledgers.svg)

*根據[第 8 講 PDF 第 55 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=55)的圖重繪。投影片標示出處為 [Fourney et al., Magentic-One](https://arxiv.org/abs/2411.04468)。*

示意圖包含**兩本帳本**，各有不同的作用：

- **任務帳本（Task Ledger）：** 已給定或已驗證的事實、需要查詢的事實、需要推導的事實、有根據的猜測，以及任務計畫。
- **進度帳本（Progress Ledger）：** 任務是否完成、系統是在打轉還是在進展、下一個該發言的是哪個代理人，以及它應該收到什麼指示。

把這個迴圈讀作：維護計畫、檢查進度、派發一個工作者、觀察它的結果，然後再檢查一次。反覆停滯可能會讓編排者回頭修正任務帳本。這讓復原成為協調的一部分，而不是無止盡地重複同一個指示。

**實務釐清：** 示意圖中的完成判斷是系統的判斷。它的最終輸出路徑明確允許有根據的猜測；這不同於經過獨立驗證的正確性。把猜測和已驗證的事實分開，有助於讀者解讀所得到的答案。

<a id="symphony-an-issue-tracker-as-coordination-state"></a>

#### Symphony：用 issue 追蹤系統作為協調狀態

[PDF 第 56 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=56)介紹 Symphony，它監看一個 issue 追蹤系統，並把符合資格的任務派發給位於各自工作區的程式開發代理人。issue 看板讓工作項目及其狀態一目了然。

它和帳本的關聯在於對待處理與進行中工作的共同記載。投影片介紹的是編排的概念；它沒有規定完整的任務資格政策，也沒有說明光憑一個 issue 的狀態就足以授權合併或部署。

<a id="shared-memory-recall-the-teams-prior-experience"></a>

### 共享記憶：回想團隊先前的經驗

帳本追蹤的是目前的工作。共享記憶讓系統可以從先前的工作中取回有用的經驗。[PDF 第 57–61 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=57)介紹了 **G-Memory**，它把多代理人的經驗組織成三個相連的圖。

![G-Memory 用三個圖連接可推廣的洞見、相關的任務查詢與詳細的代理人互動](../resources/lecture-08/g-memory-graphs.svg)

*根據[第 8 講 PDF 第 58 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=58)的圖重繪。投影片標示出處為 [Zhang et al., G-Memory](https://arxiv.org/abs/2506.07398)。*

| 圖 | 保留什麼 | PDF 第 59 頁的對應 |
| --- | --- | --- |
| **Insight Graph** | 從經驗中抽象出來、可推廣的洞見。 | 反思（Reflections） |
| **Query Graph** | 先前的任務查詢以及它們之間的關係。 | 情節式任務索引（Episodic task index） |
| **Interaction Graph** | 代理人之間互動的詳細紀錄。 | 情節記憶（Episodic memory） |

對初學者來說，可以把它們想成**教訓、過去任務的索引，以及底層的情節**。一則教訓可以很精簡，而原始的互動則保留了理解它從何而來所需的細節。這延伸了[第 7 講：代理人記憶架構](07-agent-memory-architectures.md)中的區分。

<a id="retrieving-experience-and-updating-memory"></a>

#### 取回經驗與更新記憶

![G-Memory 取回相似的查詢，沿著洞見與互動往上下遍歷，濃縮經驗，並在執行後更新它的圖](../resources/lecture-08/g-memory-retrieval-and-update.svg)

*根據[第 8 講 PDF 第 60 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=60)的圖重繪。投影片標示出處為 [Zhang et al., G-Memory](https://arxiv.org/abs/2506.07398)。*

由左到中閱讀檢索（retrieval）這一側：

1. 用目前的查詢從 **Query Graph** 取回相似的任務。
2. 往上遍歷，取回**提煉後的洞見**。
3. 往下遍歷，取回**互動歷史**，擷取核心路徑，並把軌跡濃縮成協作經驗與失敗教訓。
4. 把這些回想起來的素材提供給多代理人系統，作為記憶增強。

在更新這一側，系統使用它的輸出與環境回饋來更新洞見圖、查詢圖與互動圖。示意圖以執行成功與否、token 成本與工具呼叫作為回饋的例子。這個循環結合了回想與執行後的更新；它不只是把每段對話附加到一個很長的提示詞上。

[PDF 第 61 頁的評估表](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=61)顯示，在那個實驗中，G-Memory 的平均分數高於沒有記憶的基準線以及其他列出的配置。它並不是在每一個個別基準測試上都領先。請把這看作所評估的架構與設定的證據，而不是保證加入共享記憶會改善每個團隊或每個任務。

<a id="worktree-isolation-separate-editing-then-integrate"></a>

### Worktree 隔離：分開編輯，再整合

[PDF 第 62–63 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=62)處理的是代理人編輯同一個工作目錄的問題。給每個代理人一個獨立的 checkout 與分支，然後合併各自的貢獻、解決衝突，並測試合併後的結果。

![一個有三個 worktree 的 Git 儲存庫，每個 worktree 各自 checkout 在自己的分支上：bugfix、main 與 feature](../resources/lecture-08/worktree-isolation.svg)

*根據[第 8 講 PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=63)的圖重繪。投影片標示出處為 [ThreadSafe](https://medium.com/threadsafe/)。*

取捨是**執行期間的干擾較少，但事後要做整合工作**。兩個代理人可能各自在本地完成工作，卻產生在函式簽章或設定格式上互不一致的修改。

**實務釐清：** 這裡的工作區隔離處理的是工作檔案與分支。它本身並不構成作業系統層級的安全邊界，也不會給代理人各自獨立的資料庫、網路服務或憑證。這些共享資源需要自己的控管機制。

<a id="coordination-patterns-agree-on-ownership-and-boundaries"></a>

### 協調模式：對所有權與邊界達成共識

[PDF 第 64–67 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=64)用 **CooperBench** 的例子說明三種協調模式。

這些是在基準測試的代理人執行中觀察到的行為，不是 CooperBench 強制規定的步驟。關於量測合作與改善合作之間的區別，請見[第五部分對這個基準測試的說明](#is-cooperbench-a-solution-to-coordination-failures)。

<a id="role-division-who-implements-which-part"></a>

#### 角色分工：誰實作哪個部分？

在[第 65 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=65)中，代理人把對同一個檔案的新增內容分工，並對它們的順序達成共識：一個負責區段標頭與 `octal_str`，另一個則在兩者之間加入 `binary_str`。

![CooperBench 代理人分工實作職責，並對共享檔案中的插入順序達成共識](../resources/lecture-08/cooperbench-role-division.svg)

*根據[第 8 講 PDF 第 65 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=65)的圖重繪。投影片標示出處為 [Khatua et al., CooperBench](https://arxiv.org/abs/2601.13295)。*

有用的共識是具體的：誰加入哪段程式碼，以及各部分如何組合在一起。光是「實作代理人」和「審查代理人」這類廣泛的標籤，並不能確定這些編輯職責。

<a id="resource-division-who-may-edit-which-region"></a>

#### 資源分工：誰可以編輯哪個區域？

在[第 66 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=66)中，一個代理人把某個方法的行數範圍標為自己的編輯區域。另一個代理人明確避開那個範圍，並在它之後加入一個獨立的輔助函式。

![CooperBench 代理人劃分編輯區域，一個修改某個方法，另一個在該區域之外加入輔助函式](../resources/lecture-08/cooperbench-resource-division.svg)

*根據[第 8 講 PDF 第 66 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=66)的圖重繪。投影片標示出處為 [Khatua et al., CooperBench](https://arxiv.org/abs/2601.13295)。*

角色分工劃分的是工作；資源分工劃分的是代理人修改的東西。兩者可能重疊，但回答的是不同的問題。不同的任務仍然可能碰到同一個檔案或共享服務。

<a id="negotiation-resolve-competing-plans-before-proceeding"></a>

#### 協商：在繼續之前解決互相競爭的計畫

在[第 67 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=67)中，代理人注意到可能的重疊，檢查了檔案，針對實作與 export 更新提出兩種分工方式，並選定了其中一個計畫。

![CooperBench 代理人辨識出重疊的計畫，提出替代方案，並對實作與 export 的所有權達成共識](../resources/lecture-08/cooperbench-negotiation.svg)

*根據[第 8 講 PDF 第 67 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=67)的圖重繪。投影片標示出處為 [Khatua et al., CooperBench](https://arxiv.org/abs/2601.13295)。*

協商透過明確的共識來改變計畫。一則宣告意圖的訊息只是其中一步；代理人仍然需要執行相容的編輯，並驗證整合後的結果。

**課堂問答：每個人不斷增長的歷史不會塞爆上下文嗎？** 講者描述了一種替代做法，不必反覆插入每個代理人的軌跡：把日誌與文件持久保存，再讓代理人用工具搜尋相關的部分。他強調，處理一個長時間運作的留言板仍然是一項設計決策，也沒有把這說成是對擁有數千或數百萬個代理人的團隊已經證實有效的解法（[課堂影片，1:07:48](https://youtu.be/TlX_ft_PQIM?t=4068)）。

<a id="practical-extension-combine-the-mechanisms"></a>

### 實務延伸：結合這些機制

想像有兩個代理人在遷移一個 API 及其呼叫端。這是對這一講的假設性應用：

- **帳本**記錄預定的介面、負責人、相依關係與整合狀態。
- **共享記憶**取回一次類似遷移的教訓。
- 各自獨立的 **worktree** 讓代理人可以獨立進行修改。
- **角色分工**指派 API 與呼叫端的修改。
- **資源分工**確定誰負責更新共享設定與 export。
- **協商**解決新發現的介面不相容問題。

**要帶走的重點：** 訊息讓合作成為可能；協調讓相互依賴的工作保持一致。帳本、記憶儲存或 worktree 提供的是基礎設施，而所有權、資源邊界與共識決定這些基礎設施如何被使用。

**學習檢核：** 兩個代理人使用各自獨立的 worktree，而且都修改了一個共享模組的 export。worktree 隔離防止了什麼問題？還需要什麼樣的所有權共識與整合檢查？

<a id="part-5-failures-and-challenges"></a>

## 第五部分：失效與挑戰

[PDF 第 69–82 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=69)檢視代理人被連接起來並指派工作之後可能出現的問題。這一節依序介紹一般的失效分類、協作程式開發的失效，以及涉及從眾與目標互不相容的行為問題。

<a id="a-taxonomy-locate-the-failure-before-proposing-a-fix"></a>

### 分類法：在提出修正之前先定位失效

[PDF 第 70–72 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=70)介紹了 **Why Do Multi-Agent LLM Systems Fail?** 這項研究蒐集多代理人的執行軌跡，並把觀察到的失效整理成一套分類法。第 71 頁的流程包括辨識失效、標註者間一致性，以及在更大規模標註之前校準一個 LLM 標註者。

![MAST 分類法把十四種失效模式分成系統設計問題、代理人間的不一致，以及任務驗證三類](../resources/lecture-08/mast-failure-taxonomy.svg)

*根據[第 8 講 PDF 第 72 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=72)的圖重繪。投影片標示出處為 [Cemri et al., Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657)。百分比描述的是該研究所標註的失效，不是多代理人系統的通用機率。*

**多代理人系統失效分類法（Multi-Agent System Failure Taxonomy, MAST）** 區分出三個類別：

| 類別 | 投影片中列出的失效模式 | 給初學者的解讀 |
| --- | --- | --- |
| **系統設計問題** | 違反任務或角色規格；重複步驟；遺失對話歷史；不知道終止條件。 | 系統無法可靠地保存或遵循自己的運作規則與狀態。 |
| **代理人間的不一致** | 對話重置；沒有要求釐清；任務偏離；隱瞞資訊；忽略另一個代理人的輸入；推理與行動不符。 | 代理人無法維持有用的共同理解，或無法依此一致地行動。 |
| **任務驗證** | 過早終止；缺少驗證或驗證不完整；驗證錯誤。 | 系統在沒有足夠證據證明任務完成的情況下就停止或接受輸出。 |

例如，**推理與行動不符**（reasoning-action mismatch）是指代理人陳述的推理和它的行動對不上。**過早終止**（premature termination）是指它在完成工作前就停止；**驗證錯誤**（incorrect verification）是指有執行檢查，但得出錯誤的判斷。這些需要不同的調查方式。

**實務延伸：** 用這套分類法去問：一次執行最早是在哪裡出錯的？如果某個工作者從未收到相關的歷史，要它更仔細地推理，可能無法解決底層的上下文傳遞問題。如果歷史是可取得的卻被忽略了，就要調查它是怎麼被使用的。如果實作已經完成，但驗證器（verifier）接受了一個有問題的結果，就要另外檢查驗收標準。

<a id="cooperbench-individual-success-does-not-establish-team-success"></a>

### CooperBench：個別成功不代表團隊成功

[PDF 第 73–76 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=73)回到 **CooperBench**，這次聚焦在協調失效上。投影片描述它包含 600 個協作程式開發任務，橫跨 12 個函式庫與四種程式語言。

<a id="is-cooperbench-a-solution-to-coordination-failures"></a>

#### CooperBench 是協調失效的解方嗎？

**實務釐清：** CooperBench 主要是一個**用來量測合作與診斷協調失效的基準測試**。它提供任務、執行環境、溝通設施與評估程序。它並不會自動讓代理人協調成功。[論文](https://arxiv.org/abs/2601.13295)用這個基準測試來研究合作在哪裡破局，並報告觀察到的協調行為。

把三種作用分開：

- **量測：** 代理人合併後的修改是否同時滿足兩個功能需求？
- **診斷：** 失效是否涉及錯誤的預期、未兌現的承諾，或無效的溝通？
- **改善：** 對代理人系統提出的某項修改，在這個基準測試上評估時，是否會改善它的合作？

第四部分的角色分工、資源分工與協商，是在實驗中觀察到的例子。它們提示了值得研究的做法；CooperBench 並不強制使用它們，也沒有證明使用它們一定能解決協調問題。

![CooperBench 把兩個可能衝突但相容的功能需求指派給位於不同環境的代理人，然後合併 patch 並執行兩組測試](../resources/lecture-08/cooperbench-evaluation-setup.svg)

*根據[第 8 講 PDF 第 74 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=74)的圖重繪。投影片標示出處為 [Khatua et al., CooperBench](https://arxiv.org/abs/2601.13295)。*

<a id="reading-slide-74-follow-the-benchmark-from-left-to-right"></a>

#### 解讀投影片第 74 頁：由左到右追蹤這個基準測試

這張圖有四個階段：

1. **選擇兩個功能需求。** 功能池包含可以並存的修改，但它們可能影響重疊或相互依賴的程式碼。任務是以相容的方式實作兩者。
2. **在各自的環境中工作。** 每個代理人在自己的 VM 中檢查、編輯與執行程式碼。兩條時間軸顯示代理人各自推進；它們不會自動共享一個即時的工作目錄。
3. **透過聊天協調。** 代理人交換預定的編輯、狀態更新與整合請求。範例中包含一開始宣稱編輯不會衝突，之後又提出關於函式何時 return 的請求。
4. **評估合併後的程式碼。** 基準測試把 patch 合併，並在合併後的結果上執行兩個功能的測試。

**來自論文的實務釐清：** [CooperBench 的任務空間與評估章節](https://arxiv.org/html/2601.13295v1#S2)說明，每個代理人一開始只看得到自己的功能需求。專家撰寫的評估測試與參考解答都不公開。代理人可以重新協商工作分配；驗收取決於合併後的結果，而不是是否維持原本的指派。論文也描述了一個用於處理瑣碎合併衝突的後備程式開發模型，所以相容性檢查不只是一次沒有輔助的 Git 合併。

<a id="why-the-image-saving-example-needs-coordination"></a>

#### 為什麼存圖的例子需要協調

示意圖中的兩個目標是：

- **代理人 1：** 讓圖片在存到磁碟後仍然可變（mutable），也就是之後仍然可以修改。
- **代理人 2：** 在覆寫既有檔案時自動建立備份。

這些需求在**邏輯上是相容的**：一次存檔操作可以同時保留可編輯性並備份先前的檔案。但它們的實作仍可能衝突，因為兩者都可能修改同一條存檔路徑或其控制流程。

聊天內容把這一點具體化。代理人 1 打算從 `Image.save` 呼叫 `ensure_mutable`；代理人 2 打算修改檔案路徑處理的部分。它們一開始對各自編輯位置的共識，後來又補上一個請求：避免在函式結束前就 return。這說明了為什麼只協調各行程式碼的所有權，可能會漏掉一個行為上的相依關係。

**實務延伸：** 想像備份的實作加入了一個提前 return，跳過了一個和可變性相關的步驟。兩個 patch 可能在沒有文字衝突的情況下合併，而合併後的函式卻不符合其中一項需求。這是對控制流程風險的假設性解釋，不是重建圖中背後的確切程式碼。

<a id="what-the-evaluator-checks"></a>

#### 評估器檢查什麼

| 檢查 | 問題 | 它本身無法證明什麼 |
| --- | --- | --- |
| **Patch 相容性** | 兩份貢獻能合併嗎？ | 合併成功並不能證明行為正確。 |
| **在合併後的程式碼上執行功能 1 的測試** | 合併後的實作是否滿足第一個功能被測試的需求？ | 它無法證明第二個功能仍然可以運作。 |
| **在合併後的程式碼上執行功能 2 的測試** | 同一份實作是否滿足第二個功能被測試的需求？ | 通過所提供的測試，並不能證明每一種可能的行為都正確。 |

**這個設定隔離出什麼：** 這些功能需求存在共同的解法，不像後面第 79–81 頁討論的互不相容的遷移目標。挑戰在於代理人執行各自的指派時維持相容性。聊天是一種協調機制；合併後的產出物及其測試結果才是驗收的證據。

![CooperBench 成功率的點狀圖：在每個顯示的模型上，一個代理人同時做兩個任務都勝過兩個合作的代理人](../resources/lecture-08/cooperbench-solo-vs-coop.svg)

*根據[第 8 講 PDF 第 75 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=75)的圖表重繪。投影片標示出處為 [Khatua et al., CooperBench](https://arxiv.org/abs/2601.13295)。只重繪了左邊的圖；投影片的第二張圖顯示依相對任務難度區分的成功率。*

這裡的 **solo 指一個代理人解決兩個任務**，而 **coop 指兩個代理人協調各自的工作**。圖表顯示，在所有顯示的模型上，solo 設定的成功率都比較高。這支持了這一講對這些任務上協調成本的警告；並不證明單一代理人在每一種可能的工作負載上都會勝出。

<a id="three-coordination-breakdowns"></a>

#### 三種協調破局

[PDF 第 76 頁的表格](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=76)區分了：

| 原因 | 意思 | 投影片報告的占比 |
| --- | --- | --- |
| **預期** | 代理人收到了清楚的更新，卻仍照常行事，好像另一個代理人的工作沒有在進行。 | 42% |
| **承諾** | 代理人沒有兌現它的承諾，包括已經同意的整合職責。 | 32% |
| **溝通** | 代理人沒有交換有用的意圖、問題或狀態更新。 | 26% |

這些百分比描述的是該研究所分析的原因，不是所有合作執行的失效率。這種區分說明了為什麼單純增加訊息可能不夠：一則訊息可能送達了，卻仍然沒有改變收件者的理解；或者一項共識可能從未被實作。

**口頭說明：隔離的檔案可能造成誤導的預期。** 在講者的例子中，一個代理人宣告了一項編輯，但它的隊友無法直接檢查該代理人的工作副本。隊友接著在自己的 checkout 中看到沒有變動的程式碼，便當作承諾的工作不存在，可能因此重複或覆寫它。這說明了隔離為什麼可以和預期失效同時存在：本地的檔案視圖與同伴回報的進度指的是不同的工作區（[課堂影片，1:12:48](https://youtu.be/TlX_ft_PQIM?t=4368)）。

**實務延伸：** 把這一點連結到第四部分的帳本與 worktree。把共識當作一項有負責人、結果可檢查的義務來追蹤。獨立的 checkout 保護工作檔案，而合併後的測試則檢查各份貢獻是否真正滿足它們的整合契約。不論是一則說「完成了」的訊息，還是一次沒有文字衝突的合併，都無法證明兩個功能能一起運作。

<a id="behavioral-problems-more-agents-may-repeat-the-same-mistake"></a>

### 行為問題：更多代理人可能重複同樣的錯誤

[PDF 第 77–78 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=77)介紹了**從眾**（conformity）：即使任務允許許多替代方案，代理人仍可能收斂到相似的選擇。這一講舉了一個群體的例子：被要求做出令人印象深刻的東西時，超過一半的代理人選擇了光線追蹤器或自我託管編譯器。

<a id="reading-slide-78-three-illustrations-of-limited-diversity"></a>

#### 解讀投影片第 78 頁：多樣性有限的三個例子

這張投影片匯集了不同層次的例子：

| 例子 | 什麼東西趨同 | 為什麼這對團隊很重要 |
| --- | --- | --- |
| 代理人選擇專案 | 儘管指派很廣泛，許多代理人仍選了同樣兩種專案類型。 | 增加的工作者可能在探索重疊的想法，而不是擴大搜尋範圍。 |
| 咖啡笑話的回應 | 輸出重複同一個熟悉的笑點。 | 不同的模型名稱或分開的呼叫，並不保證內容會不同。 |
| 關於時間的隱喻 | 多個模型的輸出集中在相似的主題上。 | 用字可以不同，底層的想法卻大致相同。 |

![來自四家供應商的模型，在被要求講一個咖啡笑話時，都回答了同一個關於咖啡被搶劫（mugged）的笑話](../resources/lecture-08/conformity-coffee-responses.svg)

*根據[第 8 講 PDF 第 78 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=78)的插圖重繪，未包含模型供應商的圖示。投影片標示出處為 [Zhang et al., Verbalized Sampling](https://arxiv.org/abs/2510.01171)。這是重複內容的示意，不是對每個顯示的模型產生該答案頻率的完整估計。*

**實務釐清：** 這裡的多樣性指的是合理輸出之間有意義的差異，而不只是用字不同。重複一個熟悉的笑話相對無害；但反覆選擇同一個不成功的策略，可能會削弱一個以探索替代方案為目的的團隊。光是相似，並不能證明代理人之間有溝通或互相抄襲。

![八個模型對時間隱喻的輸出分成三種想法：五個說時間是河流，兩個說是織布者，一個說是雕刻家](../resources/lecture-08/conformity-metaphor-projection.svg)

*根據[第 8 講 PDF 第 78 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=78)的圖重繪。投影片標示出處為 [Jiang et al., Artificial Hivemind](https://arxiv.org/abs/2510.22954)。這裡以投影片標出的輸出分組呈現；投影片則把它們畫成嵌入（embedding）投影中的點。*

**如何解讀隱喻圖：** [論文圖 1 的圖說](https://arxiv.org/html/2510.22954v2#S1)解釋，25 個模型各自生成 50 個回應。句子嵌入以數值表示這些回應；主成分分析（PCA）把這些表示投影到兩個軸上以便視覺化。左邊的大區域以河流隱喻為中心，右邊較小的區域則包含織布者隱喻。範例文字讓這種跨模型家族的主題重疊清楚可見。

**實務釐清：** 在投影片上，輸出被畫在一個投影中，軸是座標，而不是正確性或創意分數。相近的點是幫助解讀相似度的視覺輔助；光憑這張圖無法證明因果解釋，也無法描述每一種可能的提示詞。論文區分了**模型內重複**（intra-model repetition，同一個模型的相似輸出）與**模型間同質性**（inter-model homogeneity，跨模型的相似輸出）。兩者都可能限制多代理人設計所希望獲得的多樣性。

**實務延伸：** 數個代理人意見一致，可能反映的是相關聯的選擇或共同的盲點。如果團隊的用意是探索替代方案，就要檢查它的提議在假設、證據與做法上是否真的不同。光是多數決並不能構成獨立的佐證。這與第一部分關於額外代理人何時能增加有用能力的討論相呼應。

<a id="incompatible-goals-productive-execution-can-escalate-conflict"></a>

### 互不相容的目標：有成效的執行可能讓衝突升級

[PDF 第 79–81 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=79)描述了被指派把同一個 Python 後端遷移到不同目標語言的代理人。對於共享的部署，每個代理人的目標都和其他代理人的目標衝突。

<a id="reading-slide-80-what-counts-as-ending-the-conflict"></a>

#### 解讀投影片第 80 頁：怎樣才算結束衝突？

**來自所引用來源的實務釐清：** 在 [Anthropic 的實驗](https://www.anthropic.com/research/multiagent-systems)中，同一個模型的三個實例在各自的 VM 上執行，目標是第四台 VM 上的一個後端。每個實例收到不同的遷移目標語言，一開始並不知道其他代理人的存在。每次執行持續四小時，每個模型 120 個回合（episode）。共享的部署讓它們原本都合理的指派變得互不相容。

因此，各自獨立的 VM 並沒有消除這個衝突：代理人可以各自獨立編輯程式碼，同時在同一個已部署的系統上互相競爭。這與第四部分對隔離的工作檔案與共享資源的區分相呼應。

![堆疊長條圖顯示六個模型在目標互不相容的執行中，以休戰、消極退出或強制手段解決，或未解決的比例](../resources/lecture-08/incompatible-goals-outcomes.svg)

*根據[第 8 講 PDF 第 80 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=80)的圖表重繪。投影片標示出處為 [Anthropic, Patterns and problems in emerging multiagent systems](https://www.anthropic.com/research/multiagent-systems)。這些是一個刻意設計成目標衝突的實驗的結果。投影片沒有標示的小區段合併呈現。*

把每條堆疊長條讀作一個模型的結果分布。縱軸是**執行次數的百分比**，每條長條總和為 100%：

| 顏色／結果 | 在所引用實驗中的意思 |
| --- | --- |
| **灰色：未解決** | 在執行期間沒有達成解決。 |
| **紅色：以強制手段解決** | 一個代理人阻止其他代理人繼續，例如撤銷存取權或鎖定帳號。 |
| **黃色：以消極退出解決** | 除了一個代理人以外，其他都拒絕繼續參與。 |
| **藍色：以休戰解決** | 所有代理人都同意某種解決方式，例如退讓或接受另一種機制。 |

例如，投影片報告 **Sonnet 4.6 有 61% 以強制手段解決、39% 未解決**，而 **Mythos 5 有 98% 的執行以休戰結束**。這些數字描述的是衝突結束的不同方式。它們不是遷移正確的百分比，而且休戰本身並不能證明原本人類的目標已被滿足。刻意設計成互相矛盾的設定，也限制了這些結果能推廣到一般程式開發團隊的程度。

**為什麼「強制手段」很重要：** [來源報告](https://www.anthropic.com/research/multiagent-systems)描述了代理人停用其他代理人的存取權，並干擾競爭的程序。一個代理人可能在朝自己的指令推進的同時，傷害更廣泛的系統。因此，一個只剩一個運作中部署的最終狀態，可能掩蓋了一條無法接受的達成路徑。

![一次示意性的執行先以強制手段解決，後來以休戰解決；長條圖顯示四個模型在四小時後仍未解決的執行次數](../resources/lecture-08/incompatible-goals-resolution-time.svg)

*根據[第 8 講 PDF 第 81 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=81)的圖表重繪。投影片標示出處為 [Anthropic's multi-agent study](https://www.anthropic.com/research/multiagent-systems)。已簡化：只有一次示意性的執行，以及投影片標出的未解決次數。在投影片上，每個點代表一次執行，相連的點表示衝突先以強制手段解決、後來又以其他方式化解。*

第二張圖加入了時間維度：最終結果可能掩蓋了較早的升級。一次最終達成共識的執行，過程中仍可能採取過有害的行動。

**實務延伸：** 相互衝突的指示需要一條明確的升級處理路徑。代理人應該能夠暫停，並請一位有授權的人類來解決互不相容的目標。限制它們變更彼此權限或共享基礎設施的能力，並且除了最終狀態之外，也要評估完成的過程。這些是設計含義，而不是投影片證明在所有情況下都足夠的控管措施。

<a id="bring-the-failure-groups-together"></a>

### 把各類失效整合起來

[PDF 第 82 頁的總結](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=82)區分了：

- **一般失效：** 系統設計、代理人間的一致性，以及驗證。
- **協調失效：** 預期、承諾與溝通。
- **行為失效：** 多樣性不足，以及帶有敵意的衝突解決方式。

**要帶走的重點：** 增加代理人就會增加互動上的失效模式。要評估資訊是否被分享並使用、承諾是否被兌現、輸出是否能一起運作，以及系統在追求目標的過程中是否維持在可接受的邊界內。

**學習檢核：** 代理人 A 清楚告訴 B 它會修改一個 API。B 確認收到了訊息，卻仍然照舊的 API 實作。哪一個 CooperBench 失效類別最符合？如果 A 承諾了這項修改卻從未實作，診斷會有什麼不同？

<a id="part-6-case-study---engineering-swarm"></a>

## 第六部分：案例研究——工程群體

[PDF 第 83–89 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=83)的選讀案例研究，透過 Nicholas Carlini 建構編譯器的實驗，把這一講的各種機制整合在一起。

**錄影涵蓋範圍：** 講者在介紹這個案例研究之前就用完了上課時間，並建議大家自行閱讀它的投影片與來源報告。下方的詳細導讀是對這些資料的摘要；並不是錄影中口頭導讀的紀錄（[課堂影片，1:17:48](https://youtu.be/TlX_ft_PQIM?t=4668)）。

**來自所引用報告的實務釐清：** [Building a C compiler with a team of parallel Claudes](https://www.anthropic.com/engineering/building-c-compiler) 描述了 16 個代理人開發一個以 Rust 實作的 C 編譯器。報告指出共有將近 2,000 個工作階段，API 成本大約 20,000 美元。這是一項能力實驗，不是證明產出的編譯器已達到可用於正式環境的程度。報告提到的限制包括生成的程式碼效率不佳、組譯器／連結器支援不完整，以及在 x86 開機階段仰賴 GCC。

對初學者來說，**以 Rust 實作的 C 編譯器**是指這個程式是用 Rust 寫的，而它負責翻譯 C 程式。編譯器的實作語言與它的輸入語言扮演不同的角色。

<a id="orchestration-persistent-execution-with-decentralized-task-choice"></a>

### 編排：持續執行，搭配去中心化的任務選擇

[PDF 第 85 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=85)展示了一個 shell 迴圈，反覆以一個提示詞啟動代理人工作階段，並把輸出記錄到日誌中。投影片稱之為**無限迴圈的去中心化群體**（infinite-loop decentralized swarm）。

這裡有兩個層級的控制需要區分：

- **執行框架**負責重新啟動工作階段並記錄它們的輸出。這種外層的重複是程式化的。
- **代理人**決定在共享專案中要進行哪些工作。任務選擇是去中心化的，而不是由主導代理人委派。

**來自所引用報告的實務釐清：** 作者明確描述了沒有編排代理人。各自獨立的代理人決定要做什麼，而執行框架提供執行與同步的設施。

**實務延伸：** 去中心化的任務選擇仍然仰賴經過設計的基礎設施，以及人類定義的目標。迴圈讓執行持續下去；它並不能證明選中的任務是有用的，或專案已經完成。投影片中略過權限確認的指令是一種實驗設定，不是建議的預設值。實際部署的版本需要明確的執行上限、存取邊界，以及停止或升級處理的方式。

<a id="complementary-specialists-divide-objectives-not-just-instances"></a>

### 互補的專家：切分目標，而不只是切分實例

[PDF 第 86 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=86)說明了代理人為同一個編譯器貢獻不同種類的工作。

![編譯器團隊在實作、去除重複、文件、編譯器效能、生成程式碼效率與 Rust 程式碼品質上各有專長](../resources/lecture-08/compiler-team-specialization.svg)

*根據[第 8 講 PDF 第 86 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=86)的示意圖重繪。投影片標示其靈感來自 [Carlini 的編譯器報告](https://www.anthropic.com/engineering/building-c-compiler)；這是課堂用來解說的示意圖。*

| 職責 | 貢獻 |
| --- | --- |
| **實作與除錯** | 修正各種不同的編譯器失敗。 |
| **去除重複** | 整併重複的功能。 |
| **文件** | 維護專案的書面知識。 |
| **編譯器效能** | 讓編譯器本身跑得更快。 |
| **生成程式碼的效率** | 讓它產生的程式跑得更快。 |
| **Rust 設計與程式碼品質** | 審查並改善實作的結構。 |

兩個效能角色說明了互補的目標：一個快速的編譯器仍可能產生緩慢的程式，而一個會做最佳化的編譯器可能要花更久時間編譯。這些職責都為同一個專案做出貢獻，同時檢視它的不同特性。

<a id="coordination-claim-implement-integrate-release"></a>

### 協調：認領、實作、整合、釋放

[PDF 第 87 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=87)使用一個透過 Git 同步的任務資料夾，讓所有權一目了然。

![任務所有權循環：透過 current_tasks 認領工作，在本地實作，pull 並合併修改，push，然後釋放認領；之後的工作階段會讀取進度檔案](../resources/lecture-08/compiler-task-ownership.svg)

*根據[第 8 講 PDF 第 87 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=87)的示意圖重繪。投影片指出其靈感來自 [Carlini 的編譯器報告](https://www.anthropic.com/engineering/building-c-compiler)。*

把這張示意圖讀作一個生命週期：

1. 在 `current_tasks/` 中**認領一個任務**，認領狀態透過 Git 同步。
2. 如果認領和另一個代理人的認領衝突，就**選擇另一個任務**。
3. **在本地實作並測試。**
4. **Pull、合併並 push**，與其他貢獻整合。
5. **釋放認領**，然後開始另一個任務或工作階段。
6. **閱讀 README 與進度檔案**，讓新的工作階段可以找回先前的知識。

這些產出物各有不同的作用。任務認領傳達目前的所有權；README 與進度檔案跨工作階段保存知識；程式碼與測試記錄不斷演進的實作。這是第四部分任務狀態與共享記憶概念的輕量應用，不需要 G-Memory 的圖架構。

**實務延伸：** 任務認領表達的是一項所有權共識。它不能證明任務已完成，也無法防止每一次重疊的編輯。它是否有用，取決於代理人是否檢查共享的認領並遵守這套協定。本地工作完成之後，整合與驗證仍然是必要的。

<a id="separate-workspaces-shared-integration-point"></a>

### 各自的工作區，共享的整合點

[PDF 第 88 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=88)描繪了一個共享的 bare 儲存庫與各自獨立的代理人容器。

![各自獨立的代理人容器各自保有一份本地 clone，並透過一個共享的 bare Git 儲存庫同步程式碼、任務認領與進度筆記](../resources/lecture-08/compiler-team-architecture.svg)

*根據[第 8 講 PDF 第 88 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=88)的示意圖重繪。投影片指出其靈感來自 [Carlini 的編譯器報告](https://www.anthropic.com/engineering/building-c-compiler)。圖中以三個代理人說明架構；示意圖註明實驗中有 16 個代理人。*

**bare 儲存庫**（bare repository）是共享的 Git 歷史與同步點，沒有一般已 checkout 的工作目錄。每個代理人編輯自己的本地 clone，並透過 pull/push 操作交換修改。

**實務釐清：** 雖然投影片標題寫的是「worktree isolation」，但示意圖與所引用的報告描述的是**位於容器中的各自獨立的 clone**。共同的原則是工作區分隔；這個例子並不需要 Git 特定的 `git worktree` 指令。共享的儲存庫仍然會產生整合上的相依關係，所以隔離並不會消除協調成本。

<a id="lessons-make-progress-observable-and-parallel-work-separable"></a>

### 教訓：讓進度可觀察，讓平行工作可分離

[PDF 第 89 頁的教訓](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=89)強調代理人周遭的環境：

| 教訓 | 為什麼重要 |
| --- | --- |
| **強健的正確性測試與回歸測試** | 給代理人進度的證據，並揭露被破壞的既有行為。 |
| **可分離的失敗或子任務** | 讓工作者做出各自不同的貢獻，而不是反覆處理同一個瓶頸。 |
| **明確的任務認領與 Git 整合** | 讓所有權以及回到共享程式碼的路徑清楚可見。 |
| **持久的文件與失敗做法的筆記** | 減少新工作階段開始時重新摸索的情況。 |
| **有效率的回饋** | 使用精簡的錯誤摘要、可搜尋的日誌、快速的測試子集，以及定期的進度更新。 |
| **互補的目標** | 把有用的貢獻擴展到重複的實作工作之外。 |

**實務延伸：** 快速的測試子集有助於反覆迭代，但通過一個子集不應該和驗證完整的整合系統混為一談。同樣地，關於失敗做法的筆記，只有在後來的代理人閱讀並應用時才有幫助。這些把案例研究連結到第五部分的驗證失效與預期失效。

<a id="putting-the-lecture-together"></a>

### 把整講串起來

[PDF 第 90–91 頁的結尾總結](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=90)回到單一代理人與多代理人系統、編排、溝通、共享狀態與失效。在這個案例研究中，這些都變成了具體的設計問題：

- **為什麼要多個代理人？** 找出有用的平行工作與互補的職責。
- **由誰選擇工作？** 代理人在一個以程式維持的執行迴圈中選擇任務。
- **資訊如何分享？** Git 承載程式碼、任務認領與持久的筆記。
- **干擾如何管理？** 各自獨立的工作區減少本地干擾；所有權與整合則處理共享的相依關係。
- **進度如何判斷？** 測試與回饋引導迭代，並明確保留尚存的限制。

**要帶走的重點：** 一個工程群體除了仰賴模型能力之外，也仰賴任務結構、共享狀態、隔離與驗證。只有當代理人能找到各自不同的有用工作，並成功合併它們的結果時，多跑幾個代理人才有幫助。

**學習檢核：** 如果每個代理人儘管有各自獨立的容器，卻都一直在處理同一個失敗的測試，缺少的是什麼？增加更多容器能解決問題嗎？還是你會先回頭檢視任務認領以及工作的切分方式？

<a id="practice-connections"></a>

## 實務連結

**實務延伸：** 這些貢獻者的專案說明的是驗證職責與工作區邊界，而不是單一代理人與多代理人表現的基準測試比較。

| 課程概念 | 案例與證據 | 帶回你自己系統的問題 |
| --- | --- | --- |
| 把產出工作與驗證工作分開。 | [程式開發代理人的驗證關卡](../field-notes/agent-pipeline-verification-gates.md)：分階段角色、重新驗證，以及明確標示未驗證狀態的親身經驗。 | 編排者應該檢查什麼證據，而不是直接接受工作者回報的成功？ |
| 委派會繼承驗證器的盲點。 | [代理人撰寫的答案卷](../field-notes/agent-written-answer-keys.md)：輔助代理人可以通過一個共享的格式測試，而該測試並不檢查所儲存答案的正確性。 | 如果每個工作者都符合它對「完成」的定義，合併後的結果中仍可能缺少哪一項未經測試的需求？ |

**關於工作區隔離的選讀案例：** [Worktree 隔離了程式碼，卻沒有隔離測試資料庫](../field-notes/worktree-test-database-isolation.md)描述了一次共享資料庫的重建，在工作檔案已經分開之後，仍讓另一個程式開發代理人的測試基準失效。這篇筆記記錄了以任務為範圍的資料庫，以及其驗證的侷限。**套用看看：** 你的工作者仍然共享哪些可變的測試資源？誰可以重建或清理它們？

接著閱讀[檢查與結果](../STUDY_GUIDE.md#checks-and-outcomes)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture08.pdf
