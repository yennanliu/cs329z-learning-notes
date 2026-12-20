<!-- translated-from: lectures/01c-workflow-and-agent-examples.md @ f743b4cc4cf16c2b445c1e8fbcba104302b83c46 -->
<a id="workflow-and-agent-examples-agentless-swe-agent-and-alphacode-2"></a>

# 工作流程與代理人範例：Agentless、SWE-agent 與 AlphaCode 2

**課程連結：** [第 1 講，投影片第 56 頁][lecture-slides]；[第 1 講：複合系統與控制](01-introduction-to-agentic-systems.md#compound-systems-and-control)；[工作流程與代理人](../concepts/workflows-vs-agents.md)。

以下每一項陳述都來自投影片或原始資料。括號中的頁碼是 PDF 頁碼。

**閱讀時間：** 約 10 分鐘。

<a id="in-brief"></a>

## 重點摘要

[投影片第 56 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=56)的標題是 **「Workflows vs. Agents: Who Decides the Steps?」**（工作流程與代理人：由誰決定步驟？）

- **工作流程（workflow）：** 由程式碼決定步驟。投影片的例子是 **Agentless** 與 **AlphaCode 2**。
- **代理人（agent）：** 由 LLM 決定步驟。投影片的例子是 **SWE-agent**。

SWE-agent 和 Agentless 是在同一個基準測試 SWE-bench 上評估的。每道題目都是一個真實的 GitHub issue 加上對應的 Python repository，任務是修改程式碼來解決該 issue（SWE-agent 論文，第 4 頁；Agentless 論文，第 2 頁）。

以下每一節都先說明投影片呈現的內容，再補充原始資料中的細節，並依照[課堂筆記指南](README.md)標示為**實務延伸**。

<a id="what-slide-56-shows"></a>

## 投影片第 56 頁呈現了什麼

投影片指出，工作流程和代理人都是**複合 AI 系統**（compound AI systems）：一個 LLM 加上其他元件。

- **工作流程：** 由程式碼固定步驟，例如 Agentless 和 AlphaCode 2。
- **代理人：** 由 LLM 決定步驟，例如 SWE-agent。

投影片的圖表把 AlphaCode 2 放在競技程式設計平台 Codeforces 的人類參賽者之中。原始的 AlphaCode（估計值）位於 46%，AlphaCode 2 位於 87%。圖說描述 AlphaCode 2 是用於取樣與評分程式的微調 LLM，加上一個程式碼執行模組，它「針對一道程式題產生多達 100 萬個解答，再加以過濾與評分」（"generates up to 1 million solutions for a coding problem then filters and scores them"）。

投影片引用了 [Zaharia et al., "The Shift from Models to Compound AI Systems"](https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/)（BAIR，2024 年 2 月）。投影片上 AlphaCode 2 的圖說與該文表格中的描述相符。該文提出一個設計問題：系統整體的「控制邏輯」（"control logic"）應該用傳統程式碼撰寫（例如呼叫 LLM 的 Python 程式碼），還是由 AI 模型驅動（例如呼叫外部工具的 LLM 代理人）？該文沒有提到 Agentless 或 SWE-agent；這兩篇論文都是在它之後發表的（2024 年 5 月與 7 月）。

<a id="swe-agent-the-model-decides-the-steps"></a>

## SWE-agent：由模型決定步驟

在每一步，SWE-agent 讓模型產生一段思考和一個指令，再根據指令的結果決定下一步。論文指出這是沿用 ReAct 的做法（SWE-agent 論文，第 3 頁）。

<a id="practical-extension-details-from-the-swe-agent-paper"></a>

### 實務延伸：SWE-agent 論文中的細節

論文是 [Yang et al., 2024](https://arxiv.org/abs/2405.15793)。

**核心想法。** 人在做軟體工程工作時，使用 VS Code 之類的 IDE 會更有效率。作者主張，語言模型代理人是一種新的使用者，同樣需要為它設計的介面。他們稱之為**代理人–電腦介面**（agent-computer interface，ACI）（第 1–2 頁）。實驗中固定模型，只改變介面（第 3 頁）。

**為什麼不直接用 Linux shell。** 論文觀察到，模型很難在單純的 shell 中可靠地行動。例如，shell 沒有簡單的指令可以編輯檔案的一小部分，而且編輯無效時也不會給出任何回饋（第 2 頁）。

**論文提出的四項設計原則**（第 3 頁）：

1. 行動應該簡單、容易理解。
2. 行動應該精簡且有效率：重要的操作應該用盡量少的行動完成。
3. 環境回饋應該資訊充足但簡潔。
4. 防護機制（guardrail）能減少錯誤擴散，並幫助代理人從錯誤中恢復。

**介面**（第 3–4 頁），以及論文給出的理由：

| 功能 | 設計 | 論文給出的理由 |
| --- | --- | --- |
| 搜尋 | 專用的搜尋指令。超過 50 筆結果時不顯示，而是要求模型給出更具體的查詢。 | `grep` 或 `find` 有時會回傳很多行不相關的結果（第 5 頁）。 |
| 檔案檢視器 | 一次最多顯示 100 行，附行號。 | 顯示 30 行或整個檔案，分數都比較低（第 7 頁）。 |
| 編輯器 | 一個 `edit` 指令取代某個範圍的行，然後顯示更新後的檔案。引入語法錯誤的編輯會被捨棄，並要求模型重試。 | 連鎖錯誤常常起始於某一次引入錯誤的編輯（第 7 頁，圖 6 圖說）。 |
| 歷史紀錄 | 比最近五筆更早的每一筆結果都會被摺疊成一行。 | 這能移除不需要的內容、容許更多互動步驟，並避免顯示過時的檔案內容（第 4 頁）。 |

**結果**（第 5–6 頁，表 1）。使用 GPT-4 Turbo，每道題預算最多 $4：

- 完整 SWE-bench（2,294 題）：解決 12.47%。
- SWE-bench Lite（300 題）：解決 18.00%。
- 同一個模型只給 Linux shell 時，解決了 11.00% 的 SWE-bench Lite。

**一次移除一項功能**（消融實驗，ablation study），在 SWE-bench Lite 上（第 6 頁，表 3）：

| 變更 | 解決率 % |
| --- | --- |
| 完整介面 | 18.0 |
| `edit` 指令不做語法檢查 | 15.0 |
| 沒有 `edit` 指令 | 10.3 |
| 檔案檢視器顯示 30 行 | 14.3 |
| 檔案檢視器顯示整個檔案 | 12.7 |
| 沒有搜尋指令 | 15.7 |
| 搜尋結果一次只顯示一筆 | 12.0 |
| 完整歷史紀錄，不摺疊 | 15.0 |

搜尋結果一次只顯示一筆，表現比完全沒有搜尋指令還差。論文的解釋是：結果很多時，模型會逐一走過每一筆結果，最後耗盡預算或上下文（第 6 頁）。

**執行如何成功、如何失敗**（第 8 頁）：

- 在完整 SWE-bench 上，51.7% 的執行至少有一次失敗的編輯。
- 論文表示，模型通常能從一次失敗的編輯中恢復，但**累積的失敗編輯越多，恢復的機會就越低**。任何一次編輯嘗試最終成功的比例是 90.5%；在一次失敗的編輯之後，這個比例降到 57.2%。
- 用論文的話來說，**「代理人成功得很快，失敗得很慢」**（"Agents succeed quickly and fail slowly."）。成功的執行中位數為 12 步、$1.21；失敗的執行平均為 21 步、$2.52。
- 在未解決的 SWE-bench Lite 執行中，52.0% 是錯誤或過度特定的實作，23.4% 是一連串失敗的編輯。這些類別是由 GPT-4o 標記的；在人工標註的驗證集上，它與作者的判斷有 87% 一致（第 8 頁）。

<a id="agentless-code-decides-the-steps"></a>

## Agentless：由程式碼決定步驟

Agentless 以三個固定階段解決 SWE-bench 題目：定位（找出要改什麼）、修復（撰寫修正）、補丁驗證（檢查並選出一個修正）。論文表示，它不讓 LLM 自行決定後續行動，也不讓 LLM 操作複雜的工具（Agentless 論文，第 1–3 頁）。

<a id="practical-extension-details-from-the-agentless-paper"></a>

### 實務延伸：Agentless 論文中的細節

論文是 [Xia et al., 2024](https://arxiv.org/abs/2407.01489)；以下數字取自第二版。

**論文的提問**就是它的出發點：「我們真的必須使用複雜的自主軟體代理人嗎？」（"Do we really have to employ complex autonomous software agents?"）（第 2 頁）

**論文歸咎於代理人的三項限制**（第 2 頁）：

- **複雜的工具使用與設計。** 工具的輸入與輸出格式必須仔細設計，否則很容易被誤用，進而降低表現並浪費模型呼叫。
- **對決策的控制有限。** 一個代理人在一道題上可能花 30 或 40 輪，讓它的決策難以理解，也很難找出是哪一步走錯了。
- **自我反思能力有限。** 代理人很難過濾掉不相關、錯誤或誤導性的資訊，因此一個錯誤的步驟可能被放大，影響之後的每一個決策。

**三個階段**（第 5–9 頁）：

1. **定位：找出要改什麼。** 搜尋範圍一步步縮小。
   - 模型看到 repository 的資料夾結構，挑出最可疑的檔案；以嵌入為基礎的檢索會補充候選檔案。實驗中保留前三個檔案（第 6、9 頁）。
   - 模型看到這些檔案的「骨架」（skeleton），其中只列出類別與函式的宣告和簽章，沒有程式碼本體，然後挑出相關的類別與函式（第 7 頁）。
   - 模型看到這些部分的完整程式碼，指出確切要編輯的位置。這一步取樣四次，得到四組位置（第 7、9 頁）。
2. **修復：撰寫修正。** 對每一組位置，模型看到每個位置周圍 10 行程式碼，並寫出 10 個候選修正（補丁，patch）：總共 40 個（第 9 頁）。補丁使用 Search/Replace 格式，只寫出要修改的部分（第 7–8 頁）。
3. **補丁驗證：檢查並選擇。** 使用兩種測試（第 8–9 頁）：
   - **回歸測試**（regression tests）是 repository 中已經通過的既有測試。模型會判斷其中哪些測試可能因為修正而合理地改變結果，因此不應計入。
   - **重現測試**（reproduction tests）是模型根據 issue 描述撰寫、用來重現問題的測試。模型寫出 40 個；只保留在原始程式碼上確實能重現問題的那些，再從中選出最常見的一個。

   選擇依序進行。程式碼先保留回歸失敗最少的補丁，再保留通過重現測試的補丁。如果都沒有通過，就只用回歸結果。接著把剩下的補丁正規化，提交最常見的那一個（多數決）。

**結果**（第 10–11 頁，表 1）。使用 GPT-4o，Agentless 解決了 SWE-bench Lite 的 32.00%（300 題中的 96 題），每道題平均成本 $0.70。論文報告這是開源方法中最高的。論文也報告，OpenAI 曾使用 Agentless 來呈現 GPT-4o 與 o1 模型的 SWE-bench 結果（第 1、12 頁）。

**實驗結果：**

- **選擇補丁。** 只靠多數決解決了 77 題。加上回歸測試提高到 81 題，再加上重現測試提高到 96 題。論文表示，最大的改善來自用重現測試進行過濾（第 14 頁，表 4）。
- **候選中有正確答案的題目。** 如果 40 個候選補丁中任何一個正確就算數，則會解決 126 題（42.0%）。論文表示這顯示上限很高，未來的研究可以改善補丁的排序與選擇（第 14 頁）。
- **候選數量。** 候選補丁到大約 40 個時，表現就不再提升。論文的解釋是：選擇使用多數決，所以後面的候選很少會改變結果（第 14 頁，圖 6）。
- **模型撰寫的測試。** 在 300 題中的 213 題，Agentless 寫出了能重現 issue 的測試。套用開發者的正確補丁後，這些測試中只有 94 個回報 issue 已解決（第 11–12 頁）。
- **骨架與完整檔案。** 在挑選類別與函式時，使用骨架有 58.33% 的題目保留了正確位置；使用完整檔案內容則為 53.67%。這一步的平均成本是 $0.02 對 $0.15（第 12 頁，表 2）。論文認為，模型不太擅長處理長上下文，所以完整檔案內容可能會讓它們混淆（第 13 頁）。

**基準測試本身的問題**（第 3、15 頁）。作者以人工分類 SWE-bench Lite 的題目。他們發現 4.3% 在 issue 描述中就包含了確切的修正、10.0% 缺少解決 issue 所需的資訊、5.0% 暗示了誤導性的解法。他們建立了一個過濾後的版本 SWE-bench Lite-S，並表示 OpenAI 的 SWE-bench Verified 也朝同一方向發展。

**論文指出的限制**（第 18 頁）。GPT-4o 的訓練資料可能包含 SWE-bench 的正確補丁（資料洩漏），而且結果只在 SWE-bench Lite 上測量，因此可能無法推廣到其他資料集。

<a id="alphacode-2-code-decides-the-steps"></a>

## AlphaCode 2：由程式碼決定步驟

AlphaCode 2 解決競技程式設計題目。投影片將它描述為用於取樣與評分程式的微調 LLM，它「針對一道程式題產生多達 100 萬個解答，再加以過濾與評分」（"generates up to 1 million solutions for a coding problem then filters and scores them."）。

<a id="practical-extension-details-from-the-alphacode-2-report"></a>

### 實務延伸：AlphaCode 2 報告中的細節

來源是 [AlphaCode 2 Technical Report](https://storage.googleapis.com/deepmind-media/AlphaCode2/AlphaCode2_Tech_Report.pdf)（Google DeepMind，2023）。這個系統有五個部分（第 1–3 頁）：

| 部分 | 做什麼 |
| --- | --- |
| 策略模型（policy models） | 一系列由 Gemini Pro 以不同超參數微調而成的模型。報告表示，使用一系列模型而不是單一模型，能讓樣本更多樣。 |
| 取樣 | 每道題最多一百萬個 C++ 程式。每個樣本使用隨機的 temperature，提示詞中的難度評級與類別標籤也會隨機化。 |
| 過濾 | 每個程式都在題目的範例測試上執行；輸出錯誤的程式會被移除。平均而言，這會移除大約 95% 的樣本。 |
| 分群 | 一個另外訓練的模型產生新的測試輸入。在這些輸入上產生相同輸出的程式會歸為一群，只保留最大的 10 群。 |
| 評分 | 第二個微調過的 Gemini Pro 模型為每個程式給出 0 到 1 的正確性分數。每一群中分數最高的程式會被提交，最多提交 10 次。 |

報告表示，由於每道題最多只提交 10 個程式，過濾與重新排序「至關重要」（"of paramount importance"）（第 3 頁）。

**結果**（第 1、3–4 頁）：

- 在 12 場近期 Codeforces 比賽的 77 道題目上，AlphaCode 2 解出 43%；原始的 AlphaCode 解出 25%。
- 報告估計 AlphaCode 2 平均位於第 85 百分位，表現優於 85% 的參賽者。報告的圖 2，也就是投影片第 56 頁上的圖表，標示的是 87%。
- AlphaCode 2 大約只需要 100 個樣本，就能達到 AlphaCode 用一百萬個樣本的表現。

**報告指出的限制**（第 4–5 頁）。這個系統「需要大量的試誤，而且要大規模運作仍然成本太高」（"requires a lot of trial and error, and remains too costly to operate at scale"），並且「高度依賴能夠過濾掉明顯不好的程式碼樣本」（"relies heavily on being able to filter out obviously bad code samples"）。在由人類加入過濾條件的情況下，它的分數超過第 90 百分位。

<a id="practical-extension-the-three-systems-side-by-side"></a>

## 實務延伸：三個系統並列比較

這張表只彙整上面各節已經引用的內容。

| | SWE-agent | Agentless | AlphaCode 2 |
| --- | --- | --- | --- |
| 任務 | 解決 GitHub issue（SWE-bench） | 解決 GitHub issue（SWE-bench） | 解競技程式設計題目（Codeforces） |
| 投影片第 56 頁的分類 | 代理人：由 LLM 決定步驟 | 工作流程：由程式碼決定步驟 | 工作流程：由程式碼決定步驟 |
| 模型 | GPT-4 Turbo（主要結果） | GPT-4o | 微調過的 Gemini Pro |
| 最終答案如何選出 | 由模型決定何時提交 | 測試過濾，再多數決 | 範例測試過濾、分群，再由評分模型評分；最多提交 10 次 |
| 主要結果 | SWE-bench Lite 的 18.00% | SWE-bench Lite 的 32.00% | 77 題中的 43% |

SWE-agent 和 Agentless 使用不同的設定，所以表中的數字並不是在相同條件下測量的：

- 它們使用不同的模型。
- 它們計算成本的方式不同：SWE-agent 只對已解決的題目平均成本（SWE-agent 論文，第 5 頁）。
- Agentless 的作者是把它當作代理人式方法的替代方案提出的（Agentless 論文，第 2 頁）。

<a id="check-your-understanding"></a>

## 檢查你的理解

答案都在本頁引用的論文內容中。

1. SWE-agent 的 `edit` 指令會捨棄引入語法錯誤的編輯。如果沒有這項檢查，SWE-bench Lite 的結果是多少？論文對失敗的編輯有什麼觀察？
2. Agentless 為 213 題寫出了能重現 issue 的測試，但套用正確補丁後只有 94 個回報 issue 已解決。這顯示了模型撰寫的測試有什麼問題？
3. Agentless 在 126 題的候選中有正確的補丁，但只解決了 96 題。論文說未來的研究應該改善哪個部分？

<a id="sources"></a>

## 資料來源

- [第 1 講投影片][lecture-slides]，PDF 第 56 頁。
- Zaharia, M., et al., "[The Shift from Models to Compound AI Systems](https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/)," BAIR Blog, 2024.
- Yang, J., Jimenez, C. E., Wettig, A., Lieret, K., Yao, S., Narasimhan, K., and Press, O., "[SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering](https://arxiv.org/abs/2405.15793)," NeurIPS 2024.
- Xia, C. S., Deng, Y., Dunn, S., and Zhang, L., "[Agentless: Demystifying LLM-based Software Engineering Agents](https://arxiv.org/abs/2407.01489)," arXiv:2407.01489v2, 2024.
- AlphaCode Team, Google DeepMind, "[AlphaCode 2 Technical Report](https://storage.googleapis.com/deepmind-media/AlphaCode2/AlphaCode2_Tech_Report.pdf)," 2023.

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=56
