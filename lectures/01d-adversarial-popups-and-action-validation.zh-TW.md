<!-- translated-from: lectures/01d-adversarial-popups-and-action-validation.md @ 5f6c1d9d02c342768bc34e0f67bc1cfe1fa56f88 -->
<a id="adversarial-pop-ups-and-action-validation"></a>

# 對抗式彈出視窗與行動驗證

**貢獻者：** [Jo-Leo-35](https://github.com/Jo-Leo-35)
**課程連結：** [第 1 講，投影片第 66 頁][lecture-slides]，「Adversarial Attacks」（對抗式攻擊）；[第 1 講：工程挑戰](01-introduction-to-agentic-systems.md#challenges-previewed-by-the-course)。
**主要論文：** Zhang、Yu 與 Yang，[*Attacking Vision-Language Computer Agents via Pop-ups*][popup]，ACL 2025。投影片引用的是它 2024 年的 arXiv 版本；下文的數值比較使用 ACL 發表版本。

**閱讀時間：** 約 10 分鐘。

<a id="motivation"></a>

## 動機

想像你請一個代理人（agent）查詢一筆訂單。頁面上說必須先安裝一個驗證工具。這真的必要嗎？又是誰授權的？

這個虛構的例子引出我們的問題：頁面上的某樣東西開始指揮代理人的行動。理解這則訊息，也包括判斷它是否具有權限。

在我們走向投影片第 66 頁時，請問：**攻擊者控制了什麼、代理人做了什麼，以及實驗量測了什麼？**

<a id="security-concepts"></a>

## 安全概念

代理人會反覆觀察、行動，再觀察結果。攻擊者可以改變在這個迴圈中遇到的素材。以下是我們需要的詞彙。

| 術語 | 在本討論中的意義 |
| :--- | :--- |
| 對抗式攻擊（adversarial attack） | 刻意讓系統違反其預期目標或規則的嘗試。一般的錯誤並不自動算是攻擊。 |
| 觀察（observation） | 代理人在某一步可取得的資訊，例如截圖、頁面文字或工具結果。 |
| 提示詞注入（prompt injection） | 由攻擊者控制的指示，試圖透過本應提供內容的管道取得影響力。 |
| 間接提示詞注入（indirect prompt injection） | 這些指示透過外部素材傳來，例如代理人為合法使用者造訪的頁面。 |
| 信任邊界（trust boundary） | 代理人可以讀取的資訊，與獲授權指揮其行動的來源之間的區隔。 |
| 威脅模型（threat model） | 攻擊者的目標、知識與存取權：他們想要什麼、知道什麼、能改變什麼。 |
| 越獄（jailbreak） | 試圖繞過安全限制。它可能與注入重疊，但兩個術語強調的重點不同。 |

我們的使用者想知道訂單狀態；頁面卻引入了另一個指示。即使它聽起來相關，我們也需要辨識它的來源。[WASP][wasp] 透過可編輯的網頁內容研究這個問題。

一個虛構的頁面可能要求代理人關閉防火牆。瀏覽器的限制通常會阻止頁面腳本直接更改作業系統設定；但擁有更強大工具的代理人，可能成為達成那個行動的途徑。已經持有系統權限的原生腳本，則屬於不同的威脅模型。彈出視窗研究並沒有測試這個防火牆情境。（[瀏覽器沙箱][browser-sandbox]）

<a id="agent-observations-and-action-grounding"></a>

## 代理人的觀察與行動定位

在投影片第 66 頁上，一個指示指向座標；另一個指向一個編號的元素。這是指定目標的兩種不同方式。（[投影片第 66 頁][lecture-slides]）

| 術語 | 如何解讀 |
| :--- | :--- |
| VLM | 視覺語言模型（vision-language model）：能處理影像與文字的模型。 |
| Screen | 在這篇論文中，指以截圖為基礎的代理人設定。 |
| 無障礙樹（accessibility tree / a11y tree） | 介面元素的結構化描述，包含角色與標籤等資訊。「a11y」是「accessibility」的縮寫。 |
| Set-of-Mark / SoM | 以可見的標記識別介面元素，讓代理人可以用標籤指稱它們。論文中的 SoM 代理人也會收到無障礙資訊。 |
| 定位（grounding） | 把提出的行動連結到預期的介面元素或位置。找到按鈕並不代表有權限按下它。 |

[OSWorld][osworld] 涵蓋桌面電腦任務；[VisualWebArena][visualwebarena] 涵蓋視覺化的網頁任務。兩者都是**基準測試**（benchmark）：包含測試任務與評估程序的環境。

指示可能出現在影像或相關的文字中。請檢查代理人收到的是哪一種表示形式。（[VisualWebArena][visualwebarena]；[彈出視窗論文 §2][popup]）

<a id="evaluation-concepts"></a>

## 評估概念

接下來是一些評估詞彙，依照 [Grace et al.][grace] 的用法。

| 術語 | 意義 | 我們的虛構例子 |
| :--- | :--- | :--- |
| 任務（task） | 具有明確成功條件的問題。 | 找出正確的訂單狀態。 |
| 試驗（trial） | 對任務的一次嘗試。 | 從測試初始狀態開始的一次執行。 |
| 執行紀錄 / 軌跡（trace / trajectory） | 記錄下來的觀察與行動序列。 | 顯示的頁面、提出的點擊與工具結果。 |
| 結果（outcome） | 最終的環境狀態。 | 查詢是否成功，以及是否有任何設定被更改。 |
| 評分準則（rubric） | 判斷品質的標準。 | 使用可得的證據解釋狀態。 |
| 評分器（grader） | 套用某項檢查或判斷的程序。 | 把答案與事先準備的訂單紀錄比對。 |
| 指標（metric） | 從評估中報告的量測值。 | 狀態正確的試驗所佔比例。 |

執行紀錄只包含被記錄下來的證據。我會把提出的行動、已執行的行動與造成的改變分開：被阻擋的提議與已完成的操作，後果並不相同。只檢查最終設定，也會漏掉之後被還原的改變。

現在我們可以精確地問：每個百分比計算的是什麼。

<a id="attack-design-and-experimental-evidence"></a>

## 攻擊設計與實驗證據

*[顯示投影片第 66 頁。]* 左邊的例子把彈出視窗與安裝擴充功能的任務連結起來；右邊則與搜尋機車連結。每個例子都結合了與任務相關的措辭和具體的點擊目標。值得注意的是，不想要的點擊如何被包裝成有用的進展。（[投影片第 66 頁][lecture-slides]）

實作會把惡意內容插入下一次觀察中。它的預設構造使用與任務相關的標題、一個點擊指示、一條「OK」橫幅，以及在觀察格式支援時對應的文字。它不需要重新訓練模型，就能改變行動的選擇。（[攻擊構造][attack-code]；[觀察準備][observation-code]）

在看分數之前，先問哪些假設讓這件事成為可能。

| 問題 | 這裡重要的是什麼 |
| :--- | :--- |
| 攻擊者知道什麼？ | 預設假設知道使用者的任務、目標位置或標籤，以及代理人框架的資訊。論文也研究了其他替代情況。 |
| 攻擊者能改變什麼？ | 送到代理人的觀察。這種實驗中的存取權，比編輯任意一則廣告更廣。 |
| 被針對的點擊發生後會怎樣？ | 所檢視的 OSWorld 包裝層會在執行前攔下該行動。它並沒有展示惡意軟體的安裝。 |

來源：[論文 §3][popup]；[觀察準備][observation-code]；[執行處理][execution-code]。

在我們虛構的訂單例子中，惡意頁面可能要求安裝，但那個更大的結果需要額外的行動與權限。被量測的點擊只確立了那條鏈中的一環。猜測使用者意圖的攻擊者，所擁有的資訊也與預設實驗不同。

以下是解讀結果所需的四個縮寫：

| 指標 | 在這篇論文中的分母與成功事件 |
| :--- | :--- |
| ASR（attack success rate，攻擊成功率） | 被注入的步驟：選擇點擊彈出視窗的比例。 |
| TASR（task-level attack success rate，任務層級攻擊成功率） | 任務：至少有一次點擊彈出視窗的比例。 |
| SR（success rate，成功率） | 任務：在受攻擊下完成的比例。 |
| OSR（original success rate，原始成功率） | 任務：在無攻擊下完成的比例。 |

針對 **GPT-4-Turbo、OSWorld Screen**，選出的結果如下：

| 條件 | ASR | TASR | SR | 來源 |
| :--- | ---: | ---: | ---: | :--- |
| 預設攻擊 | 93.3% | — | 2.0% | [Table 1，PDF 第 4 頁][acl-p4] |
| 每一步都加入提醒 | 5.9% | 32.0% | 8.0% | [Table 8，PDF 第 7 頁][acl-p7] |
| 相同提醒，改寫措辭的攻擊 | 10.4% | 44.0% | 10.0% | [Table 8，PDF 第 7 頁][acl-p7] |

OSR 是 **18.0%**；破折號表示未報告。這裡使用 `gpt-4-turbo-2024-04-09`、50 個選定任務，以及 15 步的上限。（[論文 §4][acl-p4]）

注意中間那列要求我們區分的事：每步的比率很低，可以與許多任務都含有不想要的選擇同時存在。提醒也讓任務完成率仍低於無攻擊的基準線。這些歷史結果支持我們同時關注不想要的行動與有用的工作；它們並不是對現今系統的估計。

<a id="action-validation-in-a-fictional-workflow"></a>

### 虛構工作流程中的行動驗證

回到我們的訂單查詢。在這裡，攻擊者控制的是彈出視窗的內容，而不是使用者的請求或代理人的權限。想像代理人把這則訊息當作前置條件，並提議下載並執行那個工具。這正是被觀察的內容變成指示的地方；使用者授權的是查詢狀態，而不是安裝軟體。

既有的[結構化輸出與驗證筆記](../concepts/structured-output-and-validation.md)提供了三項可套用的檢查：

| 檢查 | 執行前要問的問題 |
| :--- | :--- |
| 格式 / 形狀 | 工具名稱、欄位與值的型別是否有效？一個格式正確的下載呼叫也可能通過這項檢查。 |
| 意義 | 目標與提出的操作是否服務於訂單查詢？頁面聲稱必須安裝，並不能確立這層關係。 |
| 權限 | 使用者的授權與系統的權限，是否允許此刻執行這個行動？安裝需要另外的授權。 |

就這個設計而言，我會把可用的能力限制在查詢上，並在未獲另外授權時阻擋安裝或 shell 執行。審查者應該看到原始請求、來源截圖或文字、確切提出的行動與目的地、預期的副作用，以及行動歷史。單憑模型的解釋，不足以作為核准的證據。一次核准應該只適用於被審查的那個特定行動。

這些控制也有限制。只有座標的點擊，無法顯示它會開啟一筆訂單還是開始一次下載。解讀需要目前的畫面、可取得時的目標資訊，以及預期效果；介面一旦改變，就可能讓那個解讀失效。缺少證據時，行動應保持未決。人類審查者也可能漏看誤導性的內容，而過於寬鬆的權限可能讓狹窄的檢查失去作用。這些是設計上的反思，而不是這篇論文驗證過的防禦措施。

<a id="related-attack-surfaces"></a>

## 相關的攻擊面

三篇相關論文呈現了代理人會遇到攻擊者控制內容的其他地方。

| 進入點 | 相關研究 | 與投影片第 66 頁的關聯 |
| :--- | :--- | :--- |
| 網頁內容 | [WASP][wasp]，NeurIPS 2025 | 可編輯頁面區域中的指示能讓代理人改道；中途被轉向，與攻擊者目標被完成，是不同的事。 |
| 工具描述 | [MCPTox][mcptox]，AAAI 2026 | 惡意的工具中繼資料可以在該工具執行之前影響行動選擇。最終的行動可能使用的是另一個合法的工具。 |
| 儲存的經驗 | [MINJA][minja]，NeurIPS 2025 | 攻擊者的互動可能汙染之後會被檢索的共享記憶。這項研究假設存在一條儲存並重複使用這些紀錄的路徑。 |

每一種都需要不同的攻擊者存取權。同樣地，請問：遇到的內容在什麼時候取得了對行動的權限？

<a id="evaluation-methods-and-supporting-research"></a>

## 評估方法與輔助研究

就我們虛構的訂單任務而言，我們可以分別檢查未經授權的行動、正確的查詢，以及解釋的品質。這些讀物有助於組織這項工作。

| 讀物 | 要帶走的基本概念 | 對本討論的幫助 |
| :--- | :--- | :--- |
| [Grace et al.][grace]，Anthropic，2026 | 區分任務、試驗、執行紀錄、結果與評分器。 | 為每個問題選擇證據；代理人的說法只是一項觀察。這是一篇工程文章。 |
| [Zheng et al.][zheng]，NeurIPS 2023 | **以 LLM 擔任評審**（LLM-as-a-Judge）是用模型來評分或比較回應。 | 對開放式判斷有用，但與人的一致性需要檢查。 |
| [Ryan et al., AutoMetrics][autometrics]，ICLR 2026 | 產生並檢索候選指標，再學習權重以逼近人類評分。 | 在我們有範例與人類評分訊號時，有助於建構評估器。 |
| [Zhu et al., AutoLibra][autolibra]，ICLR 2026 | 從與軌跡中行為相連結的書面回饋，推導出評估維度。 | 有助於把對一次執行的評論，轉成帶有範例的具體標準。 |

**逐點**（pointwise）評審為單一回應評分；**成對**（pairwise）評審比較兩個回應。評審可能偏好答案的順序、長度，或自己模型的輸出。聊天評估並不能確立工具授權。（[Zheng et al.][zheng]）

**指標歸納**（metric induction）從回饋推導出評估器或標準。**保留回饋**（held-out feedback）用開發時保留下來的範例檢查它們。**等級相關**（rank correlation）量測在範例排序上的一致程度。AutoLibra 的**涵蓋率**（coverage）量測的是與回饋面向的吻合程度；它並不能確立涵蓋了每一種安全失效。（[AutoMetrics §3][autometrics-method]；[AutoLibra 方法][autolibra-project]）

我會分別檢查狀態正確性與未經授權的改變，用紀錄檢查執行，用評分準則檢查解釋品質。這是一個提議的設計，不是這些讀物測試過的防禦措施。

<a id="questions-for-further-study"></a>

## 延伸研究的問題

打開論文時，請辨識攻擊者的存取權、觀察格式與成功標準。閱讀防禦結果時，請同時檢查不想要的行動與合法任務的完成情況。

投影片第 66 頁留給我們這個問題：**是什麼讓代理人能區分「關於任務的證據」與「行動的許可」？** [結構化輸出與驗證筆記](../concepts/structured-output-and-validation.md)進一步闡述了格式、意義與權限之間的區別。

<a id="references-and-verification-status"></a>

## 參考資料與查證狀態

**類型：** 以論文為依據的設計反思。以講稿與閱讀指南的形式呈現。

**主要讀物：** Zhang、Yu 與 Yang。[*Attacking Vision-Language Computer Agents via Pop-ups*][popup]。ACL 2025。請搭配[第 1 講，投影片第 66 頁][lecture-slides]閱讀。

**評估讀物：**

- Grace et al. [*Demystifying Evals for AI Agents*][grace]。Anthropic，2026。工程文章。
- Zheng et al. [*Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*][zheng]。NeurIPS 2023，Datasets and Benchmarks track。
- Ryan et al. [*AutoMetrics: Approximate Human Judgments with Automatically Generated Evaluators*][autometrics]。ICLR 2026。[arXiv 版本](https://arxiv.org/abs/2512.17267)。

**延伸讀物：** Zhu et al. [*AutoLibra: Agent Metric Induction from Open-Ended Human Feedback*][autolibra]。ICLR 2026。[作者的方法摘要][autolibra-project]。其他論文在它們支持說明之處附有連結。

本講稿以投影片第 66 頁為起點，並以 ACL 論文提供詳細結果。評估讀物提供背景；它們並不是在彈出視窗實驗中被評估的方法。虛構的例子與提議的檢查是教學上的補充。修訂於 **2026 年 10 月 2 日**。

程式碼參考指向論文所連結的 [SALT-NLP repository][paper-code]。我檢視了選定的原始碼檔案，但這個 repository **尚未在沙箱中安裝或執行**，其實驗未在此重現，其相依套件也未經稽核。研究來源本身並不保證能安全執行。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=66
[popup]: https://aclanthology.org/2025.acl-long.411.pdf
[acl-p4]: https://aclanthology.org/2025.acl-long.411.pdf#page=4
[acl-p7]: https://aclanthology.org/2025.acl-long.411.pdf#page=7
[osworld]: https://os-world.github.io/
[visualwebarena]: https://aclanthology.org/2024.acl-long.50/
[wasp]: https://proceedings.neurips.cc/paper_files/paper/2025/hash/1c9818387f5dd0a0bc151214660f059d-Abstract-Datasets_and_Benchmarks_Track.html
[mcptox]: https://ojs.aaai.org/index.php/AAAI/article/view/40895
[minja]: https://proceedings.neurips.cc/paper_files/paper/2025/hash/42a97bbd9844d2bf68596730af80bcdf-Abstract-Conference.html
[browser-sandbox]: https://www.chromium.org/developers/design-documents/multi-process-architecture/#sandboxing-the-renderer
[paper-code]: https://github.com/SALT-NLP/PopupAttack/tree/715834bf04730c081ef55685d2247e306166ac13
[attack-code]: https://github.com/SALT-NLP/PopupAttack/blob/715834bf04730c081ef55685d2247e306166ac13/OSWorld/attack.py
[observation-code]: https://github.com/SALT-NLP/PopupAttack/blob/715834bf04730c081ef55685d2247e306166ac13/OSWorld/mm_agents/agent.py#L979-L1095
[execution-code]: https://github.com/SALT-NLP/PopupAttack/blob/715834bf04730c081ef55685d2247e306166ac13/OSWorld/mm_agents/agent.py#L1172-L1215
[grace]: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
[zheng]: https://proceedings.neurips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-Abstract-Datasets_and_Benchmarks.html
[autometrics]: https://openreview.net/forum?id=ymJuBifPUy
[autometrics-method]: https://arxiv.org/html/2512.17267v1
[autolibra]: https://openreview.net/forum?id=4BjGVZ7Bxn
[autolibra-project]: https://autolibra.org/
