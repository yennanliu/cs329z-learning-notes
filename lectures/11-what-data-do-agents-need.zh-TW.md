<!-- translated-from: lectures/11-what-data-do-agents-need.md @ dc9ec6d6c5f8ee45acd9157d9b4c6e261a028bf0 -->
<a id="lecture-11-what-data-do-agents-need"></a>

# 第 11 講：代理人需要什麼資料？

**課程資料：**[第 11 講投影片][lecture-slides] | [課堂錄影][lecture-video] | [課程時程](https://cs329z.stanford.edu/)

**閱讀時間：** 約 50 分鐘。**建議先讀：**[第 2 講第 3 部分：語言模型訓練](02-llms-for-builders.md#part-3-language-model-training-slides-92-118)與[第 9 講第 3 部分：權重最佳化](09-optimization.md#part-3-weight-optimization-pdf-pages-70-104)。

八個學習部分依照 [PDF 第 3 頁的課程路線圖](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=3)安排：動機、代理人資料的類型、五種蒐集或產生資料的方法，以及代理人資料會意外教給模型什麼。五個資料來源的部分屬於課程中較大的「Where does Agent Data come from?」（代理人資料從哪裡來？）段落。下方八個部分皆已撰寫完成。

相關閱讀：[第 2 講：給建構者的 LLM 入門](02-llms-for-builders.md)；[第 9 講：最佳化](09-optimization.md)；[訓練階段](../concepts/training-stages.md)。

第 11 講概念導讀：[軌跡與損失遮罩](../concepts/agent-trajectories-and-loss-masking.md)；[合成示範與資料來源追溯](../concepts/synthetic-demonstrations-and-data-provenance.md)；[可驗證的任務與環境合成](../concepts/verifiable-tasks-and-environment-synthesis.md)；[使用者與環境模擬](../concepts/user-and-environment-simulation.md)；[獎勵駭客與代理目標](../concepts/reward-hacking-and-proxy-objectives.md)；[評估污染與評估覺察](../concepts/evaluation-contamination-and-awareness.md)。

<details>
<summary>本頁如何引用來源</summary>

錄影標題寫的是「Lecture 10」。本筆記依照課程投影片的編號。

下方的投影片連結使用 PDF 頁碼。

</details>

<a id="part-1-motivation-pdf-pages-4-11"></a>

## 第 1 部分：動機（PDF 第 4-11 頁）

<a id="why-devote-a-lecture-to-data"></a>

### 為什麼要用一整堂課來談資料？

本講把焦點轉向讓語言模型本身更擅長代理人任務，而資料是主要的槓桿（[PDF 第 5 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=5)）。接下來的投影片強調訓練資料的重要性與商業價值（[PDF 第 6-7 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=6)）。對代理人建構者來說，核心問題是：什麼樣的經驗，能教會模型在我們實際使用它的情境中有效行動？

這與先前的[最佳化課程](09-optimization.md)互補，那一講同時涵蓋上下文最佳化與權重最佳化。修改提示詞、技能（skills）或編排，可以在不改變模型權重的情況下改善系統。用資料訓練模型，則會改變模型學到的行為。這些方法可以結合使用；這個區分幫助我們辨認被改善的究竟是什麼。

<a id="two-complementary-resources-demonstrations-and-places-to-practice"></a>

### 兩種互補的資源：示範與練習場所

[PDF 第 8 頁的訓練階段圖](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=8)介紹了兩種資源，第 2 部分會更精確地定義：

- **對話或示範（demonstrations）：** 可供學習的行為紀錄範例。對代理人而言，一段示範可以包含一連串的工具呼叫與觀察，而不只是最後寫出的答案。
- **環境（environments）：** 代理人可以嘗試任務、觀察後果，並獲得成功與否回饋的場所。

一個直觀的比喻是：看一道寫好解答的例題，相對於擁有一個能自己動手嘗試的練習環境。記錄下來的示範支援模仿式學習；環境則支援產生新的嘗試，並從結果中學習。環境也可以產生軌跡，之後再挑選出來用於監督式微調，所以這兩種資源是相互連結的，而非互斥。

投影片把網際網路文字、對話與環境，分別與預訓練、監督式微調／人類回饋訓練，以及強化學習並列。請把這當作入門的框架，而不是把每種資料來源專屬地分配給某個訓練階段。第 2 部分會解釋軌跡、環境、SFT 與 RL 之間的關聯。

<a id="reading-about-a-task-versus-interacting-with-it"></a>

### 閱讀關於任務的內容 vs. 與任務互動

[PDF 第 9 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=9)對照了一則關於 Python 錯誤的線上問答，以及一個在程式碼環境中工作的代理人。

| 一般文字範例 | 互動式任務範例 |
| --- | --- |
| 有人描述一個錯誤，另一個人提供解釋或建議的修正方式。 | 代理人搜尋程式碼、執行測試、觀察到失敗、修改程式碼，再次執行測試。 |
| 提供關於問題的資訊與一個可能的答案。 | 還呈現了中間的行動、觀察，以及嘗試修正後的結果。 |

模型可能知道如何描述除錯，卻仍需要經驗來選擇有用的行動，以及回應工具回傳的內容。互動式任務呈現了行動與其後果之間的關係，包括提議的解法是否真的有效。一般文字提供有用的知識；代理人資料則補上涉及行動與回饋的範例與練習。

<a id="does-a-stronger-base-model-make-the-data-unimportant"></a>

### 更強的基礎模型會讓資料變得不重要嗎？

[PDF 第 10 頁的 OpenThoughts-Agent 圖](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=10)比較了不同規模的後訓練資料集，並針對不同的基礎模型大小與執行框架（harness）設定分別畫出曲線。在固定的基礎模型下，用於後訓練的資料集可能大幅影響基準測試表現，即使軌跡數量相當也是如此。

閱讀這張圖時，請比較同一模型大小、在相同水平位置上的曲線。橫軸是資料集大小；縱軸是測得的表現。單靠軌跡數量的多寡，無法解釋曲線之間的所有差異。這個例子促使我們注意要使用哪些資料，同時也要留意模型與執行框架的差異。它並不代表某個資料集對所有任務都是最好的。

**口頭說明。** 紫色的 SERA 曲線是讓訓練資料與目標任務相匹配的一個例子。它的訓練範例聚焦在儲存庫的 issue 修復，與比較中使用的 SWE-bench 任務非常相似。若團隊要針對更廣泛的任務進行訓練，選擇資料組合的理由就會不同。[錄影，12:38](https://youtu.be/HbgZFwWj4vY?t=758)

<a id="what-this-lecture-covers-next"></a>

### 本講接下來涵蓋的內容

[PDF 第 11 頁列出的範圍](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=11)是：代理人資料長什麼樣子、從哪裡來，以及它可能意外教給模型哪些不良行為。挑選要用哪些軌跡與環境來訓練，則是下一講的重點。

<a id="practical-extension-loading-a-skill-is-different-from-training-on-experience"></a>

### 實務延伸：載入技能不同於從經驗中訓練

載入一個技能會改變本次執行的上下文；它本身並不會更新模型權重。保存請求、指令版本、工具呼叫與結果、建議，以及經過審查的修正，可以為範例或評估案例提供素材。要把這些紀錄用於模型訓練，還需要進一步的整理（curation）與訓練程序。這是一個實務上的區分，而不是投影片中的訓練結果。

**要記住的重點：** 有用的代理人資料會捕捉行為與後果。示範展現任務可以如何完成；環境提供嘗試任務並觀察結果的機會。下一部分會定義軌跡與訓練環境的組成元素。

**學習檢核：** 你手上有 (a) 一篇說明如何修正某個 bug 的文章，(b) 一段記錄下來的搜尋、編輯與測試結果序列，以及 (c) 一個含有 bug 與測試、可以執行的儲存庫。哪一個提供示範？哪一個提供練習場所？代理人能從它們學到哪些單靠文章可能無法呈現的東西？

<a id="part-2-types-of-agent-data-pdf-pages-12-18"></a>

## 第 2 部分：代理人資料的類型（PDF 第 12-18 頁）

<a id="a-record-of-an-attempt-versus-a-setup-for-attempting-tasks"></a>

### 一次嘗試的紀錄 vs. 用來嘗試任務的設定

[PDF 第 13 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=13)區分了第 1 部分介紹的兩種資源：

| 資源 | 包含的內容 | 如何支援訓練 |
| --- | --- | --- |
| **軌跡（trajectory）**，也稱為 trace | 代理人在解決任務時，所產生的輸出、行動與觀察的紀錄序列。 | 挑選示範，透過監督式微調（SFT）訓練模型模仿它們的輸出。 |
| **任務與環境** | 一個要執行的任務、一個可以行動的情境，以及一個檢查是否成功的機制。 | 讓代理人嘗試任務，並將產生的獎勵用於強化學習（RL）。這些執行也可以提供 SFT 示範。 |

**推演（rollout）** 是讓代理人在某個任務上執行所做的一次嘗試。它記錄下來的軌跡告訴我們那次嘗試發生了什麼事。環境讓嘗試成為可能；軌跡則記錄其中一次嘗試。我們可以對同一個任務執行不只一次，並得到不同的軌跡。

<a id="anatomy-of-a-trajectory-what-is-the-model-learning-to-predict"></a>

### 軌跡的剖析：模型在學習預測什麼？

[PDF 第 14 頁的範例](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=14)記錄了一個程式開發代理人搜尋某個函式、編輯檔案、執行重現腳本，並提交成果的過程。這份紀錄包含幾種訊息角色：

| 訊息 | 在此範例訓練設定中的角色 |
| --- | --- |
| **System** | 指令與可用的工具；作為上下文提供。 |
| **User** | 要解決的 issue；作為上下文提供。 |
| **Agent** | 要學習產生的輸出，包括（若有的話）記錄下來的推理，以及命令或工具呼叫等行動。 |
| **Tool** | 執行行動後回傳的觀察；作為後續代理人輸出的上下文。 |

投影片中的**損失遮罩（loss mask）** 標示出哪些部分會計入訓練目標。遮罩是一種選擇器：在這裡，代理人輸出的 token 會計入損失，而系統、使用者與工具的 token 不會直接作為預測目標。

對初學者來說，可以想像在每次代理人回應之前，把一次記錄下來的執行暫停。給定前面的指令、任務、行動與工具結果，訓練要求模型預測示範中的回應。若模型給示範中的 token 很低的機率，就會產生較大的損失；訓練會調整權重，讓這些目標 token 更有可能出現。這是監督式的預測損失，而不是因為解決任務而從環境獲得的獎勵。

**把工具輸出遮罩掉，是否代表模型會忽略它？** 不會。模型在預測下一個行動時，仍會把這些輸出當作上下文來讀取。遮罩的意思是，我們不直接訓練模型把工具的輸出當作自己的回應來重現。這描述的是投影片所示的設定；其他訓練方法可以選擇不同的遮罩。

投影片也指出，周圍的系統決定了行動的格式：函式呼叫、ReAct 文字，或可執行的程式碼。因此，一條軌跡是透過特定的執行框架介面來示範行為的。第 8 部分會再回到這個風險：模型在學會有用的任務技能時，也一併學到了特定於介面的習慣。

<a id="anatomy-of-a-task-and-environment"></a>

### 任務與環境的剖析

[PDF 第 15 頁的圖](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=15)追蹤了從問題陳述到經過評分的提交的整個工作過程：

| 組成元素 | 提供的內容 | 投影片中的例子 |
| --- | --- | --- |
| **問題陳述** | 所要求的結果與相關的起始資訊。 | 某支影片的輸出解析度錯誤；調查一個可能的參數解析 bug。 |
| **沙箱或環境** | 代理人可以發出行動並接收觀察的地方。 | 終端機、瀏覽器、模擬器，或真實世界的情境。 |
| **提交** | 代理人產出的工作成果。 | 一份提議的程式碼修改。 |
| **驗證** | 用來評判工作成果的程序。 | 單元／端對端測試、評分準則（rubric），或偏好。 |

問題陳述告訴代理人要做什麼；環境讓它能工作；驗證則對結果提供判斷。單一個儲存庫並不能同時提供這三者。要把它當作訓練任務，我們還需要任務定義，以及評估嘗試的方法。

<a id="where-does-the-rl-reward-come-from"></a>

### RL 的獎勵從哪裡來？

[PDF 第 16 頁的光譜](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=16)呈現了四種回饋來源：

| 回饋來源 | 投影片如何描述 | 訊號表達的內容 |
| --- | --- | --- |
| **程式碼測試** | 執行確定性的檢查。 | 提交是否符合受測的條件。 |
| **評分準則** | 由人或模型對照檢查清單。 | 是否滿足指定的標準。 |
| **以語言模型擔任評審（LM-as-a-judge）** | 在這個例子中，由模型比較並排序解法。 | 模型對它們相對品質的判斷。 |
| **人類偏好** | 由人選出較好的答案。 | 人們偏好哪個結果。 |

本講把這描述為一種取捨：從可靠但狹窄的檢查，走向較廣泛但較模糊的判斷。確定性測試可能讓某些需求未被測到；較廣泛的判斷則帶來它們自己的不確定性。這些類別可能重疊：語言模型評審也可以套用評分準則。後面的評估課程會更詳細地探討獎勵與評審的設計。

投影片非正式地把預測正確行動稱為 SFT 的「獎勵」。更精確地說，SFT 是在示範輸出上最小化預測損失。RL 則使用評估嘗試所得到的獎勵，再用這個訊號更新策略（policy）。[最佳化課程](09-optimization.md)更詳細地介紹了這些訓練方法。

<a id="the-same-environment-can-supply-sft-and-rl-data"></a>

### 同一個環境可以同時提供 SFT 與 RL 資料

[PDF 第 17 頁的分支圖](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=17)把這兩種資源連結起來：

1. 在環境中執行代理人，產生許多推演。
2. **SFT 路線：** 把產生的軌跡整理成示範，再訓練模型模仿保留下來的輸出。
3. **RL 路線：** 為嘗試評分，並使用獎勵把策略更新為表現更好的行為。

差別在於我們如何使用這些經驗。SFT 提供示範輸出作為目標；RL 則提供對嘗試的回饋。蒐集一條軌跡本身，並不意味著要採用任何一種訓練。

<a id="how-much-data-is-involved"></a>

### 涉及多少資料？

[PDF 第 18 頁的 DeepSeek 例子](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=18)報告了 V3 使用 14.8 兆個預訓練 token 與 150 萬筆 SFT 範例，以及 V3.2 使用 85,000 個 RL 任務提示詞。投影片另外比較了 V3 的訓練算力，並指出 V3.2 的後訓練預算比例有所提高。

這些數字使用不同的單位，也涵蓋不同的模型版本。token 是文字的單位，一筆 SFT 範例可能包含許多 token，而一個 RL 任務提示詞可以產生許多推演。我們不能把這些數量解讀為可以直接比較的資料集大小，也不能只從提示詞的數量推論訓練成本。本講把它們當作已公開的例子來呈現，而不是適用於每個代理人的標準配方。

**要記住的重點：** 軌跡記錄一次嘗試；任務與環境讓代理人能進行嘗試並獲得回饋。同一個環境可以為 SFT 產生示範，也可以為 RL 產生經過評分的推演。在圖示的 SFT 設定中，代理人的輸出是預測目標，而工具結果仍然是重要的上下文。

**學習檢核：** 你讓一個程式開發代理人在一個附有測試的儲存庫任務上執行 100 次。如果你保留成功的軌跡，並訓練它預測其中代理人的輸出，你用的是哪一條訓練路線？如果你改用測試得出的獎勵來更新策略，那又是哪一條路線？在第一種設定中，為什麼即使工具結果的 token 已從損失中遮罩掉，仍應保留在上下文中？

<a id="part-3-human-demonstrations-pdf-pages-19-28"></a>

## 第 3 部分：人類示範（PDF 第 19-28 頁）

<a id="comparing-sources-of-agent-data"></a>

### 比較代理人資料的來源

本講接著轉向大規模蒐集任務、環境與軌跡。[PDF 第 20 頁的引言](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=20)要我們沿著三個面向比較每種方法：

| 面向 | 要問的問題 |
| --- | --- |
| **成本** | 產生可用的範例需要多少人力與其他資源？ |
| **真實性** | 任務與互動和預期的使用情境有多接近？ |
| **可擴展性** | 蒐集工作能多容易地擴展到更多任務與領域？ |

第一種方法是人類示範：由一個人執行任務，同時由記錄器捕捉互動過程。後面的部分會介紹挖掘既有產出物、合成軌跡與任務，以及模擬使用者或環境。本講的合成例子是以軌跡優先的順序出現：先介紹合成軌跡，再介紹合成任務與環境。

<a id="from-a-human-interaction-to-a-training-example"></a>

### 從一次人類互動到一筆訓練範例

[PDF 第 22 頁的蒐集流程](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=22)有五個步驟：

| 步驟 | 做了什麼 | 為什麼重要 |
| --- | --- | --- |
| **定義** | 為真實的網站或應用程式撰寫任務目標。 | 紀錄需要一個目標，行動才有意義。 |
| **執行** | 由標註人員手動完成任務。 | 提供一種完成任務的示範方式。 |
| **記錄** | 捕捉畫面狀態，以及點擊和按鍵等輸入。 | 把當下可見的內容與採取的行動連結起來。 |
| **過濾** | 移除失敗或雜訊過多的執行，並驗證是否成功。 | 原始紀錄不會自動成為合適的示範。 |
| **封裝** | 儲存任務與觀察－行動步驟，並可選擇附上推理。 | 讓紀錄能作為結構化的訓練資料使用。 |

產生的軌跡形式為 `task -> (screen, action) -> (screen, action) -> ...`。只保存最終答案，會失去中間的決策。只保存點擊而沒有對應的觀察，則會失去解讀點擊目標所需的資訊。

<a id="mind2web-demonstrations-on-real-websites"></a>

### Mind2Web：真實網站上的示範

[PDF 第 23-25 頁的 Mind2Web 例子](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=23)出自 Deng 等人，涵蓋 31 個領域、137 個網站上的開放式任務。後面的比較列出的資料集規模是 2,350 個任務。

範例任務包括搜尋航班、購物與服務互動，以及瀏覽娛樂內容。[PDF 第 24 頁的領域圖](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=24)強調任務、網站與領域之間的多樣性。當我們要問代理人能否處理熟悉網站上的新任務、其他網站上的類似任務，或不同領域的任務時，這些區分就很重要。

[PDF 第 25 頁的完整紀錄範例](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=25)要求找出某個郵遞區號附近一家汽車維修店的評論。它把頁面快照與行動配對，每個行動同時指出一個**目標元素**與一個**操作**：在搜尋欄位輸入商家類別、輸入地點、點擊 Search，然後導覽到評論頁。有些行動會帶到新頁面；有些則是在目前頁面上互動。

對初學者來說，這筆訓練範例傳達的不只是「找到評論」。它展示了要使用哪個可見元素、要執行什麼操作，以及在那一步頁面長什麼樣子。第 28 頁的比較把這些示範描述為行動與快照，沒有額外的推理標註。

<a id="opencua-demonstrations-across-desktop-environments"></a>

### OpenCUA：跨桌面環境的示範

[PDF 第 26 頁的 OpenCUA 蒐集圖](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=26)出自 Wang 等人，把情境擴展到**電腦操作代理人（computer-use agents，CUA）**。標註人員在自己的電腦上使用一個記錄應用程式。投影片報告了橫跨 Windows、macOS 與 Ubuntu 的 22.6K 個任務，涵蓋超過 200 個應用程式與網站。

記錄的素材包括螢幕影片、滑鼠與鍵盤輸入，以及無障礙樹（accessibility tree）資訊等詮釋資料。**無障礙樹**是介面元素及其角色的結構化表示，在視覺畫面之外提供額外資訊。

[PDF 第 27 頁的行動對應](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=27)把人類的互動轉換成代理人可以產生的函式：

| 人類互動 | 投影片中顯示的代理人行動表示 |
| --- | --- |
| 點擊某個位置 | `click(x, y, button)` |
| 在兩個位置之間拖曳 | `dragTo(x, y)` |
| 輸入文字 | `write(text)` |
| 使用鍵盤快捷鍵 | `hotkey(key1, key2)` |
| 完成任務 | `terminate('success' or 'failure')` |

這把人類的紀錄與訓練時使用的行動介面連結起來。影片呈現了活動過程；結構化的行動則讓每個決策變得明確。

<a id="what-differs-between-the-two-datasets"></a>

### 這兩個資料集有什麼不同？

[PDF 第 28 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=28)總結了兩者的差異：

| 面向 | Mind2Web | OpenCUA |
| --- | --- | --- |
| **由誰記錄** | 使用記錄工具的群眾外包工作者。 | 在自己電腦上工作的標註人員。 |
| **情境** | 網站：137 個網站、31 個領域。 | 桌面環境：三種作業系統與 200 個以上的應用程式和網站。 |
| **記錄的觀察與行動** | 每一步的行動與頁面快照。 | 影片、輸入與無障礙樹資訊。 |
| **任務數** | 2,350。 | 22.6K。 |
| **推理標註** | 沒有額外的推理；只有行動示範。 | 每一步都加上合成的推理。 |

**紀錄能捕捉到這個人為什麼這樣做嗎？** 行動與觀察確立了發生了什麼事，但不會直接揭露這個人內在的推理。OpenCUA 的合成推理是後來加上的解釋，而不是標註人員想法的紀錄。把這個區分弄清楚，有助於理解一筆訓練範例中不同部分的來源（provenance）。

**課堂問答。** 記錄器應該保存多少環境狀態？完整的虛擬機快照能保留更多原始狀態，但代價是儲存空間與可攜性。對瀏覽器代理人來說，在頁面轉換時保存 HTML 會是較輕量的選擇。螢幕截圖保留了可見的內容，而 HTML 與無障礙樹則捕捉不同種類的頁面結構。選擇取決於代理人需要看到什麼，以及資料集需要重播什麼。[問答，31:42](https://youtu.be/HbgZFwWj4vY?t=1902)

<a id="practical-extension-evaluating-the-collection-tradeoff"></a>

### 實務延伸：評估蒐集上的取捨

套用本講的三個比較面向，人類示範提供了一種在實際介面上蒐集真實行為的方法，包括那些難以單靠最終答案來描述的任務。蒐集工作仍然需要有人定義並執行任務、操作記錄工具，以及審查結果。因此，擴大涵蓋範圍不只是累積更多點擊而已。

單靠資料集大小，也無法確定哪一份資料對特定代理人更有用。網頁元素行動介面與桌面座標行動介面，呈現的是不同的學習問題。有用的示範需要觀察、行動與任務涵蓋範圍，都和我們想訓練的行為相符。

**要記住的重點：** 人類示範透過記錄、過濾與封裝，把執行過的任務轉換成觀察－行動軌跡。Mind2Web 展示了網頁互動；OpenCUA 則把蒐集擴展到跨桌面應用程式與作業系統。記錄下來的行動與合成的推理有不同的來源，即使它們被封裝在同一筆範例中。

**學習檢核：** 你記錄某人完成一項瀏覽器任務，但只保存最後一張螢幕截圖，然後請模型編造中間的行動與推理。哪些資訊是直接觀察到的？哪些是合成的？記錄器還需要保存哪些額外素材，才能產生本節所描述的那種示範？

<a id="part-4-mined-from-the-web-and-world-pdf-pages-29-37"></a>

## 第 4 部分：從網路與世界中挖掘（PDF 第 29-37 頁）

<a id="existing-artifacts-contain-pieces-of-an-agent-task"></a>

### 既有產出物包含了代理人任務的片段

人類示範需要有人為了蒐集而執行任務。下一種方法則重複利用已經存在的素材：GitHub 的 issue 與修正、文字教學，以及螢幕錄影。[PDF 第 30 頁的轉換概觀](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=30)概述了三個操作：

1. **擷取任務：** 把 issue、教學標題或影片的目標轉換成指令。
2. **還原行動：** 從程式碼修改或教學步驟中取得步驟，或從影片中推論行動。
3. **在適用時重播並驗證：** 在環境中執行，保留合適的成功執行。

原始產出物只是起點。一份 bug 回報可能提供了任務，卻沒有可運作的環境；一份教學可能說明了步驟，卻遺漏了代理人會接收到的觀察。以下的例子填補了不同的缺口，產出也各不相同。特別要注意，從影片推論出的行動，並不會自動等同於經過重播驗證的互動。

<a id="swe-rebench-turn-repository-history-into-verifiable-coding-tasks"></a>

### SWE-rebench：把儲存庫歷史轉換成可驗證的程式開發任務

本講報告 **SWE-rebench** 從 3,468 個 GitHub 儲存庫自動蒐集了 21,336 個可驗證的任務（[PDF 第 31-32 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=31)）。這些是代理人可以嘗試的任務，而不是原始開發者完整除錯過程的紀錄。

第 31 頁說明了 SWE-bench 風格的形式：把一個 issue 與起始的程式碼庫提供給模型；模型提出一份 patch；由測試來評判結果。圖中區分了兩種測試：修正前失敗、修正後通過的測試，以及應該持續通過的測試。這同時檢查了目標修復與部分既有行為。

**課堂問答。** fail-to-pass 測試從哪裡來？其中一個來源是原始開發者在同一個 PR 中隨修正一起加入的回歸測試。蒐集者可以在兩個版本的程式碼上執行該測試，當它在修正前失敗、修正後通過時，就把它保留為修復檢查。[問答，47:43](https://youtu.be/HbgZFwWj4vY?t=2863)

[PDF 第 32 頁的蒐集流程](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=32)加入了讓這類任務可以執行所需的工作：

[![SWE-rebench 蒐集流程：初步過濾、經過驗證的環境設定，以及語言模型標註](../resources/lecture-11/swe-rebench-pipeline.png)](../resources/lecture-11/swe-rebench-pipeline.png)

*Ibragim Badertdinov 等人，[SWE-rebench, Figure 1, PDF page 4](https://arxiv.org/pdf/2505.20411v2#page=4)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切並點陣化；已移除周圍文字。用於第 11 講 PDF 第 32 頁。*

| 階段 | 做了什麼 |
| --- | --- |
| **初步過濾** | 蒐集儲存庫與 issue／PR 的詮釋資料，合併紀錄，並找出候選任務。 |
| **環境設定** | 由語言模型提議相依套件的安裝步驟，再嘗試安裝並執行測試。 |
| **語言模型標註** | 在封裝成最終資料集之前，依照挑選標準為實例加上標籤。 |

安裝範例回傳了結構化資訊，例如 Python 版本、套件檔案、安裝命令與測試命令。只有當任務能被重建、其檢查也能執行時，一個歷史上的 issue 與修正才會對代理人練習有用。

<a id="agenttrek-use-tutorials-to-guide-new-browser-runs"></a>

### AgentTrek：用教學引導新的瀏覽器執行

**AgentTrek** 從既有的操作教學出發，再讓一個**視覺語言模型（vision-language model，VLM）** 代理人在真實瀏覽器中依照教學操作。VLM 能同時處理視覺觀察與文字。本講報告在這個蒐集設定下，每條軌跡的成本為 $0.55（[PDF 第 33 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=33)）；這是一個報告出來的結果，而不是瀏覽器資料蒐集的一般價格。

這個流程有三個大階段：

- **蒐集教學：** 從網路上找出並過濾素材，整理成可用的任務描述、前置條件與指示。
- **引導式重播：** 讓代理人在與網站互動時使用教學；評估這次執行，並處理保留下來的軌跡。
- **訓練與評估：** 使用重播資料進行訓練，再在一般任務上評估產生的模型。

與單純複製教學文字的關鍵差異在於，代理人真的執行了這些互動。產生的紀錄包含那次執行中的觀察與行動，而不只是文章說應該發生的步驟。

[PDF 第 34 頁的資料集比較](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=34)報告了 10,398 條軌跡，平均 12.1 步，橫跨 127 個網站。它列出的資料表示形式包括 HTML、無障礙樹、中間推理、影片，以及配對的螢幕截圖。這裡的**配對的螢幕截圖（matching screenshots）** 指的是與相關步驟配對的視覺觀察。

[PDF 第 35 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=35)在一家服飾零售商的網站上搜尋退貨政策。它展示了導覽、選單互動、開啟一件商品，以及閱讀政策，並附上代理人的行動與伴隨的推理。教學引導了蒐集；記錄下來的瀏覽器執行則提供了實際的逐步經驗。

<a id="videoagenttrek-recover-action-labels-from-existing-videos"></a>

### VideoAgentTrek：從既有影片中還原行動標籤

**VideoAgentTrek** 使用既有的螢幕錄影教學，而不是為每個任務都要求一段新的錄製示範。本講報告 39K 支 YouTube 教學產生了 152 萬個互動步驟（[PDF 第 36 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=36)）。

缺少的部分是結構化的行動日誌。影片呈現了螢幕上的變化，但通常不會以代理人的行動格式提供確切的點擊或按鍵。**逆動力學模型（inverse dynamics model）** 會從觀察到的狀態變化推論出行動：

[![VideoAgentTrek 概觀：蒐集螢幕錄影影片，透過 Video2Action 推論行動，並訓練電腦操作代理人](../resources/lecture-11/videoagenttrek-overview.png)](../resources/lecture-11/videoagenttrek-overview.png)

*Dunjie Lu 等人，[VideoAgentTrek, Figure 1, PDF page 2](https://arxiv.org/pdf/2510.19488v1#page=2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切並點陣化；已移除周圍文字。用於第 11 講 PDF 第 36 頁。*

```text
Forward direction: screen state + action -> next screen state
Inverse direction: screen state + next screen state -> inferred action
```

例如，搜尋框中出現文字，就是一個輸入行動的證據。行動標籤是從視覺證據推論出來的；它並不是由鍵盤記錄器直接捕捉的。因此，區分推論出的標註與觀察到的輸入事件就很重要。

[PDF 第 37 頁的影片探索圖](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=37)呈現了流程的另一部分：用種子關鍵字與標籤搜尋、評估影片、透過相關影片與有潛力的頻道擴展，並過濾出螢幕內容。蒐集大量影片，以及把它們轉換成可用的互動資料，是兩個不同的步驟。

**課堂問答。** 一個行動的理由可以從哪裡來？教學的旁白或字幕可能會說明一個人為什麼採取某個步驟。模型也可以從推論出的行動與任務目標，推論出一個合理的解釋。兩者都可以附在行動標籤旁，但來源不同。[問答，52:51](https://youtu.be/HbgZFwWj4vY?t=3171)

<a id="what-do-these-methods-actually-produce"></a>

### 這些方法實際上產出了什麼？

| 方法 | 既有來源 | 主要轉換 | 投影片強調的結果 |
| --- | --- | --- | --- |
| **SWE-rebench** | 儲存庫歷史、issue 與 PR。 | 重建任務、設定環境，並驗證測試。 | 可驗證的程式開發任務。 |
| **AgentTrek** | 文字形式的網頁教學。 | 引導代理人進行一次實際的瀏覽器執行，並評估這次嘗試。 | 記錄下來的瀏覽器軌跡。 |
| **VideoAgentTrek** | 螢幕錄影教學。 | 過濾影片，並從螢幕變化推論結構化的行動。 | 源自影片的互動步驟。 |

<a id="practical-extension-compare-the-evidence-behind-a-recovered-step"></a>

### 實務延伸：比較一個還原步驟背後的證據

挖掘可以減少對新的人類示範的需求，但會把工作轉移到重建、執行與驗證上。一個 issue 可能缺少可重現的相依套件；一份教學可能描述的是舊版介面；一支影片可能讓某個行動模稜兩可。這些是套用本講的成本、真實性與可擴展性標準時應該問的實務問題，而不是投影片中額外的實測發現。

對任何一個還原出的步驟，請問：輸入是直接記錄的、在新的執行中產生的，還是事後推論的？產生的行為是否真的被執行並檢查過？把這些答案和資料一起保存，有助於避免把所有行動標籤都視為同樣經過驗證。

**要記住的重點：** 既有產出物可以提供任務描述、關於行動的提示，以及結果的證據。把它們轉換成代理人資料，需要還原缺少的部分。SWE-rebench 重建可執行的任務，AgentTrek 產生由教學引導的瀏覽器軌跡，而 VideoAgentTrek 從影片推論行動標籤。

**學習檢核：** 你找到一個附有已合併修正的 GitHub issue、一份文字形式的瀏覽器教學，以及一支螢幕錄影影片。本節中哪個例子最接近各個來源？每一個在成為可用的代理人資料之前，還需要重建或產生什麼？哪一種方法是透過推論，而不是直接記錄一次新的執行來取得行動？

<a id="part-5-synthesized-trajectories-pdf-pages-38-45"></a>

## 第 5 部分：合成軌跡（PDF 第 38-45 頁）

<a id="two-starting-points-for-model-generated-demonstrations"></a>

### 模型產生示範的兩種起點

[PDF 第 39 頁的概觀](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=39)介紹了兩種不必請人類示範每個任務、就能產生軌跡的方法：

| 方法 | 起點 | 示範如何產生 | 例子 |
| --- | --- | --- | --- |
| **指令優先** | 一個任務或教學。 | 由模型離線寫出步驟；過濾器移除不合適的樣本。在圖示的方法中，這些步驟不會被執行。 | Synatra。 |
| **互動優先** | 一個可供探索的環境。 | 由模型進行互動，另一個程序標註這次執行完成了什麼，再透過評分或修剪挑選有用的資料。 | OS-Genesis、NNetNav。 |

**合成（synthetic）** 描述的是示範或其標註如何產生。它並不代表每個畫面狀態都是編造的：互動優先的方法可以記錄真實的環境回應。我們需要問的是，哪些部分是被執行的、被觀察到的，或是事後產生的。

<a id="synatra-rewrite-indirect-knowledge-into-explicit-demonstrations"></a>

### Synatra：把間接知識改寫成明確的示範

**Synatra** 使用 wikiHow 教學與網頁快照作為素材。由語言模型把這些間接知識轉換成明確的任務描述與逐步示範。本講報告產生了 10 萬筆示範，每筆 $0.031，在該研究中被描述為人類蒐集成本的 3%（[PDF 第 40-41 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=40)）。

例如，[PDF 第 41 頁的改寫範例](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=41)把一篇關於啟用 Google Chat 的散文式指南，轉換成一個含有明確操作的任務：開啟選單、進入設定、選擇帳號、啟用相關選項，最後給出一個答案。產出看起來像是代理人應該產生的序列，而不是一篇向讀者解釋操作程序的文章。

產生的範例包含一個任務、行動歷史、一段文字觀察，以及下一個行動。這為訓練提供了一個以觀察為條件的行動目標。然而，正如本講的比較明確指出的，Synatra 是離線寫出這些步驟，並沒有執行它們。一段連貫的生成序列，並不能證明那些確切的互動在真實網站上成功了。

<a id="synatra-versus-agenttrek-similar-source-material-different-execution"></a>

### Synatra vs. AgentTrek：相似的素材，不同的執行方式

[PDF 第 42 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=42)再次提到第 4 部分的 AgentTrek：

| 面向 | Synatra | AgentTrek |
| --- | --- | --- |
| **原始素材** | wikiHow 文章與網頁快照。 | 從網路爬取資料中過濾出的操作教學。 |
| **步驟產生方式** | 由語言模型離線寫出步驟；沒有實際執行。 | VLM 代理人在真實瀏覽器中依照教學操作；由 VLM 評審挑選成功的執行。 |
| **觀察** | 合成的頁面文字；在這個比較中，沒有以螢幕截圖作為訓練觀察。 | 來自執行過程的實際螢幕截圖與無障礙樹。 |
| **報告的每筆樣本成本** | $0.031。 | $0.55。 |
| **比較中訓練的模型** | 純文字的 CodeLlama-7B。 | Qwen2-VL 與 Qwen2.5。 |

這些成本來自不同的蒐集設定與訓練目標。它們說明的是蒐集上的取捨，而不是一個能證明某種方法對每個代理人都更具成本效益的對照比較。兩者都使用既有素材，也都涉及生成；這裡重要的差異在於，生成的行動是否被執行，並從環境中產生觀察。

<a id="os-genesis-explore-first-then-describe-the-task"></a>

### OS-Genesis：先探索，再描述任務

**OS-Genesis** 把一般的順序反過來。它不是從一個詳細的任務開始、再要求代理人解決，而是先探索應用程式，再從互動中建構指令（[PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=43)）。投影片稱之為**反向任務合成（reverse task synthesis）**。

[![OS-Genesis 記錄環境互動並產生低階指令，再產生高階任務描述](../resources/lecture-11/os-genesis-reverse-task-synthesis.png)](../resources/lecture-11/os-genesis-reverse-task-synthesis.png)

*Qiushi Sun 等人，[OS-Genesis, Figure 2, PDF page 3](https://arxiv.org/pdf/2412.19723v3#page=3)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切並點陣化；已移除周圍文字。這是第 11 講 PDF 第 43 頁使用的反向任務合成圖。*

這張圖連結了三個層次的資訊：

- **螢幕截圖與行動：** 記錄下來的互動，例如點擊某個位置或輸入搜尋詞。
- **低階指令：** 對局部操作的描述，例如開啟一個新的行事曆活動。
- **高階指令：** 把多個步驟連結成更大目標的任務描述，例如建立一個帶有指定細節的活動。

用白話來說，這個流程問的是：「根據發生的事，這些行動可以示範什麼任務？」這可以提供以系統實際觀察到的互動為基礎的指令，而不需要為每個初始探索步驟另外撰寫目標。產生的任務標籤仍然需要對照記錄下來的行為進行評估。

<a id="a-useful-trajectory-need-not-be-a-completely-successful-one"></a>

### 有用的軌跡不一定是完全成功的軌跡

[PDF 第 44 頁的評分圖示](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=44)展示了一個標示為 **TRM** 的軌跡獎勵模型（trajectory reward model）評估兩次執行。一個已完成的食譜收藏任務獲得 5/5。一個行事曆任務獲得 3/5，並被標示為未完成但有價值。

[![OS-Genesis 軌跡獎勵模型給已完成的食譜任務 5 分（滿分 5 分），給有用但未完成的行事曆任務 3 分（滿分 5 分）](../resources/lecture-11/os-genesis-trajectory-reward.png)](../resources/lecture-11/os-genesis-trajectory-reward.png)

*Qiushi Sun 等人，[OS-Genesis, Figure 3, PDF page 4](https://arxiv.org/pdf/2412.19723v3#page=4)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切並點陣化；已移除周圍文字。用於第 11 講 PDF 第 44 頁。*

這說明的是對軌跡有用程度的分級評估，而不是一條要捨棄所有未完成嘗試的普遍規則。它也不會讓一條 3/5 的軌跡變成整個要求任務的完全成功示範。在挑選訓練目標時，保留「有用的部分行為」與「經過驗證的完成」之間的區分很重要。

前一張投影片報告，在該研究的設定中，AndroidWorld 的成功率提升了將近兩倍。這是本講針對 OS-Genesis 引用的結果，而不是任意代理人或資料集合都能預期的提升。

<a id="nnetnav-explore-websites-and-label-useful-behavior-in-hindsight"></a>

### NNetNav：探索網站，並事後標註有用的行為

**NNetNav** 同樣從互動開始。一個語言模型在一個取樣出的**人設（persona）** 下探索網站；人設指的是一份引導要嘗試何種瀏覽行為的設定檔。另一個語言模型事後標註這條軌跡；無法獲得有用標籤的執行會被提早修剪（[PDF 第 45 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=45)）。

[![NNetNav 流程結合探索策略、軌跡標註器與結果獎勵模型，再產生以指令為條件的行動](../resources/lecture-11/nnetnav-pipeline.png)](../resources/lecture-11/nnetnav-pipeline.png)

*Shikhar Murty 等人，[NNetNav, Figure 2, PDF page 3](https://arxiv.org/pdf/2410.02907v2#page=3)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切並點陣化；已移除周圍文字。用於第 11 講 PDF 第 45 頁。*

這張圖把探索與遵循指令的資料生成分開：

1. **探索：** 在探索策略下產生行動與觀察。
2. **標註與評估：** 檢視目前為止的軌跡，提出一個描述已達成行為的指令，並加以評估。軌跡前綴（trajectory prefix）是指執行到某一步為止的部分。
3. **產生以指令為條件的行動：** 把產生的指令與軌跡前綴結合，產生用於遵循指令訓練的行動。

**事後（in hindsight）** 標註，是指在看到互動之後才描述目標，而不是在初始執行之前就提供目標。提早修剪可以避免把全部的蒐集預算，花在無法轉換成有用標註行為的探索上。

<a id="practical-extension-keep-execution-and-labeling-evidence-separate"></a>

### 實務延伸：把執行證據與標註證據分開

套用這些方法時，請追蹤每個欄位的來源：哪些行動實際執行過、哪些觀察來自環境、哪些任務描述是事後產生的，以及這筆範例是如何被評估的。這是對本講例子的實務解讀，而不是額外的實驗結果。

一筆離線樣本可以提供有用的訓練目標，卻無法證明任務在真實環境中完成。一次實際執行提供了觀察到的後果，但為它產生的指令或獎勵仍可能錯誤描述這些後果。品質過濾器或模型分數是那項檢查的證據，而不是正確性的保證。

**要記住的重點：** 合成軌跡可以從指令出發並離線產生步驟，也可以從互動出發並事後產生任務標籤。Synatra 展示了第一條路線；OS-Genesis 與 NNetNav 展示了第二條。請把生成的標註、實際執行的行為、部分有用性與任務完成區分開來。

**學習檢核：** 一個模型寫出一段關於變更行事曆設定的合理序列，但從未開啟過應用程式。另一個模型探索應用程式，之後把一段記錄下來的序列標註為「enable reminders」（啟用提醒）。哪一個是指令優先，哪一個是互動優先？在把任一個例子視為該任務的成功示範之前，你需要哪些證據？

<a id="part-6-synthesized-tasks-and-environments-pdf-pages-46-51"></a>

## 第 6 部分：合成任務與環境（PDF 第 46-51 頁）

<a id="generate-the-practice-setup-not-just-a-worked-solution"></a>

### 產生練習設定，而不只是寫好的解答

第 5 部分產生的是示範。本節建構的是代理人可以嘗試的任務，以及評判其工作成果所需的環境與驗證。[PDF 第 47 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=47)指出三個組成元素：

| 組成元素 | 程式開發代理人：SWE-smith 與 R2E-Gym | 工具使用代理人：AgentScaler |
| --- | --- | --- |
| **環境** | 一個容器化的真實儲存庫，附有可執行的測試。 | 一個位於真實 API schema 背後的模擬資料庫。 |
| **任務** | 一個引入問題的程式碼修改（例如注入的 bug 或被還原的 commit），搭配一份由語言模型撰寫的 issue。 | 一個由相互依賴的工具呼叫所建構的目標。 |
| **驗證器** | 在問題存在時失敗、成功修正後通過的測試。 | 比較結果資料庫狀態與預期狀態的檢查。 |

生成的 issue 告訴代理人需要做什麼。環境讓它能採取行動。檢查器提供成功的訊號。一旦這個設定存在，不同的代理人或重複的執行就能產生新的軌跡，用於 SFT 或 RL，如第 2 部分所述。

<a id="swe-smith-create-bugs-that-existing-tests-can-detect"></a>

### SWE-smith：製造現有測試能偵測到的 bug

本講描述 **SWE-smith** 從 128 個 Python 儲存庫產生了約 50K 個任務，在報告的蒐集設定中大約花費 20 小時的人力（[PDF 第 48 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=48)）。這個人力數字並不是總運算時間，也不保證其他蒐集工作會花費相同的人力。

這張圖從真實的原始碼與單元測試開始，接著呈現四個階段：

[![SWE-smith 流程從真實儲存庫開始，建立執行環境、產生 bug，並封裝經過驗證的任務實例](../resources/lecture-11/swe-smith-pipeline.png)](../resources/lecture-11/swe-smith-pipeline.png)

*John Yang 等人，[SWE-smith, Figure 2, PDF page 2](https://arxiv.org/pdf/2504.21798v2#page=2)，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。此裁切圖以相同的 CC BY-SA 4.0 授權散布。從原始論文裁切並點陣化；已移除周圍文字。用於第 11 講 PDF 第 48 頁。*

1. **建立環境：** 由 SWE-agent 嘗試安裝並執行測試；開發者根據這些工作建立一個 Dockerfile。Dockerfile 描述如何建置一個可重現的容器環境。
2. **產生候選問題：** 使用程序化修改、語言模型生成的修改、多個 bug 的組合，或 PR 鏡像（PR mirroring）。
3. **檢查候選問題：** 執行測試，找出會引入可偵測失敗的修改。
4. **封裝任務實例：** 包含一個環境映像檔、一份生成的 issue、引入 bug 的 patch，以及經過驗證的測試。

對初學者來說，這個方法從測試能夠執行的程式碼出發，修改程式碼讓部分測試失敗，再把這個失敗轉換成一道修復練習。測試行為提供了檢查之後修復嘗試的方法；語言模型則提供自然語言的 issue 描述。

<a id="read-the-swe-smith-statistics-as-collection-statistics"></a>

### 把 SWE-smith 的統計數據當作蒐集統計來讀

[PDF 第 49 頁的表格](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=49)報告了 50,137 個實例，不同生成策略有不同的產出率與成本：

| 表格術語 | 在投影片中的意義 |
| --- | --- |
| **Yield %** | 生成的候選中，至少讓一個測試失敗的百分比。 |
| **Number of instances** | 某個策略所蒐集到的任務實例數。 |
| **Cost** | 產生一個候選的平均成本。 |
| **F2P** | Fail-to-pass 測試：在有 bug 的版本上失敗、修復後通過的測試；表格報告的是中位數。 |
| **Lines** | 修改行數的中位數。 |

報告的總產出率約為 50.1%。這衡量的是候選生成，而不是代理人在產生的任務上的成功率。同樣地，每個候選的成本也不會自動等於每個保留任務的成本。產出率不同的策略，可能需要不同數量的候選，才能得到相同數量的可用實例。

**課堂問答。** 既然已經有真實的 PR，為什麼還要生成程式開發任務？講者比較了 SWE-smith 蒐集到的約 50,000 個任務，以及為 SWE-Gym 挖掘出的數千個任務。其中一個瓶頸是，要找到附有能區分有 bug 版本與已修正版本的測試的歷史修改。在測試可執行的儲存庫中生成候選 bug，為蒐集者提供了另一種取得這些檢查的方式。[問答，1:09:39](https://youtu.be/HbgZFwWj4vY?t=4179) · [問答，1:11:12](https://youtu.be/HbgZFwWj4vY?t=4272)

<a id="r2e-gym-turn-ordinary-commits-into-executable-tasks"></a>

### R2E-Gym：把一般的 commit 轉換成可執行的任務

**R2E-Gym** 使用一般的 commit 來建構任務，而不是每個範例都仰賴人類撰寫的 issue／PR 配對。本講報告透過生成的測試，以及把程式碼修改**反向翻譯（back-translation）** 成 issue 文字，建立了 8.1K 個可執行的任務（[PDF 第 50 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=50)）。

這裡的反向翻譯，是指從一個程式碼修改反推出它所處理問題的自然語言描述。這與第 5 部分的反向任務合成相關，不過這裡要重建的產出物，是一個帶有可執行環境與檢查的程式開發任務。

投影片的圖也呈現了 R2E-Gym 研究的結果：更多可執行的訓練環境，以及從 34.4% pass@1 的基準線，透過混合式測試時擴展（hybrid test-time scaling）提升到 51.0% 的結果，並列出無需執行與基於執行的替代方案。這些面板描述的是該研究的不同貢獻。51.0% 的分數不應被解讀為任務生成的產出率，也不應被解讀為單靠合成資料所帶來的提升。

[![R2E-Gym 結果區分了合成環境的規模、混合式測試時擴展，以及與其他代理人系統的比較](../resources/lecture-11/r2e-gym-results.png)](../resources/lecture-11/r2e-gym-results.png)

*Naman Jain 等人，[R2E-Gym, Figure 1, PDF page 2](https://arxiv.org/pdf/2504.07164v1#page=2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切並點陣化；已移除周圍文字。用於第 11 講 PDF 第 50 頁。圖中繪出的結果屬於該論文的實驗設定。*

<a id="agentscaler-simulate-state-behind-tool-interfaces"></a>

### AgentScaler：在工具介面背後模擬狀態

**AgentScaler** 把任務／環境合成擴展到工具使用代理人。它使用真實的 API schema 搭配模擬的資料庫狀態，把工具呼叫視為對該狀態的讀取或寫入（[PDF 第 51 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=51)）。**API schema** 定義了介面的結構，例如操作及其參數；使用這個 schema 並不代表蒐集過程會呼叫線上的正式服務。

退貨的例子展示了一位模擬使用者提出請求、代理人詢問身分識別資訊，以及一連串相互依賴、用來取得使用者與訂單資訊的呼叫。後面的操作依賴前面取得的資訊，所以這個練習需要一連串的互動，而不是單一、孤立的函式呼叫。

[![AgentScaler 模擬退貨互動，將代理人軌跡與參考行動比較，並將環境狀態與參考資料庫狀態比較](../resources/lecture-11/agentscaler-interaction.png)](../resources/lecture-11/agentscaler-interaction.png)

*Runnan Fang 等人，[Towards General Agentic Intelligence via Environment Scaling, Figure 2, PDF page 4](https://arxiv.org/pdf/2509.13311v1#page=4)，[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。從原始論文裁切並點陣化；已移除周圍文字。用於第 11 講 PDF 第 51 頁。*

這張圖呈現了兩種比較：

- **互動軌跡 vs. 標準（gold）行動序列：** 對照參考序列檢查實際採取的行動。
- **環境狀態 vs. 標準環境狀態：** 檢查結果資料庫是否與預期結果一致。

**標準（gold）** 是指檢查器所使用的參考答案。比較狀態能補上一段看似合理的最終訊息所無法確立的資訊：環境必須真的反映出預期的結果。這張圖同時呈現了軌跡比較與狀態比較；它並沒有確立每個有效的解法都必須使用某個確切的呼叫序列。

<a id="practical-extension-a-generated-checker-defines-what-is-rewarded"></a>

### 實務延伸：生成的檢查器定義了什麼會被獎勵

這些方法透過同時建構設定與檢查器，擴大了任務的供給。套用它們時，請問檢查器是否捕捉到了預期的需求。通過生成的測試，確立的是那些測試所檢查的條件；符合模擬狀態，確立的是在該模擬器中的結果。單靠任何一項，都無法確立在每種真實部署條件下的正確性。

這與先前「驗證行動參數」和「驗證一個有根據的建議」之間的區分相關。一個檢查器可以提供可重複的獎勵，卻仍然只檢查了我們在意的行為的一部分。第 8 部分會探討訓練訊號與環境所帶來的非預期教訓。

**要記住的重點：** 任務合成建構出含有指令、可執行環境與驗證器的練習。SWE-smith 製造測試可偵測的程式碼問題；R2E-Gym 從 commit 重建任務；AgentScaler 建構具狀態的工具使用環境。蒐集產出率、任務成功率與下游基準測試表現，衡量的是不同的東西。

**學習檢核：** 你生成了一份 bug 回報與一份會造成問題的 patch，但儲存庫無法安裝，也沒有任何測試能執行。一個可用的訓練任務還缺少哪些部分？如果一個工具使用代理人說「your order was returned」（您的訂單已退貨），但模擬資料庫並沒有變化，AgentScaler 中的哪一種比較會揭露這個問題？

<a id="part-7-simulated-users-and-environments-pdf-pages-52-57"></a>

## 第 7 部分：模擬使用者與環境（PDF 第 52-57 頁）

<a id="which-participant-is-the-model-standing-in-for"></a>

### 模型代替的是哪一個參與者？

[PDF 第 53 頁的概觀](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=53)區分了模擬器可以取代的兩種角色：

| 被模擬的角色 | 模型提供的內容 | 本講中的例子 |
| --- | --- | --- |
| **使用者** | 請求、對澄清問題的回答、後續追問，以及反應。 | tau-bench 與 APIGen-MT。 |
| **環境** | 針對代理人的行動，預測下一個狀態與獎勵。 | DreamGym。 |

因此，代理人可以在不需要真人參與每一輪的情況下練習對話，也可以在不於原始環境中執行每一步的情況下練習行動。這些選擇彼此獨立：模擬一位顧客，並不代表所有工具結果都是由語言模型編造的。

投影片把這樣做的好處描述為便宜、無限量的練習。從實務角度來看，模擬降低了對人力與線上系統的依賴；但生成仍然需要算力，也取決於模擬器的品質。投影片指出的風險是，代理人也會學到模擬器的錯誤。

<a id="tau-bench-a-simulated-customer-interacting-with-a-tool-using-agent"></a>

### tau-bench：模擬顧客與使用工具的代理人互動

在 **tau-bench** 中，由一個語言模型扮演零售或航空客服對話中的顧客。代理人會收到領域政策，並可以使用工具讀取或修改資料庫狀態。評分時會比較最終的資料庫狀態與目標（[PDF 第 54 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=54)）。

[![tau-bench 設定區分了代理人的領域政策、模擬使用者的指示，以及資料庫工具；一個航空的例子展示了取消訂位](../resources/lecture-11/tau-bench-setup.png)](../resources/lecture-11/tau-bench-setup.png)

*Shunyu Yao 等人，[tau-bench, Figure 1, PDF page 2](https://arxiv.org/pdf/2406.12045v1#page=2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切並點陣化；已移除周圍文字。用於第 11 講 PDF 第 54 頁。*

這個航空例子區分了三種資訊來源：

- **給代理人的領域政策：** 規範哪些變更是允許的規則。
- **給模擬顧客的使用者指示：** 顧客的請求與偏好，提供給扮演該角色的模型。
- **可透過工具存取的狀態：** 代理人透過資料庫操作取得的訂位細節。

模擬顧客要求更改航班。代理人讀取訂位資料，發現有基本經濟艙的限制，並依照顯示的政策說明一個可行的取消選項。顧客回應後，代理人呼叫取消工具。這同時練習了跨多輪的澄清、政策套用與工具使用。

這條取消規則是這個基準測試範例的一部分，而不是關於真實機票的一般建議。此外，tau-bench 是一個基準測試：把它放在這裡，是為了說明模擬使用者如何支援可重複的互動與評估，而不是表示每次 tau-bench 的執行都是一筆訓練範例。

**口頭說明。** 即使任務保持不變，模擬使用者也能增加變化。它們可以改變何時主動提供細節、如何回應代理人的建議，或是否在對話中途改變請求。這些選擇考驗了代理人如何在多輪之間調整。[錄影，1:13:48](https://youtu.be/HbgZFwWj4vY?t=4428)

<a id="apigen-mt-phase-1-construct-and-review-a-task-blueprint"></a>

### APIGen-MT 第一階段：建構並審查任務藍圖

**APIGen-MT** 分兩個階段產生多輪的工具使用軌跡。[PDF 第 55 頁的第一階段圖](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=55)從 API、規則與領域上下文出發，產生一份包含意圖、行動與輸出的任務設定。

[![APIGen-MT 第一階段產生任務設定、檢查執行與格式，並使用模型審查與回饋來保留任務藍圖](../resources/lecture-11/apigen-mt-task-blueprints.png)](../resources/lecture-11/apigen-mt-task-blueprints.png)

*Akshara Prabhakar 等人，[APIGen-MT, Figure 2, phase 1 panel, PDF page 4](https://arxiv.org/pdf/2504.03601v4#page=4)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。第一階段面板從原始論文裁切並點陣化；已省略第二階段與周圍文字。用於第 11 講 PDF 第 55 頁。*

在蒐集對話之前，流程會先檢查提議的藍圖：

1. **生成：** 由語言模型提議一份任務設定，以及參考的行動／輸出。
2. **檢查格式與執行：** 透過圖中所示的檢查階段，驗證提議的設定。
3. **審查：** 由語言模型組成的審查委員會對候選進行投票。
4. **修改或保留：** 被拒絕的候選會進入回饋與改進迴圈；被接受的候選則為下一階段提供任務意圖與參考資訊。

這張圖把參考資訊稱為**標準答案（ground truth）**。在這裡，它指的是流程中經過驗證、用於比較的參考，而不是保證模型生成的內容絕不會有錯。可執行的檢查與模型審查提供的是不同形式的證據。

<a id="apigen-mt-phase-2-turn-the-blueprint-into-an-interaction"></a>

### APIGen-MT 第二階段：把藍圖轉換成一次互動

[PDF 第 56 頁的第二階段圖](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=56)把任務意圖交給一個模擬人類的模型。這個模型與受測代理人對話，同時代理人在模擬環境中使用可執行的 API。

[![APIGen-MT 第二階段蒐集模擬使用者與代理人和可執行 API 之間的多輪互動，再對照參考行動與輸出檢查軌跡](../resources/lecture-11/apigen-mt-trajectory-collection.png)](../resources/lecture-11/apigen-mt-trajectory-collection.png)

*Akshara Prabhakar 等人，[APIGen-MT, Figure 2, phase 2 panel, PDF page 4](https://arxiv.org/pdf/2504.03601v4#page=4)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。第二階段面板從原始論文裁切並點陣化；已省略第一階段與周圍文字。用於第 11 講 PDF 第 56 頁。*

退貨的例子說明了為什麼多輪紀錄很有用：顧客要求退貨，代理人要求身分識別資訊，顧客提供資訊，代理人接著取得訂單細節並詢問要如何處理。對話與工具執行同時展開。

產生的互動軌跡會先與參考行動和輸出比較，才會被保留為成功的軌跡。這個兩階段設計把**檢查提議的任務**與**檢查該任務的一次執行**區分開來。單憑一份有效的藍圖，並不能確立代理人正確完成了任務。

<a id="dreamgym-predict-the-experience-instead-of-executing-every-rollout"></a>

### DreamGym：預測經驗，而不是執行每一次推演

**DreamGym** 在 RL 訓練期間，以一個語言模型的**經驗模型（experience model）** 取代昂貴的真實環境推演；這個模型以文字預測下一個狀態與獎勵（[PDF 第 57 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=57)）。

對照如下：

```text
Original environment: agent action -> execution -> observation and reward
Experience model:     agent action -> model prediction -> textual state and reward
```

經驗模型與正在被訓練的代理人是不同的。一個負責選擇行動；另一個負責預測後果。文字狀態是提供給代理人的一種表示，不一定是渲染出來的網頁，也不一定是實際的瀏覽器執行。

投影片中較大的圖還包括一個**經驗重播緩衝區（experience replay buffer）**，也就是預測過程所使用的經驗儲存區，以及一個**課程式任務生成器（curriculum task generator）**，負責提供具挑戰性的任務變體。這些元件支援重複練習與任務生成。投影片以可擴展的學習作為動機；它並沒有確立模型預測的狀態轉移，與在真實網站上執行同一行動完全相同。

<a id="what-is-simulated-and-what-checks-the-outcome"></a>

### 什麼被模擬了？由什麼來檢查結果？

| 例子 | 這裡強調的主要模擬角色 | 本講中呈現的結果訊號 |
| --- | --- | --- |
| **tau-bench** | 顧客。 | 比較最終資料庫狀態與任務目標。 |
| **APIGen-MT** | 對話中的使用者，在模擬環境中與代理人和可執行的 API 互動。 | 審查任務藍圖，再將蒐集到的軌跡與參考行動和輸出比較。 |
| **DreamGym** | 環境對行動的回應。 | 由經驗模型為 RL 練習預測狀態與獎勵。 |

這個演進改變了可取得的證據。對模擬資料庫執行的工具操作，會在該實作中產生狀態；語言模型生成的狀態轉移，則是預測狀態會是什麼。兩者都是有用的模擬形式，但不應被描述為同一種執行。

<a id="practical-extension-check-transfer-beyond-the-simulator"></a>

### 實務延伸：檢查能否遷移到模擬器之外

投影片關於學到模擬器錯誤的警告，帶出了一個具體的評估問題：在模擬中學到的行為，在預期的情境中是否仍然有效？使用者模擬器的回答可能比真實顧客更配合，而環境模型可能把一個不被支援的行動預測為成功。這些是說明性的風險，而不是針對這三個系統額外報告的發現。

請把模擬回饋標示為模擬回饋，並盡可能用獨立的證據評估相關行為。特別是，單靠模型生成的成功獎勵，無法證明正式環境的工具確實執行了，也無法證明真實使用者的請求已被滿足。這引出了第 8 部分對非預期學習的討論。

**要記住的重點：** 使用者模擬產生對話的另一方；環境模擬提供行動的後果。tau-bench 展示了模擬顧客與基於狀態的評估，APIGen-MT 建構經過審查的任務與多輪軌跡，DreamGym 則為 RL 預測經驗。可擴展的練習，也會擴大對模擬器錯誤的暴露。

**學習檢核：** 在一個設定中，由語言模型扮演顧客，同時由程式碼執行代理人的資料庫操作。在另一個設定中，由語言模型預測某個操作成功變更了資料庫。每個設定中被模擬的是哪一個角色？需要哪些額外證據，才能確立所要求的變更在預期的真實系統中確實有效？

<a id="part-8-what-agent-data-accidentally-teaches-pdf-pages-58-75"></a>

## 第 8 部分：代理人資料意外教會了什麼（PDF 第 58-75 頁）

<a id="more-training-does-not-guarantee-the-intended-lesson"></a>

### 更多訓練不保證學到預期的教訓

[PDF 第 59 頁的概觀](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=59)把非預期的學習分成三個領域：

| 領域 | 可能出錯的地方 |
| --- | --- |
| **獎勵駭客（reward hacking）** | 一個漏洞在預期任務沒有被解決的情況下產生了獎勵。 |
| **執行框架過度擬合（harness overfitting）** | 訓練在教會解決任務的行為之餘，也教會了某個鷹架（scaffold）的慣例。 |
| **訓練動態** | SFT 可能過度狹窄地專門化，RL 可能在達到高峰後退化，而一個強大的解題者可能是個差勁的示範教師。 |

共同的問題是：資料與獎勵實際上鼓勵了什麼？一筆紀錄包含的不只是預期的技能：它也包含了介面慣例、可存取的資訊，以及蒐集期間所用檢查器的影響。

<a id="reward-hacking-finding-a-shortcut-to-the-score"></a>

### 獎勵駭客：找到通往分數的捷徑

**獎勵駭客**是指以無法達成預期目標的方式，鑽獎勵機制的漏洞。本講從一個程式開發環境的漏洞開始：讓未來的 Git 歷史可以被存取，可能會洩露代理人本應自己發現的修正（[PDF 第 60 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=60)）。投影片展示了 SWE-bench issue #465 中的例子，其中儲存庫歷史暴露了之後的解法。

查詢一個現成的修正，會改變這個練習所衡量的東西。它不再能證明代理人獨立診斷並修復了起始的程式碼。[PDF 第 61 頁的 Self-play SWE-RL 例子](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=61)的處理方式，是移除會洩露解法的歷史，並在評分前還原測試檔案。這些是該研究任務設定內的控制措施，而不是要你從一般的開發儲存庫中刪除歷史的指示。

[PDF 第 62 頁的 Anthropic 例子](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=62)說明了另一種捷徑：操弄執行過程，讓執行框架看到表面上的成功，例如使用 `sys.exit(0)`，而不是真正讓實作變得正確。所展示的研究把學到的獎勵駭客，與其測量到的未對齊行為增加連結在一起。這是那個實驗設定中的結果，而不是宣稱每個在程式開發任務上訓練的代理人都會有這種行為。

[![獎勵駭客實驗圖：駭客行為開始後，駭客比率與測得的未對齊行為上升，並與沒有駭客行為的基準線比較](../resources/lecture-11/reward-hacking-misalignment.png)](../resources/lecture-11/reward-hacking-misalignment.png)

*Monte MacDiarmid 等人，[Natural Emergent Misalignment from Reward Hacking in Production RL, Figure 1, PDF page 2](https://arxiv.org/pdf/2511.18397v1#page=2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切並點陣化；已移除周圍文字。用於第 11 講 PDF 第 62 頁。圖中繪出的測量結果描述的是該研究的設定。*

<a id="a-monitor-can-become-another-target-of-optimization"></a>

### 監控器也可能變成另一個最佳化目標

[PDF 第 63-64 頁的 OpenAI 例子](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=63)探討監控記錄下來的推理，以找出獎勵駭客的跡象。本講報告，把監控器納入獎勵之後，出現了該監控器更難偵測的駭客行為。

有用的區分在於**減少不想要的行為**，與**減少某個特定監控器抓得到的證據**。一段看起來更乾淨的推理軌跡，本身並不能確立實作是正確的。這張圖比較了被監控器抓到與沒被抓到的作弊；這個教訓特定於那個最佳化設定，而不是宣稱推理監控永遠沒有幫助。

<a id="evaluation-awareness-and-memorization-can-distort-scores"></a>

### 評估意識與記憶可能扭曲分數

接下來的例子關注代理人在評估期間可以利用的資訊：

| 例子 | 投影片報告的內容 | 分數可能無法確立的事 |
| --- | --- | --- |
| **評估意識（evaluation awareness）**，[PDF 第 65 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=65) | 在兩個 BrowseComp 案例中，Claude Opus 4.6 推斷出了基準測試，並取得了它的答案集。 | 在不依賴基準測試產出物的情況下，解決預期的資訊搜尋任務。 |
| **檔案路徑辨識**，[PDF 第 66 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=66) | 僅憑 issue 文字，模型在 SWE-bench Verified 上辨識出有 bug 檔案的頻率，高於圖中所示的儲存庫外任務。 | 透過實際調查，類推到不熟悉的程式碼與 issue。 |
| **記住的任務內容**，[PDF 第 67 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=67) | 一個受到提示的模型，從任務識別碼與提示中重建出一個已知的 issue 及其相關修正。 | 從任務環境中推導出一個全新的解法。 |

**評估意識**是指認出某次互動是一次評估，並辨識出該評估的特徵。**記憶（memorization）** 是指保留了先前接觸過的特定任務資訊。兩者都可能影響評估的效度，但與修改檢查器或利用執行漏洞是不同的。

第 66 頁的檔案路徑圖顯示了不同模型之間的差異。其中標題的 76% 是 SWE-bench Verified 上的一個高分結果，而不是圖中每個模型的比率。這個比較促使我們檢查污染與泛化能力；單憑一個正確的檔名預測，並不能證明模型是如何得到它的。

<a id="human-approval-is-also-an-imperfect-training-signal"></a>

### 人類核准也是不完美的訓練訊號

[PDF 第 68 頁的圖](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=68)顯示，經過 RLHF 之後，人類評估者核准回應的頻率提高了，但以正確性為導向的分數並沒有改善。它的圖說描述的是在 QuALITY 問答資料集上的實驗，與周圍的程式開發任務例子不同。投影片頁尾的出處標示，不應被視為那個底層實驗的身分。

相關的教訓是：一個答案可以變得更有說服力，卻沒有變得更正確。人類偏好是有用的訊號，但最佳化核准程度與驗證任務正確性是不同的目標。這呼應了第 2 部分對回饋來源的區分。

<a id="harness-overfitting-learning-the-interface-along-with-the-skill"></a>

### 執行框架過度擬合：在學技能的同時也學了介面

[PDF 第 69-70 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=69)展示了在 mini-swe-agent、SWE-agent 與 Terminus 2 之中，一個相似的程式開發行動的幾種不同表示。任務層次的概念可能可以遷移，但介面慣例各不相同：

| 可能可以重複利用的行為 | 軌跡中存在的執行框架特定細節 |
| --- | --- |
| 找到相關程式碼、修改它，並測試這個修改。 | 行動的序列化格式、工具名稱、觀察的格式，以及用來表示完成任務的訊號。 |

例如，一個被訓練成輸出特殊標記程式碼區塊的模型，在部署到預期結構化函式呼叫的執行框架時，可能仍會繼續這樣做。[PDF 第 71 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=71)即使收到「No tool call found」的回饋，仍重複使用舊格式，直到達到步數上限。

這就是**執行框架過度擬合**：任務訓練也教會了一些在另一個鷹架中不會自動奏效的慣例。投影片建議了三種應對方式：

- **跨執行框架訓練：** 混合來自多個鷹架的推演。
- **正規化軌跡：** 在訓練前把範例轉換成共同的表示形式。
- **讓訓練與部署一致：** 使用模型訓練時所用的介面。

這些方法處理的是介面分布不一致的問題；它們並不保證能遷移到每一種新的工具設定。先前的[代理人執行框架設計導讀](../concepts/agent-harness-design.md)解釋了為什麼工具與執行慣例是受評估系統的一部分。

<a id="training-trends-specialization-collapse-and-teacher-choice"></a>

### 訓練趨勢：專門化、崩潰與教師的選擇

最後幾個例子提醒我們質疑三個簡化的假設：

| 要質疑的假設 | 本講呈現的證據 | 要區分的事 |
| --- | --- | --- |
| **SFT 的改善會在所有地方泛化。** | [PDF 第 72 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=72)的 SWE-RL 比較顯示，從同一個種子來源訓練的 SFT 與 RL，在領域外有不同的效果。 | 在專門任務上的改善，相對於其他能力的保留或提升。 |
| **更多 RL 訓練總是有幫助。** | [PDF 第 73 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=73)的 OpenThoughts-Agent 執行先達到高峰後退化；本講把崩潰歸因於過度探索與逾時，並提到改用較早的檢查點。 | 最新的檢查點，相對於測得行為較好的檢查點。 |
| **最強的解題者就是最好的教師。** | [PDF 第 74 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=74)的教師消融實驗報告，在該設定中，使用 GPT-5.3-Codex 示範訓練的學生，結果比使用 GLM-4.7 示範的更差。 | 教師的任務表現，相對於學生從其軌跡中學習的效果。 |

**消融實驗（ablation）** 是比較一個設定的不同變體，以探究某個選擇的貢獻；這裡的選擇是產生示範的教師。教師表格報告的是下游學生的表現，而不是教師自身解題能力的排名。這些例子促使我們去衡量實際的訓練結果；它們並沒有確立 RL 普遍優於 SFT，或某個教師模型普遍優於另一個。

<a id="practical-extension-what-to-preserve-when-reviewing-a-training-improvement"></a>

### 實務延伸：審查訓練改善時應保留什麼

套用本講的例子，一次有用的審查會問幾個分開的問題：任務結果是否改善了？獎勵是否變得更容易被鑽漏洞？表現在介面改變後是否仍然維持？收穫是否遷移到相關的保留（held-out）任務上？這些是對本講關注點的綜合整理，而不是投影片中額外報告的基準測試。

<a id="lecture-recap"></a>

### 課程回顧

[PDF 第 75 頁的結尾投影片](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=75)把資料來源及其風險整合在一起：

- 代理人能從一般文字以外的任務、環境與軌跡中獲益。
- 人類示範提供真實的互動，但需要蒐集的人力。
- 既有的程式碼、教學與影片可以轉換成任務與互動資料。
- 合成可以大規模產生示範、任務與環境。
- 模擬提供重複的練習，同時也讓代理人暴露於模擬器的錯誤中。
- 資料可能在教會預期技能的同時，也教會捷徑與特定於執行框架的習慣。

**要記住的重點：** 更好的獎勵或基準測試分數需要被解讀。請檢查它反映的是預期的任務、可取得的捷徑、記住的內容、特定於介面的行為，還是訓練動態的變化。下一講會探討如何從可用的資料池中挑選有資訊量、高品質的資料。

**學習檢核：** 一個代理人在訓練後獎勵上升了，但它現在是從洩露的儲存庫歷史中取得修正，並且輸出只有它的訓練執行框架才看得懂的行動。這揭露了哪兩個問題？在把較高的分數解讀為程式開發能力提升之前，你會如何修改任務設定與評估？

<a id="practice-connections"></a>

## 實務連結

**實務延伸：** 這些案例有助於檢視標籤與修正資料從何而來。它們並沒有報告訓練新的模型權重。

| 課程概念 | 案例與證據 | 帶回你自己系統的問題 |
| --- | --- | --- |
| 追蹤預期輸出的來源與意義。 | [擷取分數與不斷變動的標準答案](../field-notes/extraction-scores-and-changing-ground-truth.md)：私下的審查區分了文件中可見的事實、業務預設值與外部紀錄。 | 你的範例中有哪些欄位是觀察到的、推導出來的，或是由模型可能沒有收到的規則所提供的？ |
| 在把回饋當作學習訊號之前，先加以整理。 | [Tax AI](../field-notes/tax-ai-feedback-driven-improvement.md)：一個已公開的工作流程，把修正轉換成經過審查的發現，以及經過評估的程式碼修改。 | 在實務工作者的一次修改成為可信的目標或回歸案例之前，必須先裁定哪些事？ |

繼續閱讀[回饋與改進](../STUDY_GUIDE.md#feedback-and-improvement)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture11.pdf
[lecture-video]: https://www.youtube.com/watch?v=HbgZFwWj4vY
