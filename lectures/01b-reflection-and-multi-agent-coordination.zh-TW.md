<!-- translated-from: lectures/01b-reflection-and-multi-agent-coordination.md @ 3dc075555901e5e0affda655e09a7f959b226924 -->
<a id="reflection-and-multi-agent-coordination"></a>

# 反思與多代理人協調

**課程連結：** [第 1 講，投影片第 39-43 頁][lecture-slides]；[第 1 講：ReAct 與思維鏈的比較](01-introduction-to-agentic-systems.md#react-compared-with-chain-of-thought)。

下文的投影片頁碼使用 PDF 頁碼。

**閱讀時間：** 約 10 分鐘。

<a id="in-brief"></a>

## 重點摘要

在 ReAct 與自我一致性（self-consistency，投影片第 35-38 頁）之後，課程又展示了三種改善代理人（agent）決策的方法。**Reflexion** 讓代理人透過寫下哪裡出錯，在多次嘗試之間學習。**多代理人辯論**（multi-agent debate）讓多個模型實例互相檢查彼此的推理（reasoning）。**編排者**（orchestrator）規劃一項任務，並把每個步驟交給一個專門的代理人。後兩者是課程中第一批以 LLM 為基礎的代理人互相合作的例子。

每一節都會先走過投影片的例子，再補充原始論文中的細節，並依照[課堂導讀指南](README.md)標記為**實務延伸**。

<a id="reflexion-learn-from-failed-attempts"></a>

## Reflexion：從失敗的嘗試中學習

[投影片第 39 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=39)把 Reflexion 代理人描述為會「以語言反思任務回饋訊號，並維護自己的反思文字以促成更好的決策」的代理人（"verbally reflect on task feedback signals, then maintain their own reflective text to induce better decision-making"）。圖中有三個語言模型角色與兩種記憶（memory）：

| 部分 | 職責 |
| --- | --- |
| Actor（行動者） | 在環境中行動。投影片第 40 頁的結果使用 ReAct 代理人作為行動者。 |
| Evaluator（評估者） | 評判這次嘗試並產生內部回饋，例如來自規則或 LM 啟發式，或來自自行產生的單元測試。 |
| Self-reflection（自我反思） | 利用評估者的內部回饋，以及來自環境的外部回饋（觀察或獎勵），寫下一段簡短的失敗說明，以及下次要怎麼做。 |
| Trajectory（軌跡，短期記憶） | 目前這次嘗試的步驟。 |
| Experience（經驗，長期記憶） | 為之後的嘗試保留的反思。 |

投影片的兩個例子依循同樣的五個步驟：任務、軌跡、評估、反思、下一條軌跡。

| 步驟 | 決策 | 程式設計 |
| --- | --- | --- |
| 任務 | 清洗一個平底鍋，並把它放在流理台上。 | 判斷兩串括號能否接成一串有效的字串。 |
| 軌跡 | 從爐口 1 拿「pan 1」；什麼都沒發生。 | 寫出一個只比較 `(` 與 `)` 數量的函式。 |
| 評估 | 規則或 LM 啟發式標記出幻覺。 | 自行產生的單元測試失敗。 |
| 反思 | 平底鍋不在爐口 1 上。 | 只計數是不夠的；括號的順序很重要。 |
| 下一條軌跡 | 從爐口 2 拿起平底鍋，成功。 | 若 `check(S1) or check(S2)` 則回傳 `'Yes'`，可讀作檢查兩種串接順序。 |

[投影片第 40 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=40)總結了目標：把「冗長、失敗的軌跡，提煉成未來可作為『自我提示』的相關經驗」（"long, failed trajectories into relevant experiences that can be used as 'self-hints' in the future"）。它的兩張圖表來自 ALFWorld，一組以文字進行的家務任務：

- **各次試驗的成功率。** 單獨使用 ReAct 時，成功率從約 0.63 上升，並在 0.75 附近持平。加上 Reflexion 後，由啟發式決定何時反思時，成功率持續上升到約 0.97；由 GPT 決定時約為 0.94。
- **失敗原因。** 兩組執行一開始都有約 0.32 的環境因幻覺而失敗。加上 Reflexion 後，這個比例降到接近 0.03；單獨使用 ReAct 則在第 6 次試驗時降到約 0.21，之後就不再改善。加上 Reflexion 後，因低效率規劃而失敗的比例在第 4 次試驗時降到零。

<a id="practical-extension-details-from-the-reflexion-paper"></a>

### 實務延伸：Reflexion 論文中的細節

論文是 [Shinn et al., 2023](https://arxiv.org/abs/2303.11366)。它說明了投影片上各標籤的意思：

- **「Heuristic」指的是什麼。** 如果代理人重複同一個行動並收到同樣的回應超過三次，或在一個環境中採取了超過 30 個行動，它就會進行反思。
- **只用 ReAct 的基準線做了什麼。** 它同樣會重設環境並再試一次，但跳過反思步驟。因此兩條曲線的唯一差別，就在於代理人是否寫下並重新使用反思。論文回報，基準線在第 6 到第 7 次試驗之間停止改善，而 Reflexion 解決了 134 個任務中的 130 個。
- **典型的幻覺。** 代理人以為自己拿著一個其實沒有的物品，接著基於這個錯誤信念採取一長串行動，卻無法追溯出錯誤所在。
- **記憶是有界的。** 為了符合模型的上下文限制，論文通常保留一到三則反思；ALFWorld 的執行保留最後三則。

<a id="practical-extension-within-versus-across-attempts"></a>

### 實務延伸：在嘗試之內與跨嘗試

Reflexion 是課程這一部分中，第一個能**跨嘗試**改進的方法。ReAct 利用新的觀察（observation）在單次嘗試之內修正；Reflexion 則把一則書面教訓帶進下一次嘗試。沒有任何東西被重新訓練：教訓只是放進下一次提示詞（prompt）中的文字。下圖是一種詮釋，而非投影片的重現。

**ReAct** 在單次嘗試內修正；**Reflexion** 把教訓帶到下一次嘗試。

![ReAct 在單次嘗試中於思考、行動、觀察之間循環。Reflexion 執行一次嘗試，失敗時由自我反思把一則教訓寫進一份有界的清單，供下一次嘗試讀取。](../resources/react-vs-reflexion.svg)

<a id="multi-agent-debate-check-each-others-reasoning"></a>

## 多代理人辯論：互相檢查推理

[投影片第 41 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=41)與[第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=42)展示兩個代理人解同一道文字題：175 顆鑽石，紅寶石比鑽石少 35 顆，祖母綠是紅寶石的兩倍。正確的總數是 175 + 140 + 280 = 595。每一輪之後，每個代理人都會收到其他代理人的解答，並被要求給出更新後的回應。

| 回合 | 代理人 1 | 代理人 2 |
| --- | --- | --- |
| 1 | 把祖母綠寫成 2(x − 35)，回答 225。 | 算出 140 顆紅寶石與 280 顆祖母綠；回答 595。 |
| 2 | 把紅寶石更正為 140，但仍把祖母綠算成 2 × 140 − 35 = 245；回答 560。 | 維持 595。 |
| 3 | 同意 595。 | 同意 595。 |

第 2 回合值得仔細讀。代理人 1 正確指出了 225 這個答案背後的缺陷：把祖母綠當成紅寶石的兩倍減 35。225 是它自己第 1 回合的答案，但它把它說成是另一個代理人的。接著，它在自己的計算中又套用了同樣有缺陷的假設。修正是在兩個回合中逐步到來的，而不是一次完成。

<a id="practical-extension-details-from-the-debate-paper"></a>

### 實務延伸：辯論論文中的細節

論文是 [Du et al., 2023](https://arxiv.org/abs/2305.14325)。投影片的例子展示了兩個代理人、三個回合，但論文大多數的實驗使用三個以 ChatGPT 為基礎的代理人與兩輪辯論。它的表 1 把辯論與較簡單的替代方案做比較；下面的數值是平均值，論文也回報了標準差：

| 方法 | 算術 | 小學數學 |
| --- | --- | --- |
| 單一代理人 | 67.0% | 77.0% |
| 單一代理人加上反思 | 72.1% | 75.0% |
| 多個代理人，多數決 | 69.0% | 81.0% |
| 多個代理人，辯論 | 81.8% | 85.0% |

「單一代理人加上反思」這一列是辯論論文自己的基準線，它同時引用了 Reflexion 與 [Self-Refine](https://arxiv.org/abs/2303.17651)。一個代理人在同一次嘗試中批評並修改自己的答案；它沒有跨嘗試保存的反思，所以這張表並不是 Reflexion 與辯論的直接比較。

多數決這一列接近[自我一致性（投影片第 38 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=38)：多個答案，沒有交換推理。辯論的不同之處在於，每個代理人在再次回答前，都會閱讀並批評其他代理人的推理。論文也回報了每個代理人一開始都答錯、辯論卻仍然得出正確答案的案例。

論文列出三項限制：

- 辯論成本較高：多個代理人、多個回合。
- 在冗長的辯論中，模型傾向於聚焦在最近的回應上。
- 辯論通常會收斂，但共同的答案不一定正確，模型也可能很有信心地肯定一個錯誤的答案。

<a id="coordinating-with-an-orchestrator"></a>

## 用編排者進行協調

[投影片第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=43)展示了另一種安排。不是由同儕回答同一個問題，而是由一組專門的代理人分工完成一項任務。任務是：一張附加的圖片中包含一個 Python 腳本；用一串字串執行它，循著得到的 URL 找到 C++ 原始碼，編譯並執行該程式碼，然後回傳第三個與第五個整數的和。

編排者「建立一份動態、針對任務的計畫」（"creates a dynamic/task-specific plan"），並委派了六個步驟：

| 步驟 | 代理人 | 工作 |
| --- | --- | --- |
| 1 | FileSurfer | 讀取圖片並取出 Python 程式碼。 |
| 2 | Coder | 分析 Python 程式碼。 |
| 3 | ComputerTerminal | 執行它，得到一個 C++ Quicksort 範例的 URL。 |
| 4 | WebSurfer | 開啟該 URL，取出 C++ 程式碼。 |
| 5 | Coder | 分析 C++ 程式碼。 |
| 6 | ComputerTerminal | 執行它；輸出為 `5 8 12 21 35 99`，所以總和是 12 + 35 = 47。 |

<a id="practical-extension-two-ways-to-arrange-agents"></a>

### 實務延伸：安排代理人的兩種方式

沒有任何單一代理人具備這項任務需要的所有能力。步驟的順序並沒有寫死在程式碼中；編排者在讀完任務後才選擇。依照[工作流程與代理人](../concepts/workflows-vs-agents.md)以及[投影片第 56 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=56)的說法（代理人指的是由 LLM 決定步驟），這種協調本身就具有代理人的性質。

辯論與編排者以不同方式安排代理人。下圖是對投影片第 41-43 頁的詮釋；「追蹤進度」來自 Magentic-One 論文，而非投影片。

**辯論：** 同儕回答同一個問題，並在閱讀彼此的答案後修正。**編排者：** 專家各自完成一項任務的一部分，並回報結果。

![兩種安排。辯論：兩個代理人拿到同一個問題，閱讀彼此的答案、修正，並收斂到共同的答案。編排者：一個編排者負責規劃、分派步驟並追蹤進度，與 FileSurfer、WebSurfer、Coder 和 ComputerTerminal 交換步驟與結果。](../resources/debate-vs-orchestrator.svg)

<a id="practical-extension-details-from-the-magentic-one-paper"></a>

### 實務延伸：Magentic-One 論文中的細節

投影片的來源是 Microsoft 的 Magentic-One（[Fourney et al., 2024](https://arxiv.org/abs/2411.04468)），投影片中的任務來自 GAIA 基準測試（benchmark）。論文描述編排者執行兩個迴圈：

- **外迴圈**維護一份*任務帳本*（task ledger）：已知事實、猜測與計畫。
- **內迴圈**維護一份*進度帳本*（progress ledger）：目前的進度，以及接下來該由哪個代理人行動。

當進度停滯時，編排者會執行一個反思步驟（引用了 Reflexion），然後修改計畫；它也決定任務何時完成。論文把初始計畫描述為一份「不一定會被完全遵循」（"may not be followed exactly"）的指引。它回報了在 GAIA、AssistantBench 與 WebArena 上的結果，並稱之為在統計上與當時其他最先進系統具競爭力。

<a id="practical-extension-comparing-the-methods"></a>

## 實務延伸：比較這些方法

| 方法 | 投影片 | 使用外部觀察？ | 跨嘗試改進？ | 由誰決定下一步？ |
| --- | --- | --- | --- | --- |
| 思維鏈 | 35 | 否 | 否 | 一個模型，一次完成 |
| 自我一致性 | 38 | 否 | 否 | 一個模型，取樣多次後投票 |
| ReAct | 36 | 是 | 否 | 一個模型，逐步決定 |
| Reflexion | 39-40 | 是 | 是，透過儲存的反思 | 行動者負責行動；評估者（啟發式或 LM）決定何時反思 |
| 多代理人辯論 | 41-42 | 否，只有其他代理人的答案 | 在同一個問題內，跨回合 | 每個代理人修正自己的答案 |
| 編排者 | 43 | 是，透過專門的代理人 | 否；在同一項任務內，停滯時修改計畫 | 編排者 |

有兩個問題會延續到後面的課程：

- **由誰判斷成功？** Reflexion 仰賴它的評估者，辯論仰賴代理人之間的共識；兩者都不保證正確。[第 4 講的評估段落](04-tool-use.md#part-5-evaluating-tool-use-pdf-pages-58-68)會再回到檢查代理人結果的問題。
- **協調放在哪裡？** 編排者是一個做路由決策的模型。[第 5 講的 LangGraph 段落](05-frameworks-and-orchestration.md#part-3-langgraph---state-nodes-and-edges-pdf-pages-52-77)展示了圖如何讓這些決策變得明確，以及哪些決策可以寫死在程式碼中。

<a id="check-your-understanding"></a>

## 檢查你的理解

1. 一個程式開發代理人每次重試都在同一個測試上失敗，而且每次都犯同樣的錯。Reflexion 的哪個元件能處理這個問題？它會儲存什麼？
2. 一項任務需要讀取 PDF、搜尋網路，並執行程式碼來計算結果。你會使用辯論還是編排者？為什麼？
3. 三個代理人進行辯論，最後都同意某個答案。根據辯論論文，這個共識無法告訴你什麼？

<a id="sources"></a>

## 參考來源

- [第 1 講投影片][lecture-slides]，PDF 第 39-43 頁。
- Shinn, N., Cassano, F., Berman, E., Gopinath, A., Narasimhan, K., and Yao, S., "[Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366)," arXiv:2303.11366, 2023.
- Du, Y., Li, S., Torralba, A., Tenenbaum, J. B., and Mordatch, I., "[Improving Factuality and Reasoning in Language Models through Multiagent Debate](https://arxiv.org/abs/2305.14325)," arXiv:2305.14325, 2023.
- Fourney, A., et al., "[Magentic-One: A Generalist Multi-Agent System for Solving Complex Tasks](https://arxiv.org/abs/2411.04468)," arXiv:2411.04468, 2024.

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=39
