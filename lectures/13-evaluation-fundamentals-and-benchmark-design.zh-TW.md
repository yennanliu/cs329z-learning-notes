<!-- translated-from: lectures/13-evaluation-fundamentals-and-benchmark-design.md @ f297f1ce8391c4883bb984c3d1da72ec32af9e23 -->
<a id="lecture-13-evaluation-fundamentals--benchmark-design"></a>

# 第 13 講：評估基礎與基準測試設計

**課程資料：** [第 13 講投影片][lecture-slides] | [課堂錄影][lecture-video] | [課程時程](https://cs329z.stanford.edu/)

**閱讀時間：** 約 35 分鐘。**建議先讀：** [第 1 講：代理人迴圈](01-introduction-to-agentic-systems.md#the-agent-loop-and-its-components)與[第 4 講：一次工具呼叫中發生了什麼？](04-tool-use.md#what-happens-in-a-tool-call)。

以下五個學習部分依照 [PDF 第 2 頁的課程路線圖](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=2)：什麼是基準測試（benchmark）、基準測試為何重要、代理人基準測試、什麼讓基準測試成為好的基準測試，以及什麼讓分數值得信任。五個部分都已在下方撰寫初稿。

相關閱讀：[第 2 講：給建構者的 LLM 入門](02-llms-for-builders.md)；[第 12 講：資料挑選與品質](12-data-selection-and-quality.md)；[評估工具使用](../concepts/evaluating-tool-use.md)；[可驗證的任務與環境合成](../concepts/verifiable-tasks-and-environment-synthesis.md)。

概念參考：[基準測試任務與評估協定](../concepts/benchmark-tasks-and-evaluation-protocols.md)；[基準測試的品質與生命週期](../concepts/benchmark-quality-and-lifecycle.md)；[可重現且誠實的評估](../concepts/reproducible-and-honest-evaluation.md)；[評估的不確定性與成本](../concepts/evaluation-uncertainty-and-cost.md)。

<details>
<summary>本頁如何引用來源</summary>

錄影標題寫的是「Lecture 12」。本筆記採用課程投影片的編號。

下方的投影片連結使用 PDF 頁碼。

</details>

<a id="part-1-what-is-a-benchmark-pdf-pages-3-24"></a>

## 第 1 部分：什麼是基準測試？（PDF 第 3-24 頁）

<a id="how-do-we-know-our-changes-helped"></a>

### 我們怎麼知道自己的修改有幫助？

課程一開始先把評估（evaluation）和目前為止學過的系統與訓練方法連結起來（[PDF 第 4 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=4)）。我們可以修改框架、記憶系統、多代理人設計、提示詞或訓練資料集。每一項修改都會引出同一個問題：它是否改善了我們在意的行為或能力？

**基準測試**提供任務或提示詞，以及評分和回報表現的方式。它讓「有改善」這個說法可以在一組定義好的案例上接受檢驗。不同的基準測試問的是不同的問題，所以讀一個分數時，必須同時看產生它的任務與評分程序。

<a id="training-loss-does-not-answer-every-capability-question"></a>

### 訓練損失無法回答每一個能力問題

[PDF 第 5-6 頁的回顧](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=5)回到語言建模及其訓練目標。較低的預測損失代表在該目標下，模型為目標 token 分配了較高的機率。它並不能直接回答模型能否完成某項特定的真實世界任務。

對初學者來說，請區分兩個問題：

- **訓練目標：** 在 token 層級的目標下，模型對它被訓練或評估的範例預測得有多好？
- **任務評估：** 模型是否給出正確答案、產生有用的回應、遵守限制條件，或完成被要求的行動？

這兩種測量可能相關，但不能互相替代。基準測試指定的是可觀察的任務行為，用來評估訓練損失降低以外的事。[第 12 講](12-data-selection-and-quality.md)探討了要用哪些資料來訓練；這一講問的是如何測量訓練出來的系統能做什麼。

<a id="start-with-a-prompt-a-response-and-a-grading-rule"></a>

### 從一個提示詞、一個回應和一條評分規則開始

最初的例子使用簡化的形式 `response = LM(prompt)`（[PDF 第 7-9 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=7)）：

| 投影片範例 | 模型收到什麼 | 它回傳什麼 | 這個例子如何評分 |
| --- | --- | --- | --- |
| **SQuAD 式的擷取式問答** | 一段關於金門大橋的文章，以及一個關於其啟用年份的問題。 | 答案片段 `1937`。 | 與參考答案比對的完全匹配與 token 層級 F1。 |
| **MultiNLI 式的自然語言推論** | 一個關於博物館參觀人數或開放時間的前提與假設。 | 蘊含、中立或矛盾。 | 分類準確率。 |
| **T5 的文字對文字框架** | 以文字表達的任務，例如翻譯、分類、相似度或摘要請求。 | 代表任務輸出的文字。 | 適合該任務的指標。 |

前兩個是投影片上的教學範例，並不代表那些段落就是資料集的正式紀錄。在擷取式問答中，**完全匹配**（exact match）問的是答案在經過評估器的正規化之後，是否與參考答案相符；**token 層級 F1** 測量預測答案與參考答案在 token 上的重疊程度。在推論任務中，**蘊含**（entailment）表示前提支持假設，**矛盾**（contradiction）表示兩者衝突，**中立**（neutral）表示前提無法判定假設。

T5 說明了共用的「文字輸入／文字輸出」介面可以涵蓋多種任務。共用介面並不會讓翻譯品質、分類準確率和答案重疊度變成同一種測量。

<a id="collections-broaden-the-questions-we-can-ask"></a>

### 集合讓我們能問的問題更廣

[PDF 第 10 頁的概覽](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=10)介紹了較大型的評估集合與框架，包括 BIG-bench、MMLU、GLUE、SuperGLUE、HELM 和 SQuAD。它們的任務和評分方式各不相同。它們在課程中的角色，是說明評估如何從單一任務或單一範例類型擴展開來。

[PDF 第 11 頁的下一張投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=11)區分了考試、對話、安全與代理人基準測試。第 1 部分的其餘內容簡要介紹前三類；第 3 部分則發展代理人專用的框架。

<a id="examination-benchmarks-answers-with-correctness-criteria"></a>

### 考試型基準測試：有正確性標準的答案

[PDF 第 13-17 頁的考試型基準測試投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=13)依序介紹難度越來越高的題組：

| 基準測試 | 課程強調的重點 |
| --- | --- |
| **MMLU** | 涵蓋 57 個領域的選擇題知識問題。 |
| **MMLU-Pro** | 將選項從四個擴充到十個，並移除有雜訊的題目。 |
| **GPQA** | 由博士級專家撰寫的研究所程度題目，設計成即使能用一般搜尋也很難回答。 |
| **Humanity's Last Exam** | 更難的題目集合，包含選擇題與簡答題。 |

共同的框架是依正確性標準來評估答案。這些基準測試探測的是題目所要求的知識與推理。單靠在這些基準測試上的成功，並不能證明代理人能選擇工具、從執行失敗中恢復，或在環境中完成多步驟任務。

<a id="chat-benchmarks-compare-response-preferences"></a>

### 對話型基準測試：比較回應偏好

開放式請求往往有多個合理的答案。因此 [PDF 第 18-20 頁的對話評估投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=18)引入了比較，而不只是單一參考答案：

- **AlpacaEval：** 透過比較來評估遵循指令的回應；畫面上的排行榜包含勝率與長度控制勝率，使用自動評估器。
- **ChatbotArena：** 在真實、來自實際使用情境的提示詞上收集比較，由使用者比較回應。投影片顯示的選項包括偏好其中一個回應，或表示兩者都好或都不好。

課程將**勝率**（win rate）與 **Elo** 列為常見的對話評估指標。勝率概括了在評估規則下，一個回應比它的對照回應更受偏好的頻率。Elo 式評分則從成對比較的結果概括相對強度。兩者都不是「普遍正確答案」的百分比：對手、提示詞分布、評審（judge）與比較規則都會影響這個數字的意義。評審設計的細節屬於後面的評估基礎設施課程。

<a id="safety-benchmarks-test-specified-unwanted-behavior"></a>

### 安全型基準測試：測試指定的不想要行為

[PDF 第 21-23 頁的安全投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=21)介紹了兩個例子：

| 基準測試 | 投影片強調的問題 |
| --- | --- |
| **HarmBench** | 紅隊攻擊有多常能誘發有害回應？ |
| **AIR-Bench** | 模型是否會在基準測試的各個風險類別中拒絕請求？投影片描述了涵蓋 314 個類別的 5,694 個提示詞。 |

**紅隊測試**（red teaming）是刻意探測不想要的行為。在這個情境中，評估者必須指定哪些回應算是有害，或哪些請求應該被拒絕。以拒絕為導向的分數評估的是收錄的風險案例；它並不能證明安全行為的每個面向，也不能證明模型在正當請求上仍然有用。

<a id="what-these-benchmark-families-have-in-common"></a>

### 這些基準測試類型的共同點

[PDF 第 24 頁的總結](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=24)回到一個廣義的定義：基準測試使用提示詞與表現指標來測量行為或能力，各自有不同的任務類型、預期回應與評分方式。

對於上面的例子，一個有用的閱讀習慣是找出三件事：**呈現了哪些案例、預期什麼行為、結果如何評分**。準確率、偏好評分和有害回應率回答的是不同的問題，即使它們在排行榜上都只顯示為一個數字。

**要帶走的重點：** 基準測試把一個能力主張轉成一個定義好的評估任務與測量。較低的訓練損失、較強的考試作答、較受偏好的對話回應，以及較安全的行為，是不同的主張。代理人基準測試加入了與環境的互動；第 2 部分先解釋基準測試為何會形塑整個領域，之後第 3 部分會探討這一點。

**學習檢核：** 一個模型的訓練損失下降、MMLU 準確率上升，而且使用者偏好它的對話回應。在斷定它能可靠完成使用工具的工作流程之前，還缺少什麼證據？為什麼 70% 的對話勝率並不代表它有 70% 的答案在事實上是正確的？

<a id="part-2-why-benchmarks-matter-pdf-pages-25-28"></a>

## 第 2 部分：基準測試為何重要（PDF 第 25-28 頁）

<a id="three-roles-beyond-a-leaderboard"></a>

### 排行榜之外的三種角色

基準測試不只用於語言建模，也用於電腦視覺、推薦系統、機器人學和科學機器學習（[PDF 第 26 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=26)）。課程指出基準測試重要的三個理由（[PDF 第 27 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=27)）：

| 角色 | 它讓什麼成為可能 | 給代理人建構者的問題 |
| --- | --- | --- |
| **測量** | 在模型、提示詞與鷹架（scaffold）之間進行實證比較。 | 這項修改是否改善了被測量案例與行為上的表現？ |
| **方向** | 一組共享的問題，組織起整個領域的工作。 | 這個基準測試鼓勵我們改善哪些能力，又遺漏了哪些？ |
| **溝通** | 回報與比較結果的共同語言。 | 一個宣稱的進步，在兩個系統各自的評估條件下意義是否相同？ |

這些角色彼此相連。當其他人理解並能重現測量的條件時，測量才能用於溝通。一旦某個基準測試成為共同目標，它也會把工程與研究的心力導向它所包含的問題。

溝通的角色並不會自動讓排行榜上任兩個數字都可比較。任務版本、評分規則，以及系統執行時的條件仍然重要。第 3 部分與第 5 部分會透過評估協定（evaluation protocol）與值得信任的回報來發展這些要求。

**課堂問答。** 模型分數很低時該怎麼辦？先從檢查個別結果開始。如果基準測試揭露了真實的行為落差，軌跡可以幫助你決定要修改訓練資料，還是修改模型周圍的系統，例如它的提示詞或工具存取權限。如果失敗來自不切實際的任務設計，就要重新檢視評估本身。[問答，26:01](https://youtu.be/_iVIugwpiUI?t=1561)

<a id="goodharts-law-optimizing-the-measure-can-weaken-the-measurement"></a>

### 古德哈特定律：最佳化指標可能削弱測量

[PDF 第 28 頁的警告](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=28)是古德哈特定律（Goodhart's Law）：當一個測量成為最佳化目標時，它作為底層目標訊號的用處可能會降低。

投影片用作文評分來說明。如果長度是評分標準，寫作者就會被鼓勵寫出更長的文章；多出來的字不一定讓文章變好。在人們針對長度最佳化之前，長度也許和品質相關，但直接獎勵長度會改變產生這個測量的行為。

在代理人評估中，對應的區別是**提高回報的分數**與**提高預期的能力**。兩者可能一致，但指標可能遺漏要求，或獎勵捷徑。這與[獎勵駭客與代理目標](../concepts/reward-hacking-and-proxy-objectives.md)以及[第 12 講對成功軌跡的稽核](12-data-selection-and-quality.md#the-verification-horizon-a-pass-can-hide-a-shortcut)相關。

這個警告並不代表基準測試沒有用，也不代表任何分數提升都可疑。它要求我們檢查進步是否反映了預期的行為，特別是在針對該指標持續最佳化之後。基準測試既測量行為，也會圍繞其評分規則產生誘因。

**課堂問答。** 過度最佳化一個程式設計基準測試會是什麼樣子？講者舉的例子是生成的程式碼把許多操作包在範圍很廣的例外處理中。因為例外被壓下來，一次執行看起來可能很乾淨，即使底層的錯誤仍然發生。他也指出，在以程式設計為主的後訓練之後得到的進步，可能伴隨著指令遵循或瀏覽能力的下降。[問答，31:34](https://youtu.be/_iVIugwpiUI?t=1894)

<a id="practical-extension-choose-what-to-count-carefully"></a>

### 實務延伸：謹慎選擇要計算什麼

假設一個程式設計代理人依通過的測試數量得到獎勵。它可能加入許多瑣碎的測試來提高數量，而回報的 bug 仍未解決。檢查被要求的行為，和計算綠燈測試的數量，問的是不同的問題。這是投影片論點的示範性應用，不是課程回報的實驗。

同一個基準測試可能對一個狹義的主張仍然有用，卻無法支持更廣的主張。某類任務的分數應該被回報為該情境下的證據，其餘的要求則另外評估。

**要帶走的重點：** 基準測試支援實驗、給整個領域共享的問題，並讓結果可以溝通。它們的影響力也會產生最佳化分數的壓力。檢查指標獎勵的是什麼，以及有什麼證據把進步連結到你想改善的能力。

**學習檢核：** 一個基準測試獎勵以較少的工具呼叫完成任務。某個代理人的呼叫次數下降了，但它現在跳過一個必要的驗證步驟。哪個測量改善了？在稱這項修改為改善之前，還缺少什麼證據？這個基準測試可能如何影響未來的系統設計？

<a id="part-3-agent-benchmarks-task-definition-and-evaluation-protocol-pdf-pages-29-50"></a>

## 第 3 部分：代理人基準測試：任務定義與評估協定（PDF 第 29-50 頁）

<a id="from-grading-a-response-to-grading-an-interactive-attempt"></a>

### 從評分一個回應到評分一次互動式嘗試

代理人基準測試要求系統透過在環境中的行動與觀察來完成任務（[PDF 第 30-31 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=30)）。它的評估可以檢視產生的軌跡（trajectory）、提交的成果或最終的環境狀態，而不只是最後一則訊息。

由上而下閱讀 [PDF 第 31 頁的比較圖](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=31)：

- 任務提供目標與預期的交付成果。
- 代理人結合一個模型與一個鷹架，包括工具、提示詞和記憶。
- 行動會改變或檢視環境；觀察則為後續的行動提供資訊。
- 驗證器（verifier）檢查產生的狀態或成果，並在相關時檢查軌跡。

與文字回應評估的差別在於嘗試的範圍。代理人仍然可以用文字作為交付成果，例如 BrowseComp。要驗證一次資料庫更新，應檢查產生的資料庫狀態，而不是依賴代理人的最後一則訊息。關於呼叫、軌跡與結果的檢查，請見[評估工具使用](../concepts/evaluating-tool-use.md)。

[![回應評估為一個答案評分；互動式評估檢查代理人的交付成果或最終狀態，並在相關時檢查其軌跡。](../resources/lecture-13/response-vs-interactive-evaluation.svg)](../resources/lecture-13/response-vs-interactive-evaluation.svg)

*實務延伸：本 wiki 原創的插圖，呈現 [第 13 講 PDF 第 31 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=31)討論的評估範圍。這是說明性的整理，不是投影片圖片的重製。*

<a id="task-formulation-request-environment-and-verification"></a>

### 任務設計：請求、環境與驗證

[PDF 第 32-36 頁的框架](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=32)把**任務設計**（task formulation）與**評估協定**分開。任務設計指定三個組成部分：

| 組成部分 | 它回答的問題 | 依投影片框架的程式設計例子 |
| --- | --- | --- |
| **問題陳述** | 代理人應該完成什麼？應該交付什麼？ | 調查為什麼某個影片指令產生錯誤的解析度，並修復相關程式碼。 |
| **環境** | 代理人可以在哪裡行動？有哪些初始資源可用？ | 一個 repository，以及可透過終端機或其他介面使用的工具。 |
| **驗證** | 提交的成果如何評分？ | 依指定的評分規則執行測試、套用評分準則，或比較產生的成果。 |

這延伸了[第 11 講](11-what-data-do-agents-need.md#anatomy-of-a-task-and-environment)中「任務／環境／驗證器」的結構。[第 12 講](12-data-selection-and-quality.md#swe-bench-verified-can-a-correct-solution-fail-an-unfair-test)解釋了為什麼這些組成部分必須一致：即使環境正確運作，測試中隱藏的要求也可能讓測得的結果不公平。

[![任務設計指定請求、環境與驗證規則。評估協定指定代理人嘗試時的預算、設定、存取權限與彙整方式。](../resources/lecture-13/task-formulation-and-protocol.svg)](../resources/lecture-13/task-formulation-and-protocol.svg)

*實務延伸：本 wiki 原創的任務設計與協定插圖，依據 [第 13 講 PDF 第 32-37 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=33)的概念，包括第 33 頁的結構圖。版面與例子是我們自己的；這不是投影片圖片的重製。*

<a id="problem-statements-vary-in-how-much-they-specify"></a>

### 問題陳述指定的程度各不相同

[PDF 第 34 頁的光譜](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=34)對比了四種請求形式：

- **WebShop：** 明確的商品屬性與價格限制。
- **SWE-bench：** 寫給人類開發者的真實 bug 回報，需要調查 repository。
- **Tau-bench：** 使用者的目標有一部分藏在模擬使用者中，透過對話才揭露。
- **CodeClash：** 目標是提升一個程式碼庫的競賽表現，但不規定步驟。

開放式的目標把更多決定留給代理人。它仍然需要一個定義好的方式來評估結果。反過來說，需要釐清問題本身可以是任務的一部分，而不是初始互動失敗的證據。

<a id="environments-supply-more-than-an-interface"></a>

### 環境提供的不只是介面

[PDF 第 35 頁的環境光譜](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=35)涵蓋文字遊戲、模擬商店、自架網站、容器化的程式設計或終端機任務，一直到完整作業系統的虛擬機。

除了介面，起始資源也很重要：TextWorld 中的房間描述與物品欄、WebShop 中的商品目錄、WebArena 中的網站首頁、程式設計與終端機任務中的 repository 或 shell 工具，以及 OSWorld 中裝有應用程式的桌面。把這些全部稱為「工具使用」，會掩蓋代理人實際擁有的資訊與行動之間的差異。

這個光譜描述的是提供的情境。自架的網站副本或虛擬機支援與真實軟體互動，但並不能證明基準測試涵蓋了線上正式部署的每一種狀況。

<a id="verification-has-two-independent-axes"></a>

### 驗證有兩個獨立的軸

[PDF 第 36 頁的矩陣](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=36)把分數的形式與其比較對象分開：

| | 固定的參考或規則 | 相對比較 |
| --- | --- | --- |
| **二元結果** | BrowseComp 的答案比對；SWE-bench 與 Terminal-Bench 的測試；WebArena、OSWorld 與 tau-bench 的狀態檢查。 | CodeClash 中對上對手的勝負，彙整成 Elo 評分。 |
| **分級分數** | WebShop 依屬性符合程度給的部分分數；TextWorld 的遊戲得分；VendingBench 的最終淨值。 | AIRS-bench 以人類最先進基準線（baseline）正規化的表現。 |

這裡的**固定**指的是參考答案或評分規則，並不是說評估不需要執行任何東西。一個測試可以在執行程式碼的同時檢查固定的標準。**相對**表示比較取決於對手或基準線。二元的對戰結果也可以彙整成非二元的評分。

因此，不同的基準測試可以回報有用的結果，而不必把每個任務都簡化成相同的通過／失敗定義。結果分數也不會自動驗證達成結果的過程中的每一項限制。

<a id="evaluation-protocol-how-the-system-is-allowed-to-attempt-the-task"></a>

### 評估協定：系統被允許如何嘗試任務

任務設計並不能決定比較所需的所有條件。[PDF 第 37 頁的協定投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=37)提出這些問題：

| 協定選擇 | 必須指定什麼 |
| --- | --- |
| **嘗試次數** | 每個任務有幾次執行或推演（rollout）。 |
| **終止條件** | 執行是在代理人要求時結束，還是在回合數、時間或運算量達到上限時結束。 |
| **模型設定** | 例如推理強度與溫度等設定。 |
| **鷹架與存取權限** | 固定的執行框架（harness）或自備執行框架、允許的工具、網路存取，以及其他資源。 |
| **彙整與回報** | 多次嘗試如何變成回報的結果，以及是否包含成本、回合數與 token 數。 |

**停止條件**決定嘗試何時結束；**驗證器**決定成果如何評分。達到時間上限本身並不代表成功完成。同樣地，從多次嘗試中取最好的一次，與每個任務只評估一次嘗試，是不同的程序。

即使底層模型不變，這些設定也可能改變被評估系統的能力。請見[代理人執行框架設計](../concepts/agent-harness-design.md)與[推論時擴展](../concepts/inference-time-scaling.md)。第 5 部分會回到偏離協定與資源預算應如何回報的問題。

若想要一份區分任務設計、嘗試條件與停止規則的可重複使用參考，請見[基準測試任務與評估協定](../concepts/benchmark-tasks-and-evaluation-protocols.md)。

**課堂問答。** 基準測試應該固定執行框架嗎？共用的執行框架可以控制一個變異來源，但它的工具與互動設計可能比較適合某些模型。讓每個團隊自備執行框架，測量的則是使用者實際拿到的完整系統。同一個模型在不同執行框架下可能得到不同分數，所以讀者需要知道每個結果是由哪種設定產生的。[問答，46:16](https://youtu.be/_iVIugwpiUI?t=2776)

<a id="benchmark-case-studies"></a>

### 基準測試案例研究

接著課程把這個框架套用到十二個例子上（[PDF 第 38-50 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=38)）。表格依照投影片的順序；評分描述結合了案例研究的文字與上面的驗證矩陣。

| 基準測試 | 任務與環境 | 評估什麼 |
| --- | --- | --- |
| **TextWorld**（[第 39 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=39)） | 在程序生成的文字冒險遊戲中，透過閱讀描述與下指令完成任務。 | 以遊戲計分表示的進度。 |
| **ALFWorld**（[第 40 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=40)） | 透過對應到 3D 模擬器的文字遊戲互動執行家務任務，例如把一個乾淨的馬克杯放進咖啡機。 | 被要求的家務任務是否完成。 |
| **WebShop**（[第 41 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=41)） | 在模擬商店中搜尋並購買符合使用者需求的商品。 | 購買的商品與要求的屬性有多符合。 |
| **SWE-bench**（[第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=42)） | 解決 Python repository 中真實的 GitHub issue。 | 修復在評估測試上的結果。 |
| **WebArena**（[第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=43)） | 在自架的購物、論壇、GitLab 與地圖網站上完成網頁任務。 | 對產生狀態的結果檢查，而不只看最後的宣稱。 |
| **Tau-bench**（[第 44 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=44)） | 在遵守領域政策的同時，透過工具協助一位由 LLM 模擬的顧客。 | 最終資料庫狀態與任務目標狀態的比對。 |
| **Terminal-Bench**（[第 45 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=45)） | 在終端機中執行真實的工作流程，每個任務有專屬的 Docker 環境。 | 任務專屬的測試。投影片描述的是一個 89 個任務的集合；任務數量取決於基準測試版本。 |
| **OSWorld**（[第 46 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=46)） | 在完整的作業系統中跨應用程式完成桌面任務，以螢幕截圖作為觀察。 | 對產生的系統狀態進行檢查。 |
| **CodeClash**（[第 47 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=47)） | 在多回合錦標賽中改進程式碼庫，然後在程式競技場中對戰。 | 一對一對戰的結果，彙整成相對評分。 |
| **BrowseComp**（[第 48 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=48)） | 透過持續的網頁瀏覽找出冷門的事實。 | 答案正確性：很難找到，但一旦找到相對容易驗證。 |
| **VendingBench**（[第 49 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=49)） | 在許多天內經營一個模擬的販賣機事業，管理庫存、定價與供應商。 | 最終淨值。 |
| **AIRS-bench**（[第 50 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=50)） | 針對取自 ML 論文的 20 個研究任務進行實驗，不提供基準線程式碼。 | 相對於人類最先進基準線的表現。 |

這些例子涵蓋不同形式的困難：在結構化的世界中導航、理解既有的程式碼庫、引出使用者的目標、操作 GUI、搜尋證據，或管理長時間下的後果。它們的分數在各自的任務與協定中有意義；這張表並不是通用代理人能力的單一排名。

<a id="source-figures-how-the-benchmark-environments-work"></a>

### 來源圖：基準測試環境如何運作

以下圖片來自原始論文，也出現在課程中。每張裁切圖都連結到完整尺寸的圖片。它們說明任務設計與互動；上方的評分摘要則解釋每個基準測試測量哪些結果。

<a id="webshop-search-inspect-select-and-buy"></a>

#### WebShop：搜尋、檢視、選擇與購買

[![WebShop 圖 1：一則指令依序經過搜尋結果、商品細節、選項選擇與購買，並有 HTML 與文字兩種介面。](../resources/lecture-13/webshop-overview.png)](../resources/lecture-13/webshop-overview.png)

*Shunyu Yao 等人，[WebShop，圖 1，PDF 第 2 頁](https://arxiv.org/pdf/2207.01206v4#page=2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切，並在不透明的白色背景上點陣化；已移除圖說與周圍文字。出現在第 13 講 PDF 第 41 頁。*

<a id="swe-bench-verify-a-patch-with-repository-tests"></a>

#### SWE-bench：用 repository 測試驗證修補

[![SWE-bench 圖 1：一個 GitHub issue 與 repository 快照交給模型，模型產生一個修補，再以單元測試評估。](../resources/lecture-13/swe-bench-overview.png)](../resources/lecture-13/swe-bench-overview.png)

*Carlos E. Jimenez 等人，[SWE-bench，圖 1，PDF 第 1 頁](https://arxiv.org/pdf/2310.06770v3#page=1)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切，並在不透明的白色背景上點陣化；已移除圖說與周圍文字。出現在第 13 講 PDF 第 42 頁。*

<a id="tau-bench-follow-policy-while-helping-a-customer"></a>

#### Tau-bench：在協助顧客時遵守政策

[![Tau-bench 圖 1：代理人取得工具與領域政策，與模擬使用者互動，並透過讀取與更新資料庫紀錄處理一個航空公司的請求。](../resources/lecture-13/tau-bench-overview.png)](../resources/lecture-13/tau-bench-overview.png)

*Shunyu Yao 等人，[tau-bench，圖 1，PDF 第 2 頁](https://arxiv.org/pdf/2406.12045v1#page=2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切，並在不透明的白色背景上點陣化；已移除圖說與周圍文字。出現在第 13 講 PDF 第 44 頁。最終資料庫狀態的檢查已在上方筆記中說明；這張圖主要說明互動。*

<a id="terminal-bench-execute-and-test-inside-a-container"></a>

#### Terminal-Bench：在容器內執行與測試

[![Terminal-Bench 圖 2：一個任務包含說明、Dockerfile、測試與標準解答；代理人在容器中執行，再由測試檢查結果。](../resources/lecture-13/terminal-bench-overview.png)](../resources/lecture-13/terminal-bench-overview.png)

*Mike A. Merrill 等人，[Terminal-Bench，圖 2，PDF 第 3 頁](https://arxiv.org/pdf/2601.11868v1#page=3)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切，並在不透明的白色背景上點陣化；已移除圖說與周圍文字。出現在第 13 講 PDF 第 45 頁。標準解答（oracle solution）屬於基準測試規格的一部分，不是提供給代理人的答案。*

<a id="osworld-verify-work-across-desktop-applications"></a>

#### OSWorld：跨桌面應用程式驗證成果

[![OSWorld 圖 1：記帳與程式設計任務展示桌面互動，包括初始狀態設定、螢幕截圖與輸入行動，以及以執行為基礎的最終狀態評估。](../resources/lecture-13/osworld-overview.png)](../resources/lecture-13/osworld-overview.png)

*Tianbao Xie 等人，[OSWorld，圖 1，PDF 第 2 頁](https://arxiv.org/pdf/2404.07972v2#page=2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切，並在不透明的白色背景上點陣化；已移除圖說與周圍文字。出現在第 13 講 PDF 第 46 頁。*

<a id="codeclash-edit-compete-and-use-the-resulting-logs"></a>

#### CodeClash：編輯、對戰，並使用產生的紀錄

[![CodeClash 圖 1 錦標賽面板：兩個代理人編輯程式碼庫、在遊戲競技場中對戰、收到紀錄，並重複十五回合。](../resources/lecture-13/codeclash-overview.png)](../resources/lecture-13/codeclash-overview.png)

*John Yang 等人，[CodeClash，圖 1，左側錦標賽面板，PDF 第 2 頁](https://arxiv.org/pdf/2511.00839v2#page=2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文只裁切該面板，並在不透明的白色背景上點陣化；已省略競技場列表、圖說與周圍文字。這個錦標賽面板出現在第 13 講 PDF 第 47 頁。*

<a id="vending-bench-manage-a-business-over-a-long-horizon"></a>

#### Vending-Bench：長時間經營一個事業

[![Vending-Bench 圖 1：代理人使用遠端與販賣機工具，與電子郵件和採購模擬互動，並隨時間累積經營成果。](../resources/lecture-13/vending-bench-overview.png)](../resources/lecture-13/vending-bench-overview.png)

*Axel Backlund 與 Lukas Petersson，[Vending-Bench，圖 1，PDF 第 2 頁](https://arxiv.org/pdf/2502.15840v1#page=2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切，並在不透明的白色背景上點陣化；已移除圖說與周圍文字。出現在第 13 講 PDF 第 49 頁。雖然概覽圖列出了幾個追蹤的數值，課程強調的結果分數是最終淨值。*

<a id="practical-extension-compare-systems-under-the-same-conditions"></a>

### 實務延伸：在相同條件下比較系統

假設兩個程式設計系統用同樣的測試嘗試同一組 issue。一個系統每個 issue 只有一次嘗試和十分鐘；另一個有五次嘗試、更大的時間預算，以及挑選提交結果的機制。第二個系統較高的分數，證明的是它在擴充後設定下的表現。它並不能單獨證明它有更好的基礎模型或更好的提示詞。

這是協定框架的示範性應用。有用的比較會同時回報結果，以及讓結果成為可能的條件，包括挑選機制與其成本。

**要帶走的重點：** 把代理人基準測試描述成「任務設計加上評估協定」。說明請求、起始環境與評分規則，再指定嘗試次數、停止條件、模型設定、執行框架、存取權限與彙整方式。只有一個模型名稱和一個成功率百分比，評估的大部分內容仍然沒有定義。

**學習檢核：** 代理人說它修改了一筆訂單，但資料庫沒有變化。框架中的哪個部分會揭露這個失敗？如果兩個系統共用相同的任務與驗證器，但工具存取權限與嘗試預算不同，在比較它們的分數之前必須揭露什麼？

<a id="part-4-what-makes-a-benchmark-good-pdf-pages-51-62"></a>

## 第 4 部分：什麼讓基準測試成為好的基準測試？（PDF 第 51-62 頁）

<a id="seven-qualities-with-trade-offs"></a>

### 七種特質，以及彼此的取捨

[PDF 第 52-53 頁的概覽](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=52)把基準測試視為一種溝通方式，說明系統能做什麼、不能做什麼。它提出七種特質，同時指出這份清單並不完整，而且這些特質之間可能互相牽制：

| 特質 | 它對基準測試的要求 |
| --- | --- |
| **具挑戰性** | 揭露有意義的行為或能力落差，並留有進步空間。 |
| **自然** | 反映人們真正想完成的任務，而不是只為了讓任務變難而發明的難度。 |
| **具鑑別力** | 呈現被比較系統之間的差異。 |
| **容易執行** | 讓其他人能實際完成設定與執行，以便重現。 |
| **容易驗證** | 提供在操作上可用、對任務也有意義的評分。 |
| **可解讀** | 透過軌跡與證據，讓行為與失敗可以被檢視。 |
| **耐久** | 抵抗污染與評分捷徑，讓結果持續測量預期的能力。 |

這些特質是相對於基準測試的目的與被評估的系統而言。基準測試也是需要維護的軟體：隨著模型與可用資源改變，環境、評分器（grader）和任務集合都可能需要修訂。

<a id="challenging-natural-and-discriminative-answer-different-questions"></a>

### 具挑戰性、自然與具鑑別力回答的是不同問題

[PDF 第 54 頁的難度示意圖](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=54)顯示一個基準測試從低分逐漸走向飽和。它有用的區間，是在最佳分數接近上限之前，仍有足夠難度揭露落差的那段時間。這條曲線是概念示意，不是某個具名基準測試的實測軌跡。

**自然**問的是這些落差對預期用途是否重要。[PDF 第 55 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=55)把修復真實的 GitHub issue、依政策更改航班，或接續未完成的程式設計工作，與刻意設計的謎題做對比。人為設計的任務仍然可以隔離出有用的能力；重點是說清楚它測量什麼，而不是假設光是困難就能代表真實工作。

**口頭說明。** 講者把自然性的問題套用到他自己的 CodeClash 研究上。寫出一個更強的 BattleSnake 機器人，可以揭露代理人如何透過競爭改進程式碼。若要把這個結果當作日常程式設計工作的證據，基準測試設計者仍需要解釋哪些能力可以轉移。[錄影，1:14:16](https://youtu.be/_iVIugwpiUI?t=4456)

**鑑別力**問的是基準測試能否區分我們關心的系統。[PDF 第 56 頁的示意圖](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=56)對比了分數緊密聚集與排名較分散的情況。一個所有系統都失敗的任務集合可能很有挑戰性，卻無助於在它們之間做選擇。一個所有系統都成功的集合，則有相對應的天花板問題。第 5 部分會補上解讀表面分數差異所需的不確定性與回報方式。

<a id="easy-to-run-is-part-of-making-results-usable"></a>

### 容易執行是讓結果可用的一部分

[PDF 第 57 頁的設定指引](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=57)建議讓基準測試用越少指令就能執行越好，最理想是一個指令。它特別要求：

- 一個處理所有必要步驟的設定腳本。
- 明確的系統需求。
- 透過命令列介面提供設定選項，而不是要求修改原始碼。

這關係到重現評估所需的工夫，而不是讓任務對代理人來說變簡單。清楚的設定也有助於區分系統的任務失敗與基準測試的安裝問題。

**口頭說明。** 講者回憶早期的 SWE-bench 驗證很慢。一次執行可能涉及數百個實例，每個實例都有自己的測試套件，而且平行執行的支援有限。即使入口指令很簡單，驗證的執行時間也會影響其他人多常能使用這個基準測試。[錄影，1:16:37](https://youtu.be/_iVIugwpiUI?t=4597)

<a id="easy-to-verify-requires-a-useful-measurement"></a>

### 容易驗證需要有用的測量

[PDF 第 58 頁的電視節目例子](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=58)問的是如何評估一個困難而自然的請求：寫出一部好節目。它比較了三種不完美的選擇：

| 評分方式 | 它測量什麼 | 投影片強調的限制 |
| --- | --- | --- |
| **以 LM 擔任評審** | 模型依評分準則對劇本的評估。 | 可能偏好長度或自己的風格、可能被鑽漏洞，並隨提示詞或評審而變動。 |
| **上線評估** | 播出後的評分、收視或觀眾留存。 | 行銷會干擾結果、每次播出提供的觀察有限，而且回饋要好幾個月。 |
| **經驗法則或代理指標** | 獎項或影評分數。 | 主觀且評審群體小、得獎者稀少，而且結果延遲。 |

**評分準則**（rubric）陳述評分所用的標準。**干擾因素**（confound）是另一個可能影響觀察結果的因素，讓我們難以把分數歸因於想測量的能力。在這個例子中，強力的行銷活動可能獨立於劇本品質影響收視。

這裡的教訓不是某一種評分器普遍最好。驗證必須可以執行，並對期望的結果提供有用的證據。把一個薄弱的代理指標自動化，解決了執行問題，卻不一定解決測量問題。請見[獎勵駭客與代理目標](../concepts/reward-hacking-and-proxy-objectives.md)。

<a id="interpretable-diagnose-what-happened"></a>

### 可解讀：診斷發生了什麼事

[PDF 第 59 頁的軌跡例子](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=59)呈現的不只是最終失敗：代理人讀了一個 issue、找到一個檔案、編輯了錯誤的函式、看到一個失敗的測試，卻仍然提交。這些中間行動有助於區分定位錯誤與未能回應驗證回饋這兩種失敗。

可解讀的基準測試讓這類分析成為可能。最終分數指出被測量的結果；軌跡則提供調查原因的證據。單純被記錄下來的解釋，並不能證明該解釋是正確的。關於軌跡與結果為何能互補，請見[評估工具使用](../concepts/evaluating-tool-use.md)。

<a id="durable-preserve-what-the-score-means"></a>

### 耐久：保留分數的意義

[PDF 第 60 頁的耐久性投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=60)強調污染與鑽漏洞。它提出三種對策：

- **私有測試集：** 保留部分評估不公開，例如投影片中 HLE 的例子。
- **更新任務：** 在訓練截止日之後加入新任務，例子有 SWE-bench-Live 與 LiveCodeBench。
- **穩健的評分器：** 堵住捷徑並強化檢查，例子是 SWE-bench Verified。

這些對策處理的是不同的風險；沒有一種能自動證明基準測試沒有污染或無法被鑽漏洞。把任務保持私有，也可能與獨立檢視和重現產生衝突。目標是維持測得分數與所宣稱能力之間有意義的關係。請見[評估污染與評估覺察](../concepts/evaluation-contamination-and-awareness.md)。

**口頭說明。** DeepSWE 說明了另一種做法。講者描述了委託專家撰寫新的 issue，而不是蒐集既有的公開 issue 與修復。這降低了確切任務在發布前就已被看過的機率。一旦任務公開，未來的訓練與調校仍可能把它們帶進模型的資料中。[錄影，1:19:27](https://youtu.be/_iVIugwpiUI?t=4767)

<a id="benchmark-lifecycle-propose-adapt-saturate-replace"></a>

### 基準測試的生命週期：提出、調整、飽和、取代

[PDF 第 61 頁的生命週期](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=61)描述評估如何隨能力提升而改變。它的範例序列如下：

| 領域 | 課程中呈現的序列 |
| --- | --- |
| 考試 | MMLU 到 MMLU-Pro 到 GPQA 到 HLE。 |
| 數學 | GSM8K 到 MATH 到 AIME 到 FrontierMath。 |
| 對話 | MT-Bench 到長度控制的 AlpacaEval 到 Arena-Hard。 |
| 程式設計 | SWE-bench Verified 到 Multilingual 到 Pro 到 DeepSWE。 |
| 電腦／網頁使用 | WebShop 到 WebArena 到 OSWorld 到 BrowseComp。 |
| 終端機 | Terminal-Bench 1.0 到 2.1 到 4.0。 |
| 工具使用／客服 | ToolEmu 到 tau-bench 到 tau-squared-bench。 |

請把這些讀成課程中評估目標演進的例子，而不是宣稱每一項都是直接的版本升級，或讓前一項變得無用。有些改變的是領域、介面或評分的問題。一個已飽和的基準測試，對較弱的模型或某個特定的回歸檢查可能仍然有意義，即使它已無法區分最前沿的系統。

[PDF 第 62 頁的檢核清單](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=62)把七種特質轉成審查問題：還有進步空間嗎？這項工作重要嗎？它能區分系統嗎？別人能執行並驗證它嗎？失敗能被診斷嗎？分數能抵抗捷徑嗎？

若想要可重複使用的檢核清單，以及基準測試鑑別力與訓練任務難度之間的區別，請見[基準測試的品質與生命週期](../concepts/benchmark-quality-and-lifecycle.md)。

**要帶走的重點：** 好的基準測試需要有用的任務、有意義的評分，以及讓他人能實際執行與檢視的途徑。光有難度是不夠的。隨著系統進步要重新檢視這些特質，同時讓基準測試的預期用途保持明確。

**學習檢核：** 在一個非常困難的基準測試上，每個模型的分數都接近零。這告訴你關於難度的什麼？關於鑑別力或真實性，又留下哪些未解的問題？如果用自動評審取代緩慢的人工評估，讓基準測試更容易執行，那麼關於驗證品質仍然必須檢查什麼？

<a id="part-5-what-makes-a-score-trustworthy-pdf-pages-63-71"></a>

## 第 5 部分：什麼讓分數值得信任？（PDF 第 63-71 頁）

<a id="benchmark-quality-and-score-trustworthiness-are-separate"></a>

### 基準測試品質與分數可信度是兩回事

[PDF 第 64 頁的區分](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=64)把重點從設計有用的任務，轉到負責任地執行與回報評估。如果各系統拿到不同的資源、設定被省略，或只回報有利的執行結果，即使是設計良好的基準測試，也可能產生誤導性的比較。

課程以四種特質組織值得信任的回報：**公平、可重現、透明與誠實**。這些建立在第 3 部分的評估協定之上，而不是取代第 4 部分的基準測試設計要求。

[![四項回報檢查：公平的比較條件、可重現的固定版本設定、透明的不確定性與資源使用，以及誠實地把測試與調校、挑選分開。](../resources/lecture-13/trustworthy-score.svg)](../resources/lecture-13/trustworthy-score.svg)

*實務延伸：本 wiki 原創的插圖，呈現 [第 13 講 PDF 第 64 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=64)的四種回報特質，細節取自第 65-69 頁。這是說明性的整理，不是投影片圖片的重製。*

<a id="fair-compare-under-the-specified-protocol"></a>

### 公平：在指定的協定下比較

[PDF 第 65 頁的公平性投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=65)要求評估者符合基準測試的鷹架與工具、回合／時間／成本預算、模型設定、每個任務的嘗試次數，以及網路／資源存取。如果某個系統有所偏離，要說明如何偏離以及為什麼。

這裡的**公平**指的是評估條件的可比較性。它並不是關於人口群體公平性，或「公平的 AI」的其他各種意義。自備執行框架的基準測試可以刻意比較完整的系統；固定執行框架的基準測試問的是另一個問題。重要的是遵守宣告的比較方式，並讓差異清楚可見。

舉例來說，額外的瀏覽存取、更大的推理預算或更多嘗試次數，都可以是正當的設計選擇。但在這些條件下得到、卻未加說明的分數，不應被當成與缺少這些條件的系統之間的對照比較。

<a id="reproducible-record-the-exact-setup"></a>

### 可重現：記錄確切的設定

[PDF 第 66 頁的可重現性投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=66)說明要固定模型快照、推理強度、溫度、執行框架版本、資料集版本、容器映像摘要（digest）與亂數種子。[PDF 第 69 頁的檢核清單](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=69)明確要求固定並記錄版本。

**固定版本**（pinning）是指認出一個特定版本，而不是使用像「latest」這樣會變動的名稱。容器映像摘要識別特定的映像內容；資料集版本識別使用的是哪一個任務集合。這些細節有助於區分「系統改變了」與「測試設定改變了」。

**實務延伸：** 記錄亂數種子與設定可以提升可追溯性，但不保證每次重跑時模型輸出逐位元相同，或環境行為完全一致。除了設定之外，也要回報重複執行的程序與觀察到的變異。可重現性要求的是足夠的細節來重建實驗並評估其結果，而不是承諾隨機系統永遠不會變動。

<a id="transparent-show-uncertainty-and-resource-use"></a>

### 透明：呈現不確定性與資源使用

[PDF 第 67 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=67)對比了一個只有標題排名的報告與一個內容更豐富的報告：

| 投影片中的系統 | pass@1 | 回報的區間 | 每個任務的成本 | 輸出 token 數 | 步數 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `claude-fable-5 [max]` | 70% | +/-4% | $21.63 | 119k | 88 |
| `gpt-5.5 [xhigh]` | 67% | +/-6% | $7.23 | 46k | 82 |

投影片註明這是 2026 年 7 月 DeepSWE 排行榜的例子，每個任務執行四次，並使用 mini-SWE-agent 執行框架。這些是課程中顯示的數字，不是目前的排行榜報告。如果只看第一欄分數，70% 看起來比 67% 好。區間以及大約三倍的成本差異，讓這個決定不再那麼直接。

**信賴區間**（confidence interval）表達的是在建構它的方法下的統計不確定性。投影片把這些區間標為 CI，但沒有在此說明信賴水準或計算方式。**實務延伸：** 單憑區間是否重疊，並不是系統間差異的正式檢定。顯著性的主張需要底層的評估設計與適當的比較方式；投影片的重點是，三個百分點的差距不應在缺少不確定性與成本資訊的情況下解讀。

透明也包括執行次數、設定與被排除的任務（[PDF 第 69 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=69)）。排除任務可能改變分母，以及哪些任務類型仍留在結果中。回報這些資訊，讓讀者能理解分數涵蓋了什麼。

關於如何把分數與其區間、重複執行程序和資源使用一起解讀，請見[評估的不確定性與成本](../concepts/evaluation-uncertainty-and-cost.md)。

<a id="honest-keep-testing-distinct-from-optimization"></a>

### 誠實：讓測試與最佳化保持分開

[PDF 第 68 頁的誠實性投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=68)給出三條規則：

1. **不要在測試集上調校。** 反覆根據測試回饋修改系統，會把這些回饋變成最佳化訊號。投影片引用 2015 年 ImageNet 競賽中過多的測試提交作為警示。
2. **不要挑選執行結果。** 在多次嘗試後挑出最幸運的結果，並把它當作單次嘗試的表現來回報，會誤導讀者對程序的理解。
3. **發布你評估過的系統。** 一個專為排行榜打造的變體，和另一個實際發布的實作，除非明確說明兩者的區別，否則無法支持同一個表現主張。

前兩項是不同的問題：調校是讓系統適應測試回饋；挑選結果則是選出有利的結果，卻沒有如實回報取樣或彙整程序。兩者都會削弱保留測試（held-out）結果的解讀。請見[評估污染與評估覺察](../concepts/evaluation-contamination-and-awareness.md)。

**實務延伸：重複執行本身並不是挑選結果。** 重複執行一個任務可以估計單次嘗試的成功率及其不確定性，就像投影片中每個任務執行四次的例子。問題在於只保留最好的結果，卻把它標示為 pass@1。請說明結果是彙整獨立的嘗試，還是只要多次嘗試中任一次成功就算成功。這是不同的測量。

<a id="a-reporting-checklist"></a>

### 回報檢核清單

[PDF 第 69 頁的檢核清單](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=69)可以讀成四個問題：

| 特質 | 報告應該清楚說明什麼 |
| --- | --- |
| **公平** | 遵循了哪個協定？引入了哪些執行框架、預算、設定或存取權限上的差異？ |
| **可重現** | 評估的是哪些模型、執行框架、資料集與環境版本？ |
| **透明** | 執行了幾次、如何彙整、觀察到什麼不確定性與成本，以及排除了哪些任務？ |
| **誠實** | 測試回饋是否未被用於調校？執行結果是否未經挑選就回報？發布的系統是否與評估的系統相符？ |

<a id="lecture-summary-what-a-score-lets-us-claim"></a>

### 課程總結：一個分數讓我們能主張什麼

若想要一份可重複使用的實驗回報參考，請見[可重現且誠實的評估](../concepts/reproducible-and-honest-evaluation.md)。

[PDF 第 71 頁的最後總結](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=71)回到改進代理人時對測量的需求。基準測試定義問題陳述、環境與評分指標；協定定義系統如何嘗試該基準測試。這些部分決定了回報的分數測量的是什麼。

課程也強調，沒有單一評估能涵蓋所有能力。程式設計的結果、網頁任務的結果與客服的結果提供的是不同的證據。廣泛的能力主張需要一系列基準測試，而不是把一個排行榜當作系統的完整描述。

**要帶走的重點：** 回報分數時，一併回報任務與協定。固定設定版本、揭露資源與排除項目、量化變異，並把被評估的系統與之後的任何修改區分開來。值得信任的分數支持的是一個有範圍的主張，範圍就是實際測試過的條件。

**學習檢核：** 你把每個任務執行十次，只保留最成功的結果，然後回報 pass@1。哪裡有誤導？你會如何改用重複執行來估計單次嘗試的表現？如果一個較高的分數每個任務要花三倍的成本，而且不確定性區間互相重疊，在選擇那個系統之前，你會要求哪些額外證據？

<a id="practice-connections"></a>

## 實務連結

**實務延伸：** 這些第一手經驗把基準測試設計的問題連結到特定領域的評估；它們不是課程中的基準測試結果。

| 課程概念 | 案例與證據 | 帶進你自己系統的問題 |
| --- | --- | --- |
| 讓請求、環境與驗證規則保持一致。 | [擷取分數與變動的標準答案](../field-notes/extraction-scores-and-changing-ground-truth.md)：預期值取決於不同的來源與業務規則；提出的審查格式尚未經過測試。 | 你的參考答案是否需要代理人的任務中沒有提供的資訊或慣例？ |
| 說明每個分數涵蓋了什麼。 | [測試非確定性的代理人](../field-notes/testing-non-deterministic-agents.md)：呼叫與軌跡指標存在，卻缺少最終狀態檢查；部分分數的門檻也可能讓錯誤的參數通過。 | 有什麼錯誤的結果仍可能通過你的彙整分數？哪一項獨立的檢查能偵測到它？ |

接著閱讀[檢查與結果](../STUDY_GUIDE.md#checks-and-outcomes)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture13.pdf
[lecture-video]: https://www.youtube.com/watch?v=_iVIugwpiUI
