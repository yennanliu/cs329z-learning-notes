<!-- translated-from: lectures/05-frameworks-and-orchestration.md @ 869ee002f913708b6a2566bf643aee3d8d4f9380 -->
<a id="lecture-5-frameworks-and-orchestration"></a>

# 第 5 講：框架與編排

**課程資料：** [第 5 講投影片][lecture-slides] | [上課影片](https://youtu.be/q0Q-Hy8TTps) | [課程時間表](https://cs329z.stanford.edu/)

**閱讀時間：** 約 30 分鐘。**建議先讀：** [第 1 講：代理人迴圈](01-introduction-to-agentic-systems.md#the-agent-loop-and-its-components)與[第 4 講：一次工具呼叫裡發生了什麼？](04-tool-use.md#what-happens-in-a-tool-call)。

這六個部分依序是：這堂課的問題框架、DSPy、LangGraph、開源的代理人執行框架（harness）、編排（orchestration）與遙測，以及最後的最佳實務。

<details>
<summary>本頁如何引用來源</summary>

以下的投影片連結使用 PDF 頁碼。

口頭說明與課堂問答會以時間戳記連結引用，例如「上課影片，12:43」。這些補充內容是改寫自影片的自動字幕，字幕可能有辨識錯誤。每個連結都從相關解說附近開始播放；請從那裡開始跟著討論以了解前後文。實務延伸仍另外標示。關於函式庫行為的描述，指的是課堂中示範的設定，不保證適用於每一個版本或設定。

</details>

<a id="part-1-what-does-it-mean-to-engineer-agents-pdf-pages-9-18"></a>

## 第 1 部分：建構代理人的工程是什麼意思？（PDF 第 9-18 頁）

<a id="what-is-a-framework-abstracting"></a>

### 框架抽象掉了什麼？

這堂課以一個類比開場：使用 PyTorch，而不是手寫反向傳播（[PDF 第 4-5 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=4)）。框架把反覆出現的工作打包起來，讓建構者能專注在更高層次的問題上。這種便利也會隱藏一些實作細節。這門課在這裡的目標，是理解這些抽象，並把它們連回底層的系統設計，而不是把某個框架當成代理人的定義（[PDF 第 6 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=6)）。

對初學者來說，有用的問題是：**這個框架替我處理了哪個決定或機制，哪些仍然是我的責任？** 後面的部分會針對三件事回答這個問題：撰寫模型呼叫的程式、建構代理人迴圈，以及讓長時間執行的工作保持可靠。

<a id="three-pillars-of-an-ai-system"></a>

### AI 系統的三大支柱

[三大支柱圖（PDF 第 10-12 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=10)把工程工作分成：

| 支柱 | 投影片上的例子 | 給建構者的問題 |
| --- | --- | --- |
| **資料** | 訓練範例、推演（rollouts）、示範、人類回饋 | 我們能從哪些範例或觀察中學習，並用它們來測試？ |
| **系統或模型** | 一個語言模型、複合式工作流程，或代理式系統 | 哪些元件執行任務？由誰控制它們的順序？ |
| **評估與指標** | 通過率、完全匹配、LLM 評審、成本、延遲 | 我們要如何判斷系統是否有效，代價又是多少？ |

因此，建構一個代理人不只是選擇模型或撰寫提示詞。建構者也要決定收集哪些資料、如何安排系統，以及測量哪些結果。這些支柱會互相影響：改變工作流程可能會改變哪些軌跡有用，而一個指標可能揭露流暢的最終答案所隱藏的失敗。這堂課用這個框架來為課程的其餘部分定位（[PDF 第 13 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=13)）。

<a id="where-does-control-flow-live"></a>

### 控制流程放在哪裡？

[框架版圖（PDF 第 14 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=14)依照由誰選擇下一步，把系統放在一條光譜上：

| 在投影片上的位置 | 控制主要放在哪裡 | 可以想像的例子 |
| --- | --- | --- |
| **模型** | 模型是一個較大應用程式中的一個元件。 | 應用程式的程式碼發出一次模型呼叫，並使用它的輸出。 |
| **工作流程或複合式 AI 系統** | 程式邏輯編排模型呼叫與其他元件。 | 程式碼固定了檢索、檢查與產生回應的順序。 |
| **代理人** | 在迴圈中，模型對選擇下一個行動負有更多責任。 | 觀察到工具結果後，它選擇是否要行動、以及接下來在哪裡行動。 |

這是一條關於**控制決策**的光譜，不是複雜程度的排名。一個系統可以混合固定步驟與由模型選擇的步驟。投影片把模型 API 放在左邊，DSPy 與 LangGraph 放在工作流程附近，程式開發代理人的執行框架放在右邊，作為這個版圖的例子；這些位置並不是對各框架能建構什麼的硬性限制。課程中更完整的區分，請參考[工作流程與代理人](../concepts/workflows-vs-agents.md)。

![一條控制流程的光譜：從「模型」（大型系統中的一小部分），經過「工作流程或複合式 AI 系統」（邏輯放在程式中），到「代理人」（控制流程是模型的角色）。每個位置下方列出範例框架。一條可靠性與可觀察性的色帶橫跨整條光譜。](../resources/lecture-05/control-flow-spectrum.svg)

*根據 [PDF 第 14 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=14)與 [PDF 第 15 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=15)的框架版圖重繪，以框架名稱取代投影片中的標誌。第 15 頁加上了可靠性與可觀察性的色帶。*

<a id="reliability-and-observability-are-cross-cutting"></a>

### 可靠性與可觀察性是橫跨各處的議題

[下一張版圖投影片（PDF 第 15 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=15)在整條光譜*之上*加入了可靠性與可觀察性。可靠性問的是：當步驟失敗時，工作能否繼續執行或恢復。可觀察性問的是：我們能否透過軌跡、日誌與其他紀錄檢查發生了什麼事。即使框架讓串接模型呼叫變得更容易，這些議題也不會消失。這堂課會在編排與遙測的部分再回到它們。

**課堂問答：可靠性與可觀察性是不同種類的工具嗎？** 講者說這些類別有重疊，並把這個區分當作一種有用的教學分類。他對比的是：把失敗呈現出來讓人去診斷，以及自動處理失敗讓執行可以繼續（[上課影片，8:13](https://youtu.be/q0Q-Hy8TTps?t=493)）。一個產品可以兩者都做。這裡的自動恢復處理的是執行上的失敗；不應該推論它能修正錯誤的模型判斷。

[重點回顧（PDF 第 18 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=18)把兩種觀點結合起來：框架支援控制流程光譜上的不同位置，而有些工具專注於讓這些系統可靠且可觀察。[PDF 第 17 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=17)的採用例子說明了大家對這些工具的興趣；其中的星星數與職缺數只是當時的快照，並不證明某個框架就是某個系統的正確選擇。

**要帶走的重點：** 比較框架時，要問它們協助資料—系統—評估循環中的哪一部分、它們把哪些控制決策寫進去了，以及你將如何觀察失敗並從中恢復。框架的選擇取決於系統的需求；它不能取代這些設計決策。

**學習檢核：** 假設在一個警報之後，總是由程式碼選擇下一項檢查，而由模型解釋檢查結果。大部分的控制流程放在哪裡？你會收集什麼資料來改善系統？又會測量什麼來判斷它是否改善了？

<a id="part-2-dspy---signatures-modules-and-optimizers-pdf-pages-19-51"></a>

## 第 2 部分：DSPy——簽章、模組與最佳化器（PDF 第 19-51 頁）

第 1 部分問的是控制決策放在哪裡。DSPy 讓建構者用可重複使用的組件來表達一個語言模型程式。這堂課的[三部分概覽（PDF 第 22 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=22)是一張有用的地圖：

| 組件 | 初學者的問題 | 在課堂中的角色 |
| --- | --- | --- |
| **簽章（Signature）** | 輸入什麼，應該輸出什麼？ | 為一個 LM 任務的輸入與輸出欄位命名並加以描述。 |
| **模組（Module）** | 這個任務應該怎麼執行？ | 以某種策略執行一個簽章，並可以用程式邏輯組合多次呼叫。 |
| **最佳化器（Optimizer）** | 程式要如何根據範例改進？ | 使用訓練資料與一個指標來調整提示詞，或在某些設定下調整模型權重。 |

<a id="signatures-describe-the-task"></a>

### 簽章：描述任務

最簡單的例子宣告了 `message -> response`，然後把這個簽章傳給 `dspy.Predict`（[PDF 第 25 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=25)）。這個字串告訴 DSPy 哪個欄位是輸入、哪個是輸出；預測器則提供執行它的方式。一個情感分析的例子先要求 `message -> sentiment`，但它的輸出大小寫不一致。有型別的版本把標籤限制為 `positive`、`negative` 或 `neutral`，並加上一個數值的信心欄位（[PDF 第 26-27 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=26)）。

較貼近實際的 `ExtractEvent` 簽章以一封電子郵件作為輸入，並以可選的事件名稱、日期、開始時間與持續時間作為輸出（[PDF 第 28 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=28)）。用類別來寫，比用一個短字串更容易看清楚欄位與它們的描述。**宣告的輸出型別或格式是一個要努力達成的約定，而不是證明抽取出的值正確，或某個行動應該執行。** 後面的行事曆例子會讓這個區別變得重要。

**課堂問答：到底是什麼把簽章轉成提示詞，並強制它的格式？** 講者介紹了 DSPy 的*轉接器（adapters）*：它們把宣告的欄位格式化成給模型的指示，並解析與驗證回應。他後來說明，這種從簽章到提示詞的轉換是確定性的程式碼，不是另一個 LLM 在發明提示詞（[上課影片，12:43](https://youtu.be/q0Q-Hy8TTps?t=763)；[上課影片，19:52](https://youtu.be/q0Q-Hy8TTps?t=1192)）。被問到模型不遵守時會發生什麼事，他描述了一條先走聊天轉接器、再退回 JSON 轉接器的路徑，如果輸出仍然無法處理，就會拋出錯誤（[上課影片，15:18](https://youtu.be/q0Q-Hy8TTps?t=918)）。這並不保證會無限重試直到正確，而且成功解析仍然不能確立事實上的正確性。

**課堂問答：如果一封電子郵件裡有兩個日期，模型怎麼知道要抽取哪一個？** 像 `date` 這樣的欄位名稱與它的型別，只能提供有限的任務描述。講者建議在簽章類別的 docstring 中加上欄位描述與任務指示，DSPy 會把它們當作指示使用。如果在多個日期中如何選擇很重要，就必須明確寫出規則（[上課影片，17:03](https://youtu.be/q0Q-Hy8TTps?t=1023)）。他的建議是：先寫清楚必要的要求，再讓最佳化器去修飾措辭（[上課影片，18:37](https://youtu.be/q0Q-Hy8TTps?t=1117)）。手寫的提示詞仍然可行：最佳化器是可選的，而且可以從建構者提供的指示開始（[上課影片，40:00](https://youtu.be/q0Q-Hy8TTps?t=2400)）。

<a id="modules-choose-a-strategy-and-compose-calls"></a>

### 模組：選擇策略並組合呼叫

`dspy.Predict(ExtractEvent)` 與 `dspy.ChainOfThought(ExtractEvent)` 可以用不同的推論策略，朝同一個輸出約定努力（[PDF 第 28 與 30 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=28)）。簽章回答任務*是什麼*；模組提供*如何*嘗試它。接著，這堂課定義了第二個簽章，用來根據事件名稱選擇一個表情符號（[PDF 第 31 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=31)）。

在 `UpdateCalendarFromEmail` 中，一個 Python 模組用確定性的控制流程組合了這兩次 LM 呼叫（[PDF 第 32-34 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=32)）：

1. 從電子郵件中抽取事件細節。
2. 如果缺少必要欄位，回傳「沒有事件」的結果。
3. 否則選擇一個表情符號、呼叫行事曆工具，並回傳結果。

這是一個*工作流程*：由 Python 決定順序與「沒有事件」的分支，而模型呼叫負責填入特定欄位。投影片中的行事曆畫面顯示了工具呼叫的效果；光靠簽章並不能授權或驗證這個副作用。正式的整合仍然需要它自己的值檢查與權限政策。這些不同的責任請參考[工具介面與執行邊界](../concepts/tool-interfaces-and-execution-boundaries.md)。

<a id="optimizers-need-data-and-a-metric"></a>

### 最佳化器需要資料與指標

這個示範準備了 50 封有標註的電子郵件，打亂順序後，用 30 封做訓練、20 封做測試（[PDF 第 37-38 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=37)）。它的指標只有在預測的**日期、開始時間與持續時間**全部與標準答案相符時，才回傳通過的分數；它也會回傳描述不相符之處的回饋（[PDF 第 39 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=39)）。事件名稱是抽取任務的一部分，但這個指標*沒有*檢查它。因此，在這個指標上拿到滿分，並不能確立事件抽取完全正確，或行事曆行動正確。

投影片先讓一個未經調整的小模型在 20 個範例的測試集上評分，得到 55%。接著用 `dspy.GEPA` 編譯它，使用訓練集、指標，以及另外指定的反思模型。顯示的分數在同一個測試集上上升到 100%（[PDF 第 40-43 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=40)）。在這個示範中，[被檢視的產出（PDF 第 44 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=44)是修訂後的指示，並不是聲稱小模型的權重改變了。這個結果說明了在這個例子上，*針對一個指定指標*做最佳化可以達到什麼；20 個測試案例無法確立對每一封電子郵件或每一個下游行動的整體表現。

**課堂問答：最佳化要花多少成本？為什麼示範這麼快就結束了？** 講者說現場執行重複使用了快取的結果；沒有快取的最佳化會花更久。被問到 token 用量時，他明確表示不知道這次執行的確切數字，並說成本取決於最佳化的預算（[上課影片，31:38](https://youtu.be/q0Q-Hy8TTps?t=1898)；[上課影片，32:28](https://youtu.be/q0Q-Hy8TTps?t=1948)）。後來他解釋，相同的模型呼叫可以重複使用存在磁碟上的快取回應，而全新、沒有快取的執行不一定會產生同樣的最佳化提示詞（[上課影片，33:50](https://youtu.be/q0Q-Hy8TTps?t=2030)）。因此，顯示出來的短執行時間並不是測量到的冷啟動延遲或 token 預算，而從快取重複得到的結果，也不能證明全新的模型呼叫具有可重複性。

**課堂問答：提示詞最佳化會過度擬合嗎？** 會。講者說，即使最佳化的是指示而不是權重，訓練／開發／測試的紀律仍然適用。在這個示範中，最佳化使用的是訓練用的電子郵件，而回報的 100% 是在保留的測試電子郵件上。他也指出，產生的提示詞裡沒有範例，不過其他 DSPy 最佳化器可以最佳化上下文中的示範（[上課影片，33:04](https://youtu.be/q0Q-Hy8TTps?t=1984)）。在這個小例子上的保留集結果，並不能免除在更廣泛輸入上測試的必要。

**課堂問答：如果最佳化器寫出奇怪的提示詞呢？** 講者回想起一個較早的數學最佳化例子，產生了一個精心設計的虛構角色。他把那當作一則軼事，接著強調資料與指標是否捕捉到預期的任務：一個不尋常的提示詞可以在有意義的評估上拿到高分，而一個薄弱或可被鑽漏洞的評估則可能獎勵錯誤的行為（[上課影片，34:21](https://youtu.be/q0Q-Hy8TTps?t=2061)）。光看提示詞是否好讀無法確立品質；在不充分的指標上拿到高分也不能。

<a id="agent-modules-are-another-way-to-fulfill-a-signature"></a>

### 代理人模組是實現簽章的另一種方式

這堂課最後介紹了 `dspy.ReAct`，它接收一個任務約定與處理行事曆請求的工具；以及 `dspy.RLM`，它會逐步處理一個很長的收件匣來回答問題（[PDF 第 45-50 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=45)）。[總結（PDF 第 51 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=51)把它們和 `Predict`、`ChainOfThought` 以及其他模組歸在一起。重點是：一個簽章可以由簡單的預測、多次呼叫的程式，或使用工具的代理人來實現；選擇的模組會改變控制行為與成本。

[![遞迴語言模型把長提示詞當作一個環境，用程式碼檢查它，並把子任務委派給遞迴的模型呼叫](../resources/lecture-05/rlm-figure-2.png)](../resources/lecture-05/rlm-figure-2.png)

*圖片取自 Alex L. Zhang 等人的 [Recursive Language Models](https://arxiv.org/abs/2512.24601) 圖 2，也出現在[投影片第 50 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=50)。由論文裁切；[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。*

**課堂問答：RLM 會在模型上下文中讀完整個收件匣嗎？** 講者說明，收件匣是以一個變數的形式存在於程式碼執行環境中。模型可以寫程式去檢查這個變數，例如搜尋建築物名稱，而不是在它的 token 上下文中直接收到每一封電子郵件（[上課影片，39:14](https://youtu.be/q0Q-Hy8TTps?t=2354)）。課堂上 50 封電子郵件的示範規模很小，本身並不能確立超出一般上下文視窗時的表現；重點在於對輸入的不同介面（[上課影片，38:00](https://youtu.be/q0Q-Hy8TTps?t=2280)）。他提到的搜尋操作是在說明模型*可以*怎麼做，而不是這次執行經過驗證的執行軌跡。

**要帶走的重點：** DSPy 把任務約定、執行策略與最佳化目標分開。它可以幫助組合或調整一個 LM 程式，但資料、指標、行動驗證與核准邊界仍然由建構者負責。可重複使用的概念請參考 [LM 程式與以指標驅動的最佳化](../concepts/lm-programs-and-optimization.md)。

**學習檢核：** 如果行事曆抽取器每個日期、開始時間與持續時間都對，卻捏造了事件名稱，投影片的指標會回報什麼？在用這個指標最佳化一個會寫入行事曆的工作流程之前，你會改變什麼？

<a id="part-3-langgraph---state-nodes-and-edges-pdf-pages-52-77"></a>

## 第 3 部分：LangGraph——狀態、節點與邊（PDF 第 52-77 頁）

DSPy 透過簽章與模組描述一個模型任務。LangGraph 給建構者另一種方式來表達模型呼叫周圍的*控制流程*：一張圖，其中的步驟會讀取並更新共享的狀態。[逐步展開的圖（PDF 第 53-58 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=53)一次介紹一個組件：

| 組件 | 給初學者的圖像 | 在圖中的角色 |
| --- | --- | --- |
| **狀態（State）** | 一個共享的工作空間 | 攜帶後續步驟需要的值，例如輸入的電子郵件與抽取出的細節。 |
| **節點（Node）** | 工作流程中的一個步驟 | 讀取目前的狀態、執行工作，並回傳它改變的欄位。 |
| **邊（Edge）** | 步驟之間的路徑 | 決定接下來執行哪個節點；條件邊可以依據狀態分支。 |
| **Start / End** | 入口與出口 | 標示執行從哪裡開始，以及一條路徑在哪裡結束。 |

這張圖把狀態稱為一個由圖修改的共享物件。在備用的程式碼中，節點回傳的是*部分更新*，例如 `{"details": ...}`；它不需要每次都建構一個全新的狀態（[PDF 第 62-64 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=62)）。第一張圖刻意做得很小：`START -> extract -> END`。它的狀態保存電子郵件與抽取出的事件細節。`extract` 節點呼叫一個設定為輸出結構化 `ExtractEvent` 的模型，編譯後的圖會同時回傳原始電子郵件與新的細節（[PDF 第 61-65 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=61)）。和 DSPy 的例子一樣，結構化的結果給下游程式碼具名的欄位；它並不能證明這些值是正確的。

**課堂問答：誰必須定義這張圖？不同節點可以使用不同的模型嗎？** 講者區分了使用 LangGraph 的建構者，以及使用最終應用程式的人。建構者定義圖；終端使用者提供輸入，而不會編輯它的節點或邊（[上課影片，47:07](https://youtu.be/q0Q-Hy8TTps?t=2827)）。在後來的交流中，他確認不同的節點可以使用不同的模型，因為節點內的工作是建構者提供的程式碼（[上課影片，53:41](https://youtu.be/q0Q-Hy8TTps?t=3221)）。圖負責組織這些工作；它不會自動選擇圖的結構，也不會為每個節點選擇模型。

<a id="a-conditional-calendar-workflow"></a>

### 一個有條件分支的行事曆工作流程

投影片用 `pick_emoji` 與 `add_to_calendar` 節點擴充了這張圖（[PDF 第 66-70 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=66)）。在抽取之後，一個 Python 路由函式會檢查事件是否有名稱、日期與開始時間。路徑如下：

```text
START -> extract -> missing required fields? -> END
                 -> fields present? -> pick_emoji -> add_to_calendar -> END
```

第一條路徑會在不寫入行事曆事件的情況下停止。第二條路徑請模型選擇一個表情符號，然後呼叫行事曆工具。[兩次執行（PDF 第 71 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=71)顯示一封約會郵件走了第二條路徑，而一封非事件的郵件走了第一條。「沒有事件」的結果沒有 `status` 欄位，因為那個分支從來不寫入它；呼叫端必須處理這兩種可能的輸出形狀。[PDF 第 72 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=72)的行事曆畫面顯示了事件路徑的副作用。

**由誰選擇下一步？** 在這張圖中，由 Python 決定抽取之後是否要繼續。模型提供細節與一個表情符號，但它不選擇路徑。這是一個用 LangGraph 建構的工作流程，不會因為用了圖函式庫就自動成為代理人。路由檢查的是欄位是否存在；它們的*值*是否正確、寫入行事曆是否被允許，仍然是另外的問題。

<a id="an-agent-loop-uses-a-different-edge-decision"></a>

### 代理人迴圈使用不同的邊決策

[代理人圖（PDF 第 58 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=58)使用的狀態可以包含訊息歷史，再加上一個 LLM 節點與工具節點之間的迴圈。每個模型步驟之後，系統要不是依照請求的工具呼叫去執行，並把觀察結果回傳給模型，就是結束。在這裡，模型的輸出會幫助決定走哪一條路徑。這就是[第 1 部分](#where-does-control-flow-live)與[工作流程與代理人](../concepts/workflows-vs-agents.md)所介紹的控制流程區別。

![共享狀態下的兩張 LangGraph 圖。左邊是行事曆工作流程：START、extract，接著在缺少欄位時直接到 END，或經過 pick_emoji、add_to_calendar 到 END；由 Python 的路由函式選擇分支。右邊是代理人迴圈：START，接著一個 LLM 節點，要不是把工具呼叫送到工具節點（工具節點會回傳觀察結果），就是前往 END；由模型的輸出選擇路徑。](../resources/lecture-05/langgraph-workflow-vs-agent.svg)

*根據 [PDF 第 70 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=70)的行事曆圖與 [PDF 第 58 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=58)的代理人概要重繪。*

備用示範用從 `langchain.agents` 匯入的 `create_agent`，建立了一個預先建好、會使用工具的行事曆代理人（[PDF 第 73-75 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=73)）。這和先前的行事曆工作流程中，手動把每個節點加入 `StateGraph` 的做法不同。這個例子展示的是預建代理人*做了什麼*，而不是要求每張圖都使用那個輔助函式，也不是說模型可以不經驗證或核准就執行每一個可用的行動。投影片中的程式片段記錄的是課堂的例子；函式庫的介面可能會演變。

**實務延伸：** [Gemini LangGraph 研究迴圈實務筆記](../field-notes/gemini-langgraph-research-agent.md)追蹤了一張開源的圖，其中由模型判斷證據是否足夠，而由程式碼定義搜尋迴圈及其最大迭代次數。它是一份實作研究，不是投影片中的例子。

<a id="recap-dspy-langgraph-and-langchain"></a>

### 重點回顧：DSPy、LangGraph 與 LangChain

[重點回顧（PDF 第 77 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=77)對比了 DSPy 與 LangGraph 的主要抽象：DSPy 強調簽章、模組，以及針對指標的最佳化；LangGraph 強調狀態、節點與邊。兩者都可以用程式邏輯組合模型呼叫。兩者都不會替建構者選擇正確的控制邊界或評估目標。

**課堂問答：應該用結構化輸出的一致性來決定用哪一個嗎？** 被問到一個需要一致輸出的大型資料處理任務該用哪個框架時，講者說兩者都支援結構化格式。他反而指出，編排的需求是考慮 LangGraph 的理由，並建議在提示詞最佳化有用時，把 DSPy 呼叫放進圖的節點中（[上課影片，52:37](https://youtu.be/q0Q-Hy8TTps?t=3157)）。這是關於它們不同側重點的建議，不是經過測量的規模比較，也不是要求一定要結合這些函式庫。

**實務延伸：** 這個餐廳的類比複習了 DSPy 與 LangGraph，並加入 LangChain 作為背景。它是課堂內容的補充，沒有出現在投影片中。

| 框架 | 餐廳類比 | 在 AI 系統中 |
| --- | --- | --- |
| **[LangChain](https://docs.langchain.com/oss/python/langchain/overview)** | 為廚房配備工具與標準的使用方式，包括一套現成的接單流程。 | 連接模型與工具，並使用預建的模型與工具迴圈組裝代理人。 |
| **[DSPy](https://dspy.ai/)** | 撰寫可重複使用的食譜，再根據試吃分數測試並改進它們。 | 透過輸入／輸出簽章定義模型任務，用模組實作它們，並可選擇針對一個指標最佳化它們的指示或範例。 |
| **[LangGraph](https://docs.langchain.com/oss/python/langgraph/overview)** | 協調一張訂單在廚房中的流程，追蹤進度並在各個工作站之間傳遞。 | 定義步驟與路徑、攜帶共享狀態，並協調執行，包括分支、迴圈與暫停。 |

**這些邊界是重疊的。** LangChain 與 DSPy 都支援模型呼叫、結構化輸出與使用工具的代理人。LangChain 的預建代理人運行在 LangGraph 之上，而 LangGraph 也可以不透過 LangChain 直接使用。這個類比描述的是它們的側重點，而不是能力上的互斥分工。

以行事曆的例子來說，一個 LangGraph 工作流程可以呼叫一個 DSPy 模組來抽取事件細節、驗證它們、暫停等待核准，然後使用一個 LangChain 工具建立事件。這說明了它們可以如何搭配；它不是課堂上示範過的組合實作，而且三者都用是可選的。

**要帶走的重點：** 圖讓狀態與路由變得明確。檢查每個分支，看看由誰選擇它、它寫入哪些欄位、它可能觸發哪些副作用，以及這些效果如何被檢查。固定的圖可以實作一個工作流程，而模型與工具的迴圈可以實作一個代理人。

**學習檢核：** 在行事曆圖中，如果開始時間缺失，抽取之後會發生什麼事？如果抽取出的開始時間存在但錯了，條件邊會抓到這個錯誤嗎？由誰決定預建代理人是否呼叫行事曆工具？

<a id="part-4-open-source-agent-harnesses-pdf-pages-78-89"></a>

## 第 4 部分：開源的代理人執行框架（PDF 第 78-89 頁）

[執行框架圖（PDF 第 80 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=80)回到第 1 講的代理人迴圈：模型觀察一個環境，可以使用工具與記憶，並產生行動。*執行框架*是讓這個迴圈運轉的周邊軟體。它決定有哪些工具可用、模型看到哪些歷史、指令如何執行，以及執行何時繼續或停止。[設計問題（PDF 第 81 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=81)涉及工具、記憶、上下文管理與執行；取捨則包括任務成功率、成本、延遲與使用者控制。

<a id="four-different-design-choices"></a>

### 四種不同的設計選擇

以下是**依照課堂投影片描述**的快照，不是目前的功能比較，也不是這些專案的排名。

| 執行框架 | 課堂中強調的選擇 | 需要考慮的後果 |
| --- | --- | --- |
| [Mini SWE-Agent（PDF 第 82 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=82) | 單一的 bash 工具、線性的訊息歷史，以及每個行動都用一個獨立的子行程。 | 迴圈小而容易檢查；shell 工作階段的狀態不會在指令之間延續。 |
| [OpenHands（PDF 第 83 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=83) | 每個步驟都儲存為一個事件；訊息由事件重建。一個持續存在的 tmux 終端機保存 shell 狀態，重複出現相同的行動／結果配對時會觸發停止。 | 持續的執行環境有助於多指令的任務，而事件日誌與重複偵測器則支援檢查與停止。 |
| [Pi Agent（PDF 第 84 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=84) | 四個工具（read、write、edit、bash）、簡短的系統提示詞，以及可以從較早訊息分支出去的樹狀歷史。投影片說它沒有內建的權限系統、規劃模式或子代理人工具。 | 小的工具介面與可分支的歷史讓介面保持簡單；存取控制必須來自它的啟動方式。 |
| [OpenClaw（PDF 第 85 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=85) | 一個長期運作的 Gateway、排程的心跳回合、作為身分與記憶注入的 Markdown 檔案，以及一個背景的記憶整併工作。 | 一個持續運作的助理，需要明確選擇何時醒來、何時保持沉默，以及要保留什麼。 |

即使每一個都能把 LLM 放進迴圈中，這些例子仍各不相同。例如，持續存在的 shell 讓 `cd` 或環境變數能影響後續的指令；獨立的子行程則不會保留那些 shell 狀態。同樣地，線性訊息清單、事件日誌與可分支的歷史，提供了不同的方式來重建或回顧發生過的事。這些是*系統行為*，不是模型權重的特性。

<a id="the-harness-can-change-the-result"></a>

### 執行框架可能改變結果

[Terminal-Bench 2 圖表（PDF 第 86 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=86)在投影片中註明出自 [Arena 的執行框架比較](https://arena.ai/blog/coding-agents-harness-tax)，比較了幾個 Claude 模型在 Pi、Codex 與 Claude Code 中的表現。對同一個模型而言，圖中的成功率與每次推演的成本會因執行框架而異。例如，Claude Fable 5 在這三個執行框架中的成功率分別顯示為 71.1%、72.2% 與 75.6%，成本也各不相同。排序並不是每個模型都一樣：Claude Opus 4.8 那一列顯示 Pi 與 Codex 並列 72.2%，Claude Code 則是 68.9%。請把這解讀為：對被測量的任務來說，*模型加上執行框架*是重要的；而不是某個通用的贏家，也不是對不同工作負載的預測。

<a id="a-harness-can-itself-be-an-optimization-target"></a>

### 執行框架本身也可以是最佳化目標

[meta-harness 迴圈（PDF 第 87 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=87)註明出自 [Meta-Harness 論文](https://arxiv.org/pdf/2603.28052)，它會提出執行框架的程式碼、用模型在任務上評估它，並把程式碼、軌跡與分數儲存起來供下一次提案使用。[下一張投影片（PDF 第 88 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=88)回報了該論文在文字分類與 TerminalBench-2 實驗中的改進。有用的概念比那些特定分數更廣：工具介面、提示詞、歷史處理與執行政策，都是可以測試的設計變數。改過的執行框架仍然需要在你真正在意的任務與限制條件上評估。

[![Meta-Harness 迴圈提出執行框架程式碼，用 LLM 在任務上評估執行框架，並把程式碼與軌跡儲存起來供下一次提案使用](../resources/lecture-05/meta-harness-figure-2.png)](../resources/lecture-05/meta-harness-figure-2.png)

*圖片取自 Yoonho Lee 等人的 [Meta-Harness](https://arxiv.org/abs/2603.28052) 圖 2，也出現在[投影片第 87 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=87)。由論文裁切；[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。*

**口頭說明的比較注意事項：** 講者提醒，為某個特定基準測試最佳化執行框架，再拿它和一個通用的程式開發執行框架比較，可能是不對等的比較。這些系統是針對不同範圍設計與最佳化的（[上課影片，1:00:28](https://youtu.be/q0Q-Hy8TTps?t=3628)）。他的重點是限制這個結果可以被解讀得多廣；這並不代表測試範例被用來訓練。針對特定任務的改進應該被當作針對特定任務的改進來評估，而不是被描述成對通用助理的普遍優勢。

**要帶走的重點：** 依照工具介面、狀態與歷史、執行環境、停止規則與權限邊界來比較執行框架。把這些選擇和模型選擇一起評估，在你自己的任務上使用成功率、成本、延遲與使用者控制作為標準。比較用的檢查清單請參考[代理人執行框架設計](../concepts/agent-harness-design.md)。

**學習檢核：** 如果同一個模型在一個程式開發執行框架中成功，卻在另一個中反覆失敗，在更換模型之前，你會檢查哪些工具存取、shell 持續性、歷史或停止行為上的差異？

<a id="part-5-orchestration-and-telemetry-pdf-pages-90-122"></a>

## 第 5 部分：編排與遙測（PDF 第 90-122 頁）

[這堂課的動機（PDF 第 92-93 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=92)是：執行時間較長的代理人需要可靠的基礎設施，以及能幫助人們除錯發生了什麼事的紀錄。有兩個相關但不同的議題：

| 議題 | 它回答的問題 | 本節中的例子 |
| --- | --- | --- |
| **編排與持久性** | 一次多步驟的執行，能在失敗或等待之後繼續嗎？ | 持久保存的工作流程歷史、活動重試、持久的計時器。 |
| **遙測與可觀察性** | 我們能看到執行了什麼、花了多久，以及在哪裡失敗嗎？ | 執行時間軸、模型呼叫的輸入與輸出、延遲與成本的檢視畫面。 |

**口頭說明的圖表澄清：任務時長軸上的是誰的時間？** 講者特別指出，作為動機的圖表測量的是**人類的任務時間**，而不是代理人實際執行了多久（[上課影片，1:02:26](https://youtu.be/q0Q-Hy8TTps?t=3746)）。它描述的是人類完成這項工作所需的時長；不應該被解讀為模型實際經過時間的測量。這堂課用這個趨勢來說明為什麼越來越困難的任務需要可靠的基礎設施，而不是提供代理人執行時間的估計。

<a id="temporal-keep-progress-outside-a-single-process"></a>

### Temporal：把進度保存在單一行程之外

[Temporal 執行圖（PDF 第 95-98 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=95)把**活動（activities）**——可能失敗的工作單位——和把它們串在一起的**工作流程（workflow）** 分開。Worker 執行工作流程與活動任務。伺服器保存任務佇列與執行歷史，所以執行的進度並不只存在於某個 worker 的記憶體中。以行事曆的例子來說，可以想成：

```text
email -> extract event -> [no event: finish]
                       -> select emoji -> add to calendar -> finish
```

![Temporal 的執行模型。在用戶端，一個工作流程串連了可能失敗的活動（extract、emoji、calendar），由活動 worker 與工作流程 worker 執行它們。在伺服器端，任務佇列包含一個活動佇列與一個工作流程佇列，而執行歷史與狀態則保存在儲存空間中。](../resources/lecture-05/temporal-execution-model.svg)

*根據 [PDF 第 98 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=98)的執行圖重繪。投影片中的活動沒有標籤；這裡的標籤依照行事曆的例子。*

[備用示範（PDF 第 101-104 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=101)把先前的 DSPy 抽取與表情符號模組當作活動重複使用，並把同樣的條件順序放進一個 Temporal 工作流程中。工作流程設定了一分鐘的活動逾時，以及最多五次嘗試的重試政策。一個 worker 在任務佇列上註冊工作流程與活動；用戶端啟動兩次執行，一次新增了事件，一次沒有找到事件。這仍然是第 2-3 部分那個固定的行事曆**工作流程**。Temporal 在它周圍加上了持久執行（durable execution）；它並沒有讓模型去選擇下一個節點。

**為什麼工作流程的程式碼要保持確定性？** 當 worker 恢復時，Temporal 可能會根據記錄的歷史重播（replay）它。工作流程在重播時應該做出相同的排程決定；模型呼叫、外部 API 呼叫與其他無法預測的 I/O 都應該放在活動中。在重播時，已完成活動的結果來自歷史，而不是為了重建工作流程狀態而重新執行那些活動。[Temporal 的工作流程文件](https://docs.temporal.io/workflow-definition)說明了這個限制；課堂的程式碼註解在 [PDF 第 102 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=102)特別指出了這一點。

<a id="retries-and-waits-solve-different-failures"></a>

### 重試與等待解決的是不同的失敗

[不穩定活動示範（PDF 第 107-111 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=107)讓表情符號選擇失敗兩次，然後在第三次嘗試時成功。行事曆事件在那次成功之後被新增。這個例子說明了重試一個失敗的*活動*，而不必從頭開始整個工作流程。重試政策有助於處理暫時性的失敗；它不會讓錯誤的模型解讀變成正確的。對於像 `add_to_calendar` 這樣的外部寫入，逾時或遺失的確認可能讓呼叫端不確定副作用是否已經發生。請把這些活動設計成冪等的（idempotent），或使用外部的去重鍵，讓重試不會產生不想要的重複。這是重試在工程上的含意，不是投影片中那個小小的行事曆實作所做出的保證；請參考 [Temporal 的冪等性指引](https://docs.temporal.io/glossary#idempotency)。

[計時器示範（PDF 第 113-117 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=113)啟動一個提醒工作流程，它會執行一個子行事曆工作流程，然後在 `workflow.sleep` 上等待。在等待期間 worker 被停止；工作流程仍然處於執行中。當 worker 回來時，提醒完成了，而先前的模型步驟並不會只為了恢復工作流程而被再次呼叫。這就是持久等待的價值：行程不需要在整段延遲期間都保持存活。

![兩條時間軸。上方：extract_event 成功，select_emoji 失敗兩次並在第三次嘗試時成功，然後執行 add_to_calendar。下方：工作流程執行行事曆步驟，接著在仍處於執行中的狀態下休眠；worker 在休眠期間停止並回來，然後工作流程完成。](../resources/lecture-05/temporal-retries-and-timers.svg)

*本導讀根據不穩定活動示範（[PDF 第 107-111 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=107)）與計時器示範（[PDF 第 113-117 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=113)）繪製。長條的長度沒有依照比例。*

<a id="what-telemetry-shows"></a>

### 遙測呈現了什麼

Temporal 的[執行時間軸（PDF 第 106、111 與 117 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=106)讓活動順序、重試嘗試與等待變得可見。這堂課也展示了用於檢視模型呼叫輸入與輸出的 [MLflow（PDF 第 119 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=119)、用於檢視執行、延遲與回饋篩選的 [LangSmith（PDF 第 120 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=120)，以及用於檢視用量、成本、軌跡與分數的 [Langfuse（PDF 第 121 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=121)。這些是檢視畫面的例子，不是要求三個工具都要採用。軌跡解釋了*發生了什麼*；評估仍然必須判斷最後的建議或行動是否*好*。關於一個無人看管的工作如何回報成功卻什麼有用的東西都沒產出，請參考[評估長時間執行的代理人任務](../concepts/evaluating-long-running-agents.md#telemetry-is-not-evaluation)。

**要帶走的重點：** 這堂課的重點回顧把兩者配成一對：編排「讓代理人保持可靠」（"keeps agents reliable"），而可觀察性「讓除錯與監控成為可能」（"enables debugging and monitoring"）（[PDF 第 122 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=122)）。持久的編排在重試與長時間等待之間保護進度。遙測讓你能檢查呼叫、時間、狀態與失敗。兩者都不能取代特定領域的驗證、對重複副作用的安全處理、人工核准，或對答案品質的評估。重播與重試的區別請參考[持久執行與重試](../concepts/durable-execution-and-retries.md)。

**學習檢核：** 一個行事曆活動在寫入事件之後立刻逾時。重試能做什麼？你要如何防止重複？另外，如果一個 worker 在提醒的等待期間停止了，是什麼讓執行在 worker 回來時能夠繼續？

<a id="part-6-best-practices-and-challenges-pdf-pages-123-132"></a>

## 第 6 部分：最佳實務與挑戰（PDF 第 123-132 頁）

這堂課以一個工程循環作結：**建構 -> 執行 -> 評估 -> 改進**，然後重複（[PDF 第 130 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=130)）。重點是讓觀察到的失敗與任務結果來證明下一個設計變更的合理性，而不是假設一個更精細的框架就會有幫助。

<a id="start-with-the-simplest-control-flow-that-fits"></a>

### 從符合需求的最簡單控制流程開始

[保持簡單的投影片（PDF 第 124 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=124)重新回顧第 1 部分從模型到工作流程再到代理人的光譜。如果程式碼已經知道順序，一個工作流程可能就夠了。當模型確實需要選擇行動時，建構者仍然必須決定它可以使用哪些工具。在有足夠資料的情況下，端到端的模型最佳化是另一條可能的路。這些是要針對任務測試的替代方案，不是每個系統都必須經過的階段。

<a id="make-failures-visible-and-recoverable"></a>

### 讓失敗可見且可恢復

[失敗的投影片（PDF 第 125 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=125)要求記錄模型呼叫、工具呼叫、狀態變化與錯誤的軌跡，再加上逾時、重試上限、執行預算、日誌與系統監控。軌跡有助於定位失敗：是模型選錯了工具、工具失敗了、狀態意外改變了，還是最終答案誤讀了正確的證據？恢復需要它自己的政策；呈現給代理人的錯誤有時可以支持一次重試，但在沒有上限或重複行動防護的情況下重複一個不安全的行動，可能讓情況更糟。[Shepherd 圖（PDF 第 126 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=126)說明了一個元代理人觀察一次代理人執行，並可能將它還原或分叉。這是介入的一個研究例子，不是要求每個工作流程都加上第二個代理人。

<a id="evaluate-the-task-you-actually-have"></a>

### 評估你實際面對的任務

[評估的投影片（PDF 第 127-128 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=127)強調具代表性的任務、邊緣案例、失敗，以及準確度、成本與延遲等指標。在研究通用的程式開發代理人或執行框架時，標準的程式開發基準測試很有用；但它對一個維運警報工作流程可能說明不了多少。請圍繞你的系統所面對的決定與後果，建立一套領域評估。在一個狹窄的指標上拿到高分，仍然讓該指標之外的一切未經測量，正如[第 2 部分](#optimizers-need-data-and-a-metric)的 DSPy 行事曆例子所示。當任務會重試、等待或執行好幾個小時時，該記錄哪些測量值，請參考[評估長時間執行的代理人任務](../concepts/evaluating-long-running-agents.md#count-attempts-not-only-outcomes)。

<a id="understand-the-abstractions-you-adopt"></a>

### 理解你採用的抽象

[限制的投影片（PDF 第 129 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=129)提醒，框架可能隱藏系統細節並增加相依性。當一次執行失敗時，請檢查實際提供給模型的提示詞或狀態、工具的輸入與輸出、路由、重試，以及核准邊界。知道框架的名稱不足以診斷行為。[重點回顧（PDF 第 130 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=130)把這一點和其他原則結合起來：證明複雜度的必要性、為恢復而設計，並用證據評估品質、成本與延遲。

**要帶走的重點：** 選擇一個符合任務的控制結構，讓每一個有重大後果的步驟都可以檢查、可以恢復，並在具代表性的領域案例上評估。在加上另一層抽象之前，先改善測量到的失敗。

**學習檢核：** 一個警報工作流程使用了正確的查詢與有效的行動參數，卻給出了一個證據並不支持的自信建議。你會檢查哪一段軌跡？缺少了哪一項評估檢查？光是換一個框架能解決這個問題嗎？

<a id="practical-connection-a-langgraph-alert-workflow"></a>
<a id="practical-connection-the-alert-investigation-harness"></a>
<a id="practical-connection-the-alert-workflow"></a>

*過去指向這份筆記中警報工作流程章節的連結會來到這裡。案例本身在[警報調查實務筆記](../field-notes/alert-investigation.md)中。*

<a id="practice-connections"></a>

## 實務連結

**實務延伸：** 這些案例取材自第一手的維運經驗，以及一位貢獻者在合成評估中所做的受控提示詞修改。

| 課程概念 | 案例與證據 | 帶回你自己系統的問題 |
| --- | --- | --- |
| 讓失敗可見，包括缺少的證據。 | [靜默的資料補充失敗](../field-notes/silent-failures-in-a-bug-fixing-pipeline.md)：一個私有的權限事件回傳了空的上下文，而周圍的管線仍持續運作。 | 哪個訊號能區分健康的空查詢結果，與無法讀取的證據？ |
| 遙測與評估回答的是不同的問題。 | [測試一個非確定性的代理人](../field-notes/testing-non-deterministic-agents.md)：一個正式環境的經驗記錄了呼叫／軌跡評分器，以及一個仍然存在的最終狀態驗證缺口。 | 有效的呼叫與有依據的敘述，是否仍可能描述了一個作用在錯誤帳戶上的行動？ |
| 在為遵循程度評分之前，先確認任務的各項指示能同時被滿足。 | [評估中的指示衝突](../field-notes/instruction-conflict-in-evaluation.md)回報了一個合成的委派測試，其中縮小一條互相衝突的指示，改變了執行器觀察到的行為。在同一個技能版本上，有些失敗仍然存在。 | 你會改變哪一條指示並重新執行，以區分「任務本身互相衝突」與「沒有遵循技能」？ |
| 更換執行框架也同時測試了它周圍的系統。 | [更換代理人執行框架與模型](../field-notes/agent-owns-one-step-parser-pipeline.md#changing-the-agent-harness-and-model-as-an-unplanned-stress-test)：一條撰寫解析器的管線從 Claude Code 換到 Pi、並換了不同的模型之後，三天內的四次失敗揭露了周圍管線中的相依性，包括一個只有技能文件描述、提示詞中沒有提到的外掛註冊步驟，以及一個會丟掉平行工具呼叫參數的 gateway 錯誤；執行框架與模型是同時改變的。 | 如果明天換了執行框架或模型，你的管線中有哪些假設會失效？ |

接著繼續[檢查與結果](../STUDY_GUIDE.md#checks-and-outcomes)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture05.pdf
