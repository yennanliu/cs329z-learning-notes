<!-- translated-from: lectures/01-introduction-to-agentic-systems.md @ b95a34ae8d3e54a20710fda5f9be022e90649297 -->
<a id="lecture-1-introduction-to-agentic-systems"></a>

# 第 1 講：代理式系統導論

**課程資料：** [第 1 講投影片][lecture-slides] | [課堂影片](https://youtu.be/DGI4vucR71w) | [課程時程](https://cs329z.stanford.edu/)

**閱讀時間：** 約 20 分鐘。**建議先讀：** 無。從這裡開始。

<a id="in-brief"></a>

## 重點摘要

開場這一講為 CS 329Z 其餘內容畫出整體地圖。代理人（agent）系統把模型與其他元件結合，讓它能蒐集資訊、採取行動，並對接下來發生的事做出回應。這門課要問的是：如何設計這些元件、提供正確的資料，以及如何判斷做出來的系統是否可靠且安全地運作。本頁是這一講主要觀念的導讀；之後的課堂會深入探討每個主題。

<details>
<summary>本頁如何引用資料來源</summary>

投影片引用使用 PDF 頁碼，並連結到被引用的頁面。

有些重點來自講者的口頭說明，而不是投影片。這些內容會引用[課堂影片](https://youtu.be/DGI4vucR71w)並附上時間戳記連結，例如「課堂影片，52:00」。時間戳記取自影片的自動字幕，字幕以 30 秒為一行分組，因此被引用的內容會在連結時間之後 30 秒內開始。由於字幕是機器產生的，含有辨識錯誤，口頭內容以轉述方式呈現，只引用簡短且不會產生歧義的詞句。

</details>

<a id="from-agents-to-llm-agents"></a>

## 從代理人到 LLM 代理人

[歷史回顧（投影片第 19-27 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=19)從遠早於現今語言模型的時代講起。早期的定義透過代理人與環境的關係來描述代理人：它感知正在發生的事、採取行動，並接收新的資訊。強化學習讓這個互動迴圈成為核心研究對象。在 [Sutton 與 Barto 的代理人—環境迴圈（投影片第 22 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=22)中，代理人採取行動（action），環境回傳下一個狀態與一個獎勵（reward）。投影片的例子包括在 Atari 上的 DQN 以及 AlphaGo。以 LLM 為基礎的系統延伸了這個想法，用語言來詮釋觀察（observation）、選擇工具（tool），並表達中間的計畫。

[LLM 時代（投影片第 23 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=23)把 Transformer 架構與 GPT-3 的少樣本上下文學習（few-shot in-context learning）並列：模型會看到任務描述與幾個任務範例，這裡的任務是把英文翻成法文。投影片補充：「不進行任何梯度更新」（"No gradient updates are performed."）。[第 9 講](09-optimization.md#few-shot-examples-which-ones-and-in-what-order)展示了同一個少樣本範例，而[少樣本示範與自舉](../concepts/few-shot-demonstrations-and-bootstrapping.md)說明這類範例如何被挑選與產生。

[LLM 帶來的可能（投影片第 24 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=24)是推理（reasoning）與工具使用，透過思維鏈（chain-of-thought）提示、WebGPT 的網頁瀏覽，以及 MRKL 來呈現；MRKL 把語言模型連接到計算機、天氣 API 等專家模組。接著一張[時間軸（投影片第 25 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=25)標出「代理人」的興起：ReAct（2022 年 10 月）、ChatGPT（2022 年 11 月 30 日）、GPT-4（2023 年 3 月 14 日）、BabyAGI（2023 年 3 月 28 日）以及 AutoGPT（2023 年 3 月 30 日）。

最後兩張圖表投影片為這段歷史作結。[模型能力（投影片第 26 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=26)顯示主要基準測試（benchmark）上的準確率從 GPT-3 到 GPT-4 再到 GPT-5 持續上升，GPT-4 之後換了一組不同的基準測試。[代理式能力（投影片第 27 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=27)顯示 SWE-bench Verified 的準確率隨時間上升，並在 OSWorld 2.0 與 Terminal-Bench 4.0 上畫出準確率對 API 成本的關係。其中幾個基準測試會在第 13 講的[基準測試生命週期](13-evaluation-fundamentals-and-benchmark-design.md#benchmark-lifecycle-propose-adapt-saturate-replace)中再次出現，那裡描述評估如何隨能力提升而改變。[評估的不確定性與成本](../concepts/evaluation-uncertainty-and-cost.md#treat-resources-as-part-of-the-result)說明為什麼分數應該與其成本一起解讀。

這段歷史之所以有用，是因為它讓焦點維持在**互動**上。模型從一個提示詞（prompt）產生一個答案，只是故事的一部分。一旦它能搜尋、呼叫 API 或修改檔案，它的下一個決定就取決於上一個行動的結果。

**課堂延伸導讀：** [代理人的歷史](01a-history-of-agents.md)展開 1990 年以前與 1990 年代的投影片（投影片第 20-21 頁）：Contract Net Protocol、Society of Mind、Maes、Wooldridge 與 Jennings，以及 Russell 與 Norvig。

**學習檢核：** 在投影片第 24 頁的例子（思維鏈提示、WebGPT 的網頁瀏覽，以及 MRKL 的專家模組）中，哪些能讓模型的下一步取決於從模型外部回傳的結果，就像投影片第 22 頁的迴圈那樣？如果投影片第 23 頁的範例幫助模型翻譯「cheese」，那麼之後一個不含這些範例的提示詞，還會從中受益嗎？

<a id="the-agent-loop-and-its-components"></a>

## 代理人迴圈及其元件

[代理人的解剖（投影片第 29 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=29)展示一段 ReAct 軌跡（trace），其中代理人找到一個胡椒罐並把它放進抽屜。投影片把模型對應到 LLM 核心、`Think[...]` 對應到規劃與推理、「目前為止的軌跡」（"traces so far"）對應到記憶（memory）、`Act:` 對應到工具、`Obs:` 對應到環境。這五者都會在下文再次出現，並加上代理人行動。

[代理人示意圖（投影片第 30 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=30)把幾項容易混在一起的工作分開：

- **LLM 核心（模型）：** 根據收到的上下文（context）產生下一個回應或行動。
- **推理與規劃：** 幫助系統在行動前把一個選擇想清楚，或在新證據出現後決定要做什麼。
- **記憶：** 保留在後續步驟或後續任務中可能重要的資訊。這一講預告了針對經驗、知識與可重複使用技能的記憶。
- **工具：** 讓系統能檢索（retrieval）資訊、計算、執行程式碼，或與其他軟體互動。
- **代理人行動：** 工具呼叫（tool call）、互動，以及對使用者的回應。
- **環境：** 代理人觀察、並可能影響其狀態的外部系統。

以下是[投影片第 30 頁示意圖](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=30)中各項關係的簡化版：

![代理人迴圈，簡化自投影片第 30 頁：規劃與推理以及記憶供給 LLM 核心，LLM 核心使用工具對環境採取代理人行動；接著代理人觀察環境的新狀態。](../resources/agent-loop.svg)

講者強調，這種拆解方式並非唯一：不同研究者會用不同的名稱稱呼相同的部分（[課堂影片，26:30](https://youtu.be/DGI4vucR71w?t=1590)）。[相似的代理人定義（投影片第 31 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=31)把兩張示意圖並排。左邊那張來自 [Lilian Weng 的〈LLM Powered Autonomous Agents〉](https://lilianweng.github.io/posts/2023-06-23-agent/)，講者形容那是一位 OpenAI 研究員在 2023 年寫的部落格文章，圍繞著工具、記憶、規劃與行動來架構（[課堂影片，27:00](https://youtu.be/DGI4vucR71w?t=1620)）。右邊那張標示為「Cognitive Language Agents (Sumers and Yao, 2024)」，有類似的組成：記憶、從記憶讀取的檢索、寫入記憶的學習，以及推理。講者的結論是，儘管用語不同，兩者指向的是同一種架構：一個在環境中以迴圈方式推理、記憶、使用工具並採取行動的 LLM（[課堂影片，27:30](https://youtu.be/DGI4vucR71w?t=1650)）。[第 7 講](07-agent-memory-architectures.md#a-map-of-the-agents-memories)介紹了 CoALA（Cognitive Architectures for Language Agents，Sumers 等人，2024），它看起來就是右邊那張示意圖背後的框架，第 7 講用它來定位代理人中不同的記憶角色。

這個迴圈是**觀察 -> 決定 -> 行動 -> 再次觀察**。在 [ReAct 範例（投影片第 36 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=36)中，一筆搜尋結果改變了系統接下來要找的東西。這說明了為什麼工具呼叫不只是最終答案的附加物：它的結果可以修正一個假設，並讓調查轉向。對任何設計來說，一個有用的問題是：模型會收到哪些觀察，以及它被允許採取哪些行動來回應。

在這個迴圈中，**推理與規劃**是什麼意思？[投影片第 33 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=33)區分了三種觀點：

| 觀點 | 推理與規劃的意義 |
| --- | --- |
| 人類 | 演繹、類比與規劃等心智過程。 |
| LLM | 模仿某些人類心智過程的中間產出，例如在給出答案前先把問題想過一遍。 |
| 代理人 | 更新代理人自身狀態的內部行動，幫助它決定下一步要做什麼。 |

這裡的**狀態**指的是代理人在步驟之間帶著走的東西，例如蒐集到的資訊、目前的計畫，以及待辦的任務。可以把回答提示詞的 LLM 想成一位提出步驟建議的**顧問**，而圍繞它建構的代理人則是一位**專案執行者**，它還會採取行動、追蹤進度，並根據回饋做調整。

**與實務的連結：** 在一次工作上的程式開發過程中，GitHub Copilot 在一台 Linux 虛擬機上搜尋與任務相關的字串。它先執行 `rg`，收到「command not found」，接著改用 `grep` 繼續搜尋。這次失敗的呼叫揭露了 `rg` 無法使用，而這個觀察改變了下一個行動。原本的提示詞並沒有說明安裝了哪些指令；是環境提供了這項資訊。這說明了「行動—觀察—行動」的迴圈，以及下文的 ReAct 比較。這個例子來自實務，而不是來自課堂。

**學習檢核：** 假設一個在找胡椒罐的代理人走到 cabinet 1，看到一個花瓶，之後又回到 cabinet 1。如果那個觀察到那時已經從軌跡中掉出，那麼投影片第 29 頁的對應中，是哪個元件失效了？如果那個觀察仍在軌跡中，代理人卻還是回去了，你會改為檢查哪些元件？

<a id="react-compared-with-chain-of-thought"></a>

### ReAct 與思維鏈的比較

這一講把[只推理不行動（投影片第 35 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=35)與 [ReAct（Reason + Act，投影片第 36 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=36)做對比：

| 方法 | 如何得出答案 | 主要限制或好處 |
| --- | --- | --- |
| 思維鏈（CoT） | 在回答前產生中間推理，使用的是上下文中已有的資訊。 | 一條看似合理的推理路徑，仍可能建立在錯誤的事實上。 |
| ReAct | 交替進行推理、工具行動與觀察；後面的步驟可以使用新檢索到的證據。 | 能檢查並修正假設，不過它的答案仍取決於搜尋與詮釋的品質。 |

![思維鏈根據一般知識，以未經驗證的猜測回答「What's the weather in Kuala Lumpur right now?」，而 ReAct 呼叫天氣工具、觀察最新的報告，並據此回答。](../resources/concepts-visualization/cot-vs-reAct.gif)

*示意圖，並非出自投影片：一個關於當前狀況的問題，只有工具呼叫才能回答。*

在投影片的 Apple Remote 問題中，只靠推理會得出錯誤的答案。ReAct 軌跡搜尋這個遙控器原本控制的軟體，順著一筆搜尋結果找到正確的條目，並回答**鍵盤功能鍵**（keyboard function keys）。[比較投影片（投影片第 37 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=37)指出，幻覺是 CoT 的嚴重問題，而 ReAct 可以幫助減輕它。下一張投影片介紹**自我一致性**（self-consistency）：取樣（sampling）多條 CoT 推理路徑，再彙整它們的最終答案。這可以改善答案，但不會加入讓 ReAct 與眾不同的外部觀察。

[何時決定下一個行動](../concepts/when-to-decide-the-next-action.md)比較了 ReAct 的排程（每次觀察後都做一次新決定）與先規劃好數個行動再執行的做法，後者就是第 6 講的 ReWOO 與 LLMCompiler 所採用的方式。

<a id="scripted-illustration-no-llm-call"></a>

#### 腳本化示意，不呼叫 LLM

下面的軌跡使用與 Apple Remote 範例相同的流程，但問題是為這份筆記撰寫的。段落與選擇都是 [examples/react-trace](../examples/react-trace/README.md) 中的固定規則。過程中不呼叫任何語言模型。投影片本身的答案仍是**鍵盤功能鍵**。

問題是：Northwind 桌上型遙控器上的綠色按鈕有什麼功能？初始信念是 `volume`。

| | 思維鏈 | ReAct |
| --- | --- | --- |
| 使用的資訊 | 手上已有的信念。列出了兩個段落，但沒有開啟。 | 每筆搜尋結果都可以決定下一個查詢。 |
| 軌跡 | 不搜尋。 | 搜尋 1 看到「The Northwind desk remote was originally made for the Northwind keyboard.」。搜尋 2 查詢 `Northwind keyboard`，看到「On the Northwind keyboard, the green button sends F14.」 |
| 答案 | `volume` | `F14` |

`keyboard` 並不在問題中。它是從第一個觀察進入第二個查詢的。這就是投影片第 36 頁的那一步，用這些段落寫出來。

![不搜尋時回答 volume。第一次搜尋說遙控器是為某款鍵盤製作的。第二次搜尋回答 F14。腳本化示意，不呼叫 LLM。](../examples/react-trace/images/two-hop.png)

[投影片第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=37)呈現 ReAct 與思維鏈的結果，以及包含幻覺在內的錯誤分析。亮度比較是這個腳本化範例的延伸，並不是那張投影片的主張：對於句子「The Northwind desk remote adjusts brightness」，一條規則回答 `brightness`，另一條較嚴格、要等到綠色按鈕被明確提及的規則則回答 `insufficient evidence`。[示意頁面](../examples/react-trace/README.md)記錄了全部七次執行，包括這一組。

**課堂延伸導讀：** [反思與多代理人協調](01b-reflection-and-multi-agent-coordination.md)涵蓋投影片第 39-43 頁：Reflexion，它透過書寫的反思（reflection）在多次嘗試之間學習；多代理人（multi-agent）辯論；以及一個把步驟委派給專門代理人的編排者（orchestrator）。它補充了原始論文中的細節。

**學習檢核：** 在投影片第 36 頁的軌跡中，代理人在執行第一次搜尋之前，能夠寫出哪些搜尋查詢？另外，五條取樣的思維鏈路徑都給出投影片第 35 頁的答案「iPhone, iPad, iPod Touch」。它們的一致是否證明這個答案正確？ReAct 能提供哪些更多的取樣無法提供的東西？

<a id="agent-memory"></a>

## 代理人記憶

[記憶相關投影片（第 45-49 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=45)從一個實際限制講起：代理人無法把過去的每個事件都保留在上下文視窗（context window）中，而且即使上下文非常大，也可能讓相關事件難以被找到或使用。因此記憶既需要一種**儲存**資訊的方式，也需要一種在有用時**檢索**資訊的方式。

這一講[依記憶的內容加以分類（投影片第 46 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=46)：

| 類型 | 儲存的內容 | 投影片範例呈現的內容 |
| --- | --- | --- |
| [情節記憶（投影片第 47 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=47) | 經驗與事件 | 一個生成式代理人帶有時間戳記的事件記憶流；記憶依照一個結合近期性、重要性與相關性的分數被檢索。 |
| [語意記憶（投影片第 48 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=48) | 從事件提煉出的知識 | 根據觀察寫出的反思，逐步累積成更高層次的結論。 |
| [程序記憶（投影片第 49 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=49) | 可重複使用的技能 | Voyager 的程式碼技能庫：經過驗證的程式會被加入成為新技能，並在新任務中檢索相關技能。 |

[代理人記憶的類型與表示方式](../concepts/agent-memory-types-and-representations.md)加入第 7 講的第四種類型——工作記憶，並把記憶保存了什麼、如何儲存，以及如何傳達給模型這幾件事分開來談。

在回答一位學生關於記憶設計的問題時，講者比較了每種類型對設計者的要求有多少（[課堂影片，51:30](https://youtu.be/DGI4vucR71w?t=3090)）。情節記憶屬於啟發式的那一端：代理人不必決定要記住什麼，而是全部都記住。語意記憶可能需要一個獨立的模組，只保留重要資訊而非全部，設計者可以提供示範，說明什麼算是重要，以及應該用什麼格式儲存。

接著她舉了一個不在投影片上的例子（[課堂影片，52:00](https://youtu.be/DGI4vucR71w?t=3120)）。那年稍早，有人用 OpenClaw 管理電子郵件，而對其中一位使用者來說，它開始刪除郵件。即使使用者要求它停止，它仍繼續進行，儘管使用者在一開始就要求在執行這類行動前先徵詢自己。她的診斷是上下文與記憶壓縮階段的失效（[課堂影片，52:30](https://youtu.be/DGI4vucR71w?t=3150)）：為了有效率地儲存記憶，模型保留了它判斷為重要的內容，而「confirm before you do action」沒有被判斷為重要（[課堂影片，53:00](https://youtu.be/DGI4vucR71w?t=3180)）。她的結論是，一個關鍵的設計問題在於如何確保記憶是忠實的。

**實務延伸：** 講者沒有說明出處。貢獻者認為這就是 [Business Insider 報導的事件（2026 年 2 月）](https://www.businessinsider.com/meta-ai-alignment-director-openclaw-email-deletion-2026-2)；本筆記中沒有任何細節取自那篇報導。凡是代理人壓縮自身歷史的地方，都會出現同樣的風險：詞彙表的 [Compaction](../GLOSSARY.md#compaction) 條目指出，壓縮（compaction）仰賴摘要保留後續決策所需的事實與限制；第 2 講警告[丟掉一項關鍵需求可能改變代理人的行為](02-llms-for-builders.md#context-engineering-choosing-what-the-model-sees)；第 6 講則比較了[壓縮與其他上下文管理模式](06-agent-design-patterns-and-scaffolds.md#five-compatible-patterns)。

**學習檢核：** 一個程式開發代理人在每次測試執行後附加一筆帶時間戳記的紀錄，從幾次失敗中得出「測試需要一個正在執行的資料庫」的結論，並儲存一個在測試前啟動資料庫的腳本。每一項分別屬於哪種記憶類型？如果代理人改用程式碼中的固定規則來挑選那個腳本，而不是透過檢索步驟，哪個設計選擇改變了，哪個沒有改變？

<a id="tool-use"></a>

## 工具使用

這一講以 [Toolformer（投影片第 51 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=51)說明工具使用牽涉到好幾個決定：呼叫**哪個** API、**何時**呼叫、提供**什麼參數**，以及**如何**整合結果。它的例子包括計算機、搜尋、翻譯與問答。[Gorilla（投影片第 52 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=52)把這個圖像延伸到大型 API 集合；投影片展示了 API 呼叫的訓練與 API 資訊的檢索，並附上準確率與幻覺的比較。能取用某個工具只是開始：正確地選擇並使用它，也是代理人任務的一部分。

[學習與選擇工具](../concepts/learning-and-selecting-tools.md)沿著 Toolformer 與 Gorilla 進入第 4 講：模型如何學會何時呼叫工具，以及檢索如何幫助它從大型目錄中做選擇。

**學習檢核：** 一個代理人必須回報 1,400 名參與者中有 400 人通過時的通過百分比。一次執行沒有呼叫工具就直接猜測，一次把問題送進搜尋引擎，一次以 `1400 / 400` 呼叫計算機，還有一次以 `400 / 1400` 呼叫計算機、得到 `0.29`，然後寫下 0.29%。每次執行分別是 Toolformer 四個決定中的哪一個失敗了？當代理人必須像 Gorilla 那樣從大型 API 集合中做選擇時，哪一種失敗會變得更可能發生？

<a id="compound-systems-and-control"></a>

## 複合系統與控制

這一講透過[三個層次（投影片第 55 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=55)來框定代理人工程：**系統**（架構與控制）、**資料**（範例、示範與上下文），以及**評估**（evals，測試與指標）。[複合 AI 系統（投影片第 56 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=56)把 LLM 與其他元件結合。只改進模型，並不能決定這些元件應該如何協同運作。

在這一講中，系統層是架構：代理人有哪些元件、它們如何連接，涵蓋了到目前為止的所有內容。資料層是代理人從中學習或被提示的內容：訓練範例（講者預告了 [SWE-smith](11-what-data-do-agents-need.md#swe-smith-create-bugs-that-existing-tests-can-detect)）、任務示範，或提供給代理人的上下文（[課堂影片，54:30](https://youtu.be/DGI4vucR71w?t=3270)）。評估層是如何判斷代理人是否有效，其中也包括指標本身；講者警告，選錯指標可能讓一個表現不佳的代理人看起來很好，因此指標值得用心對待（[課堂影片，55:00](https://youtu.be/DGI4vucR71w?t=3300)）。這門課也依循同樣的三個層次；當代理人沒有如預期運作時，她建議除錯時先問一個好問題：問題出在系統、資料，還是評估（[課堂影片，55:30](https://youtu.be/DGI4vucR71w?t=3330)）？

一個重要的區分是[由誰選擇步驟](../concepts/workflows-vs-agents.md)。在工作流程（workflow）中，程式碼決定流程。在代理人中，模型負有更多決定下一步該做什麼的責任。同一個應用程式可以把某些選擇固定在程式碼中，而把其他選擇留給模型。這讓模型的自主程度成為一個可以檢視的設計選擇，而不是貼在整個產品上的標籤。

**課堂延伸導讀：** [工作流程與代理人範例](01c-workflow-and-agent-examples.md)逐一介紹投影片第 56 頁提到的三個系統。Agentless 與 AlphaCode 2 把步驟固定在程式碼中；SWE-agent 則讓模型選擇步驟。它補充了原始論文中的細節與結果。

接下來的投影片介紹三種擴充模型自身能力的方式：

- **RAG：** [檢索 -> 增強 -> 生成（投影片第 57 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=57)。在外部資料集合中找到相關資料，把它加入問題的上下文，再利用這些資料生成答案。
- **工具呼叫：** [選擇 -> 提供參數 -> 驗證 -> 執行（投影片第 58 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=58)。呼叫者從可用的工具結構描述（schema）中做選擇，並填入有型別的參數；呼叫在沙箱（sandbox）中執行之前會先經過檢查，其結果則回到上下文中。投影片的 `read_file` 範例讓每個步驟都很具體。
- **MCP：** [Model Context Protocol 示意圖（投影片第 59 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=59)展示了 AI 應用程式與外部資料來源或工具之間的標準化連接，資料可以雙向流動。

這些機制回答的是不同的問題：如何引入資訊、如何請求一項操作，以及應用程式如何連接外部系統。它們沒有任何一個能單獨決定整體順序是由程式碼還是模型來選擇。這一講在此先預告它們；實作細節會在之後介紹。

**學習檢核：** 一個客服助理總是先檢索顧客的訂單紀錄，再讓模型決定要回覆，還是呼叫 `refund` 工具。這些步驟分別由誰選擇？透過 MCP 連接工具，或換成更強的模型，會改變這一點嗎？如果模型在工具結構描述要求字串的地方，把訂單 ID 以數字傳入，投影片第 58 頁上的哪個步驟應該在呼叫執行前攔下它？

<a id="challenges-previewed-by-the-course"></a>

## 課程預告的挑戰

[挑戰地圖（投影片第 61 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=61)列出五個反覆出現的難題：

| 挑戰 | 要問的問題 |
| --- | --- |
| 可靠性 | 錯誤會不會在步驟之間累積？系統能否復原？ |
| 訓練 | 當獎勵稀疏、推演（rollout）又長又昂貴時，代理人要如何學習？ |
| 長時程工作 | 它如何避免相關上下文隨時間被淹沒或漂移？ |
| 安全 | 它能否在不越過應該遵守的界線的情況下完成任務？ |
| 評估 | 我們應該衡量什麼？又要如何測試？ |

**實務延伸：** 以下是說明錯誤為何會累積的示意，並不是課堂上的例子：如果一個 20 步任務中每一步成功的機率是 95%，且失敗彼此獨立，那麼整次執行成功的機率是 `0.95^20 ≈ 0.36`。實際的步驟很少彼此獨立，而且從錯誤中復原也會改變這個估計，但這個算式顯示出，即使每一步的成功率很高，大多數長時間的執行仍可能至少有一步失敗。

接著這一講把**可靠性**與**評估**可靠性這件事區分開來。可靠性包括[跨執行的一致性、對小幅擾動的穩健性，以及可預測的失效模式（投影片第 62 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=62)。一個有能力的代理人在這些面向上仍可能不可靠；[能力—可靠性儀表板（投影片第 63 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=63)讓這個落差變得清楚可見。單一次成功的執行，無法證明系統下次會有類似的表現，也無法證明它會以清楚可辨、可以復原的方式失敗。

講者介紹這些面向時，說明它們是 Princeton 的研究成果（[課堂影片，1:02:00](https://youtu.be/DGI4vucR71w?t=3720)）。投影片第 63 頁顯示的是製作投影片當時的 HAL（Holistic Agent Leaderboard）可靠性儀表板；[即時儀表板](https://hal.cs.princeton.edu/reliability/)顯示的是目前的狀態，自投影片擷取當時以來已有變化。她指著投影片，對比模型的準確率與它們的可靠性分數，兩者並沒有遵循相同的趨勢（[課堂影片，1:02:30](https://youtu.be/DGI4vucR71w?t=3750)）。她的結論是，最強大的代理人不一定是最可靠的，而且評估不只關乎表現：她把可靠性與效率和表現並列（[課堂影片，1:03:00](https://youtu.be/DGI4vucR71w?t=3780)）。效率只出現在口頭說明中，不在投影片第 63 頁上。

**實務延伸：** 這一講在此沒有引用論文。儀表板背後的論文是 Rabanser、Kapoor、Kirgis、Liu、Utpala 與 Narayanan 的 ["Towards a Science of AI Agent Reliability"](https://arxiv.org/abs/2602.16666)（arXiv:2602.16666，2026 年 2 月），提出了涵蓋一致性、穩健性、可預測性與安全性的十二項指標。這裡不摘要它的定義與結果；請直接閱讀論文，而不要從投影片第 63 頁的擷取畫面去推斷。

安全方面的例子進一步拓寬了視野。[任務完成與安全合規（投影片第 64 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=64)可能出現分歧。代理人可能在[詢問缺少的使用者偏好（投影片第 65 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=65)之前就採取行動、被[對抗性彈出視窗（投影片第 66 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=66)引開，或洩漏對[特定接收者（投影片第 67 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=67)而言不恰當的資訊。這一講也提到了[諂媚與獎勵竄改（投影片第 68 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=68)，以及[多代理人共謀（投影片第 69 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=69)。這些例子促使評估除了檢視最終結果之外，也要檢視證據、中間行動，以及是否遵守了界線。

**課堂延伸導讀：** [對抗式彈出視窗與行動驗證](01d-adversarial-popups-and-action-validation.md)為剛接觸代理人安全的讀者介紹投影片第 66 頁背後那篇論文的術語、假設、結果與限制。它用一個虛構情境來討論行動驗證、人工審查與評估概念。

**課堂延伸導讀：** [PrivacyLens](01e-privacylens.md) 涵蓋投影片第 67 頁背後的論文。它說明這篇論文如何從隱私規範建構測試案例，並比較兩種評估方式：詢問模型分享是否恰當，以及讓模型寫出最終行動。它也涵蓋了論文的結果，以及論文指出的限制。

**課堂延伸導讀：** [The Mom Test、問題框架與 LLM 的諂媚](01f-sycophancy-and-question-framing.md)探討將問題重新框定作為一種提示詞介入手段，用以應對投影片第 68 頁的諂媚挑戰，內容包括實作範例、量測到的發現，以及解讀這些發現時的限制。

**學習檢核：** 一個代理人第一次執行時完成了檔案清理。以相同請求重新執行時，它刪除了不同的檔案；換成措辭略有不同的請求時，它中途停下；還有一次執行，它失敗了卻回報成功。每個問題分別屬於投影片第 62 頁三個面向中的哪一個？如果一次被算作完成的執行，同時刪除了使用者要求保留的檔案，那屬於投影片第 61 頁的哪項挑戰？

<a id="questions-to-carry-forward"></a>

## 帶著往下走的問題

1. 對於你熟悉的某項任務，哪些步驟可以事先規定好，哪些需要模型的判斷？
2. 系統必須在步驟之間保留哪些資訊，模型才不需要重新建構已知的事實？
3. 你要如何判斷一個看起來正確的答案，是來自可靠的證據與安全的行動？

<a id="connection-to-practice"></a>

<a id="practice-connections"></a>

## 實務連結

**實務延伸：** 這些案例應用了這一講的區分；它們不是投影片中的例子或結果。

| 課程觀念 | 案例與證據 | 帶進你自己系統的問題 |
| --- | --- | --- |
| 由誰選擇下一步？ | [有界的告警調查](../field-notes/alert-investigation.md)：一手實務經驗，結合了固定的路由與數值、模型的詮釋，以及人工核准。 | 哪些決定是已知的，哪些真正需要判斷？ |
| 一個看似合理的計畫並不等於結果。 | [影片產出物驗證](../field-notes/agent-video-artifact-validation.md)：一起一手事件，核准的剪輯與儲存的時間軸及播放結果不一致。 | 在一次成功的工具呼叫之後，你會檢查什麼來確認預期的結果確實存在？ |

接著閱讀[控制與權限](../STUDY_GUIDE.md#control-and-authority)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture01.pdf
