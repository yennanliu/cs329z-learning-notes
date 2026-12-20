<!-- translated-from: lectures/04-tool-use.md @ 0e6436e44135a0f9ad0f37f39d9dde3a5dc6b307 -->
<a id="lecture-4-tool-use"></a>

# 第 4 講：工具使用

**課程資料：** [第 4 講投影片][lecture-slides] | [課堂錄影](https://youtu.be/s0S38lz6O7M) | [課程進度表](https://cs329z.stanford.edu/)

**閱讀時間：** 約 30 分鐘。**建議先讀：** [第 1 講：代理人迴圈](01-introduction-to-agentic-systems.md#the-agent-loop-and-its-components)與[第 3 講第 1 部分：為什麼需要 RAG](03-rag-and-agents.md#part-1-why-rag-and-how-the-pipeline-works-slides-9-22)，因為本講是從 RAG 結束的地方接續下去。

這份筆記涵蓋五個部分：工具為什麼有幫助、模型如何學會呼叫工具、工具使用如何擴展規模、標準介面，以及評估。

<details>
<summary>本頁如何引用來源</summary>

下方的投影片連結使用 PDF 頁碼。

口頭說明與課堂問答以帶時間戳記的連結引用，例如「課堂錄影，28:36」。這些補充內容是根據影片的自動字幕改寫，字幕可能有辨識錯誤。每個連結都從相關說明附近開始；請從該處往下看討論以掌握脈絡。實務延伸的內容另外標示。

</details>

<a id="part-1-from-rag-to-tools-pdf-pages-4-20"></a>

## 第 1 部分：從 RAG 到工具（PDF 第 4–20 頁）

<a id="what-rag-still-cannot-guarantee"></a>

### RAG 仍然無法保證的事

第 3 講說明了如何檢索（retrieval）證據並在答案中使用它。第 4 講一開始就把剩下的問題歸納為 RAG 系統可能失敗的三個地方（[PDF 第 4 與 13 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=4)）：

| 問題發生的位置 | 投影片中的例子 | 要問的問題 |
| --- | --- | --- |
| **檢索** | 漏掉需要的段落、索引過時，或搜尋暴露了使用者不該存取的資料。 | 正確、最新且有權限取得的證據，是否送到了讀取端？ |
| **讀取** | 相關事實埋在很長的上下文裡、附近不相關的文字讓模型分心，或來源彼此矛盾。 | 模型是否正確使用了證據？ |
| **迴圈** | 早期的錯誤影響後續選擇、系統缺乏停止規則，或檢索到的文字試圖改變系統的行為。 | 系統是否知道何時該繼續、何時該停止，或何時該拒絕來自來源的指示？ |

加入更多文件並不能解決這三個問題。投影片中的三個實驗說明了原因。

**位置實驗（[PDF 第 5–6 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=5)）**

- **設定：** 只有一個段落包含答案，其餘都是相關的干擾段落。每個問題會拿到 10、20 或 30 個段落（約 2K、4K 或 6K 個 token），答案段落則被移動到不同位置（第 6 頁的 x 軸）。
- **問題：** 在答案保證出現在上下文（context）中的情況下，答案的位置與周圍的干擾段落，會不會影響模型是否用上它？
- **結果：** 兩條基準線（baseline）框出了曲線的範圍：在沒有任何文件的情況下（閉卷），表現最好的模型 GPT-3.5-Turbo 約得 56%；只給答案段落時（oracle），約得 88.5%。加入干擾段落後，答案段落靠近上下文的開頭或結尾時準確率最高，位在中間時則下降。在 20 份與 30 份文件的設定中，GPT-3.5-Turbo 在最差位置的分數甚至低於閉卷基準線。模型的延長上下文版本與標準版本表現幾乎相同（[Liu et al., 2023](https://arxiv.org/abs/2307.03172)）。
- **[PDF 第 4 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=4)的問題（實務延伸）：** 讀取端：迷失在中間（Lost in the middle）、分心（Distraction）。

**檢索數量實驗（[PDF 第 7 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=7)）**

- **設定：** 一個檢索器（Contriever）為每個問題回傳前 *k* 個段落，*k* 從 5 到 50（x 軸）。黃線是檢索器的召回率；其他線是各模型的答題準確率。
- **問題：** 如果系統檢索更多段落，答題準確率會持續提升嗎？
- **結果：** 隨著 *k* 增加，檢索器的召回率持續上升，但圖中各模型的答題表現在大約 10–20 個段落後就趨於平緩；論文指出超過 20 個之後只多了約 1–1.5%（[Liu et al., 2023](https://arxiv.org/abs/2307.03172)）。這些是那些實驗設定下的結果，不是「應該檢索某個特定數量文件」的通用規則。
- **[PDF 第 4 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=4)的問題（實務延伸）：** 檢索端：召回率上限（Recall ceiling）；讀取端：迷失在中間、分心。

**引用研究（[PDF 第 8–9 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=8)）**

- **設定：** 四個生成式搜尋引擎（Bing Chat、NeevaAI、perplexity.ai、YouChat）回答相同的查詢，再由人評分這些回應（[Liu, Zhang, and Liang, 2023](https://arxiv.org/abs/2304.09848)）。
- **問題：** RAG 的答案可以引用來源，但這些引用本身也是模型生成的。它們實際上有多常真正支持答案？
- **結果：** YouChat 在感知效用（4.62 分，滿分 5 分）與流暢度（4.59 分）上得到最高評分，但它生成的句子中只有 11.1% 完全受到其引用支持（引用召回率），而它的引用中有 63.6% 支持其對應的句子（引用精確率）。一個答案可以看起來流暢又有用，但它生成的引用卻不一定能一致地支持它。要同時檢查被引用的來源是否存在，以及被引用的段落是否支持那個具體說法。
- **相關概念：** [檢索評估與答案依據](../concepts/retrieval-evaluation-and-grounding.md)。
- **延伸閱讀（[PDF 第 10 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=10)）：** 同樣的問題已經出現在研究出版界。[GPTZero](https://gptzero.me/news/neurips/) 回報 NeurIPS 2025 的錄取論文中至少有 100 筆幻覺引用。[ICLR 2026](https://blog.iclr.cc/2026/03/31/a-retrospective-on-the-iclr-2026-review-process/) 將投稿的參考文獻與書目資料庫及網路搜尋比對；由於自動檢查產生許多誤報，被標記的論文至少由三個人審查，確認有幻覺參考文獻的論文則被直接拒稿（desk-reject）。

**大海撈針測試（[PDF 第 11–12 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=11)）**

- **設定：** 把一則事實放在文件中不同的深度（y 軸），上下文長度對 Claude 2.1 是 1K–200K 個 token，對 GPT-4 是 1K–128K 個 token（x 軸）。綠色格子代表模型找回了這則事實。
- **問題：** 如果一則事實放得進上下文視窗（context window），模型就會找到並使用它嗎？
- **結果：** Claude 2.1 的準確率隨上下文長度增加而下降。GPT-4 則是在上下文很長、且事實放在文件 10–50% 位置時開始退化。把事實放進上下文視窗，並不能確保模型會使用它。
- **實務延伸：** Anthropic 後來指出，Claude 2.1 的漏答部分反映了它不願意根據一個格格不入的句子作答，並將此追溯到針對無依據答案的訓練；在模型回應的開頭加上一句話，就讓準確率從 27% 提升到 98%（[Anthropic](https://claude.com/resources/articles/claude-2-1-prompting)）。
- **[PDF 第 4 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=4)的問題（實務延伸）：** 讀取端：迷失在中間。

**課堂問答：為什麼位置會影響答案？** 被問到直覺上的解釋時，講者指出模型難以處理長距離依賴，以及已觀察到的位置偏誤，並用人類的近因偏誤作類比（[課堂錄影，14:56](https://youtu.be/s0S38lz6O7M?t=896)）。這些是提出的可能解釋，並不是已證實、能說明每個模型行為的因果解釋。在接下來的對話中，她仍然建議用檢索取得外部知識，並搭配針對任務的消融實驗（ablation），以及對位置效應與不安全檢索內容的有效性檢查（[課堂錄影，16:13](https://youtu.be/s0S38lz6O7M?t=973)）。這些失敗例子的用意是促使我們測試整個流程，而不是放棄檢索。

<a id="why-give-a-model-tools"></a>

### 為什麼要給模型工具？

工具在三個不同的邊界上擴展模型的能力（[PDF 第 17 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=17)）：

| 限制 | 工具範例 | 工具提供了什麼 |
| --- | --- | --- |
| 模型在精確或大型計算上可能不可靠。 | 計算機、程式碼直譯器、符號求解器 | 一個可執行的操作，其結果可以被檢查。 |
| 答案取決於模型訓練時沒有的資訊。 | 搜尋、內部檢索、即時 API | 最新的、長尾的或私有的證據。 |
| 任務需要存取模型以外的東西。 | 資料庫查詢、瀏覽器、時鐘、感測器 | 一種觀察或操作外部系統的方式。 |

[任務複雜度圖表（PDF 第 16 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=16)說明了為什麼要求模型用文字完成所有計算或多步推演，在問題規模變大時可能很脆弱。工具並不會讓整個代理人自動變得正確：它仍可能選錯工具、給錯參數，或誤讀一個有效的結果。本講後面的部分會檢視這些失敗。

檢索本身就是一種工具使用。從 RAG 走向工具，是擴展系統能做的事，而不是在「搜尋」與「呼叫工具」之間二選一。

<a id="what-happens-in-a-tool-call"></a>

### 一次工具呼叫中發生了什麼？

本講把 LM 使用的工具描述為透過函式介面暴露的外部程式：模型生成一個呼叫及其參數，程式在模型之外執行，然後把結果傳回來（[PDF 第 18 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=18)）。[情境表（PDF 第 19 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=19)包含知識存取、計算、與世界互動、非文字任務，以及專門模型。

以[計算機範例（PDF 第 20 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=20)來說：

1. 使用者要求計算 `17,423 * 892`。
2. 模型請求以該算式呼叫計算機。外圍的應用程式執行它並回傳 `15,541,316`。
3. 模型在答案中使用這個回傳值。

![第 4 講的計算機範例分成四步：使用者要求計算 17,423 × 892，模型提出一個計算機呼叫但沒有執行任何東西，應用程式執行該呼叫並回傳 15,541,316，模型再用回傳值作答。](../resources/tool-call-proposal-and-execution.svg)

**實務延伸：** [你的第一個代理人迴圈](../examples/first-agent/README.md)用一個本機模型、一個計算機和一個詞彙查詢工具來執行這段交換，並印出每個提出的呼叫及其結果。

模型的請求並不等於執行本身。外圍的應用程式決定有哪些工具可用，並把結果傳回去。在限制更多的[工作流程（workflow）](../concepts/workflows-vs-agents.md)中，可以由程式碼選擇呼叫，再讓模型解讀結果；由誰選擇呼叫是另一個獨立的設計決策。

**課堂問答：型別檢查和介面版本控制怎麼辦？** 一位學生問，以文字表達的工具呼叫是否會失去型別化介面的保護，尤其是在語意改變時。講者承認，模型可能會捏造函式名稱或參數，就像它可能捏造引用一樣；外部的型別檢查可能會拒絕生成的呼叫（[課堂錄影，28:36](https://youtu.be/s0S38lz6O7M?t=1716)）。這段對話指出了一種失效模式（failure mode），但沒有提供完整的語意版本控制解法。用文字描述工具，並不會免除主機端檢查的必要；第 3–4 部分會區分結構驗證與用來暴露工具的介面。

**課堂問答：模型可以自己建立工具嗎？** 講者說，即時生成介面或程式是可能的，而不一定總是選擇既有的工具。她隨即提醒，生成的工具可能含有幻覺，而看似發明的東西可能只是重現先前學到的內容（[課堂錄影，29:46](https://youtu.be/s0S38lz6O7M?t=1786)）。這比下面固定工具的例子涵蓋更廣的可能性。**實務延伸：** 生成的程式碼仍然需要執行邊界、測試與適當的權限；提出一個新工具並不代表被授權執行它。

<a id="what-to-carry-forward"></a>

### 要帶走的重點

- 檢索更多文字可以提高找到證據的機會，但不一定會提升模型使用證據的能力。
- 工具提供模型以外的計算、資訊與行動，但呼叫本身及其結果仍需要檢查。
- 區分模型提出的呼叫，與應用程式對該呼叫的執行。

**學習檢核：** 如果一個代理人需要今天的匯率，然後還要計算總額，它需要哪兩種工具能力？即使兩個工具都回傳有效結果，還可能出什麼錯？

<a id="part-2-learning-to-call-tools-pdf-pages-22-35"></a>

## 第 2 部分：學習呼叫工具（PDF 第 22–35 頁）

第 1 部分展示了工具呼叫的樣貌。這一部分要問的是，模型如何學會**請求哪個工具、何時請求、提供什麼參數，以及如何使用結果**。本講用了兩種研究方法：Toolformer 與 ToolkenGPT。它們是訓練工具使用行為的方式，並不表示每個應用程式都必須讓模型選擇每一次呼叫。

<a id="toolformer-keep-calls-that-help"></a>

### Toolformer：保留有幫助的呼叫

[Toolformer（PDF 第 22–28 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=22)從一般文字以及每個 API 的少量範例開始，然後透過三個步驟建立訓練資料：

1. **提出候選呼叫。** 在文字中可能的位置，模型取樣（sampling）API 呼叫及其參數。在投影片的例子中，它考慮問一個問答工具：匹茲堡還有什麼別稱。
2. **執行呼叫。** API 回傳實際結果。關於匹茲堡的問題回傳「Steel City」；另一個候選問題回傳「United States」。
3. **依有用程度過濾。** 比較模型在有該結果與沒有該結果的情況下，預測*真實後續文字*的表現。當回傳的資訊幫助夠大時就保留這個呼叫，然後在保留下來的範例上進行微調（fine-tuning）。

[方法示意圖（PDF 第 24 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=24)沿著這三個步驟一路走到擴充後的訓練資料。

![Toolformer 在文字「Pittsburgh is also known as the Steel City」上的三個步驟：取樣兩個候選呼叫，執行它們得到 Steel City 與 United States，只保留答案有幫助的那個呼叫。下方顯示「the Steel City」的損失：沒有呼叫時為 2.5，有呼叫但沒有答案時為 2.1，有答案時為 0.8，因此有用程度為 min(2.5, 2.1) 減 0.8，即 1.3。](../resources/lecture-04/toolformer-filtering.svg)

*根據 [PDF 第 24 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=24)的方法示意圖與 [PDF 第 28 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=28)的計算範例重繪。投影片展示的是 [Schick et al., Toolformer](https://arxiv.org/abs/2302.04761) 的 Figure 2 及其過濾範例。*

<a id="how-are-loss-and-usefulness-calculated"></a>

#### 損失與有用程度如何計算？

Toolformer 的訓練文字中已經有實際的後續文字。對每一個下一個 token，它檢查模型在給定前文時，分配給*正確* token 的機率。該 token 的損失是 `-log(probability of the correct token)`：機率越高，損失越低。[過濾公式（PDF 第 27 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=27)把後續文字上加權後的 token 損失合併起來。損失值不是由人指定的。

**口頭說明：為什麼要對後續 token 加權？** 講者解釋，權重會隨距離衰減：緊接在呼叫之後的 token 權重較高，距離較遠的 token 權重較低（[課堂錄影，38:24](https://youtu.be/s0S38lz6O7M?t=2304)）。白話來說，這個過濾器強調的是回傳的資訊是否有助於模型接下來要寫的文字，而不是讓之後的每個 token 都同等重要。

在[計算範例（PDF 第 28 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=28)中，實際的後續文字是「the Steel City」。Toolformer 計算它的損失三次，每次改變模型事先看到的內容：

| 後續文字之前的上下文 | 損失 |
| --- | ---: |
| 「Pittsburgh is known as」（沒有呼叫） | `2.5` |
| 同樣的文字加上提出的問答呼叫，但沒有答案 | `2.1` |
| 同樣的文字加上呼叫及其答案「Steel City」 | `0.8` |

即使工具什麼都沒回傳，光是提出的問題本身就可能暗示接下來的字詞。為了衡量*答案*帶來的貢獻，Toolformer 把執行過的呼叫與兩條基準線中較好（損失較低）的那一條比較：`min(2.5, 2.1) - 0.8 = 1.3`。這個改善量稱為**有用程度（usefulness）**。如果它達到過濾門檻，Toolformer 就把該呼叫保留在訓練資料中。像「United States」這樣的結果無助於預測「the Steel City」，會被過濾掉。有用程度是一個**訓練資料篩選分數**，不是事實性檢查、安全檢查，也不是用來核准即時行動的分數。

**課堂問答：這是否取決於 API 實際回傳的內容？** 一位學生問到，當外部伺服器可能提供快取的答案時，這個方法的穩健性如何。講者確認呼叫確實會被執行，且過濾使用的是回傳的結果；她也提出伺服器中斷、格式錯誤的請求、錯誤與錯誤數值等複雜情況（[課堂錄影，41:12](https://youtu.be/s0S38lz6O7M?t=2472)）。她在這裡沒有建立快取新鮮度的保證或復原策略。過濾分數反映的是觀察到的回應對預測的影響，因此不應被視為對外部服務的獨立驗證。

[結果（PDF 第 29–31 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=29)顯示在數個受評估的任務上有所提升，包括事實補全、問答與數學。圖表也顯示提升幅度因任務與模型大小而異；它們並沒有證明 Toolformer 一定勝過更大的模型，或工具使用對每個問題都有幫助。

<a id="toolkengpt-represent-a-tool-as-a-token"></a>

### ToolkenGPT：把工具表示成 token

[ToolkenGPT（PDF 第 32–34 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=32)為每個工具配置一個特殊 token，稱為 *toolken*，並學習它的表示。當模型預測下一個 token 時，可以選擇一個 toolken 而不是一般的字詞。這個選擇會觸發以下流程：

1. 生成暫停，系統切換到工具模式的提示詞。
2. 模型利用該提示詞中的範例補全工具的參數。
3. 工具在模型之外執行。
4. 回傳值被放回上下文中，讓模型繼續作答。

例如，[示意圖（PDF 第 32 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=32)顯示模型選擇 `square` toolken、填入 `16`、收到 `256`，然後繼續描述面積的句子。

![ToolkenGPT 的循環：在推理模式中，下一個 token 是 toolken [square]；步驟 1 切換到工具模式，模型在其中補全 square(16)；步驟 2 在模型之外執行它，回傳 256；步驟 3 把 256 放回文字中，文字接著寫出「the area is 256 square feet」。](../resources/lecture-04/toolkengpt-mode-switch.svg)

*根據 [PDF 第 32 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=32)的示意圖重繪，出自 [Hao et al., ToolkenGPT](https://papers.nips.cc/paper_files/paper/2023/file/8fd1a81c882cd45f64958da6284f4a3f-Paper-Conference.pdf)。這裡簡化為平方的步驟；在投影片上，模型會先以 (64, 48) 呼叫一個 GCD toolken。*

<a id="how-does-the-model-know-when-to-switch"></a>

#### 模型如何知道何時切換？

訓練範例會標出工具呼叫應該出現的位置。在[訓練投影片（PDF 第 34 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=34)中，一般文字與它的工具使用目標是對齊的：

| | 結果之前 | 結果的第一個 token | 結果的其餘 token | 結果之後 |
| --- | --- | --- | --- | --- |
| 原始文字 | `the area is` | `2` | `5`, `6` | `square feet` |
| 訓練目標 | `the area is` | `[square]` | `[N/A]`, `[N/A]` | `square feet` |

這個範例告訴模型，要在結果 `256` 即將出現**之前**預測 `[square]`。`[N/A]` 代表結果的其餘 token 在訓練損失中會被忽略：數值由工具而不是模型提供。這類成對範例可以來自標註過的工具呼叫，或生成的示範資料。訓練會調整 toolken 的表示，使它在該工具應該執行的上下文中更容易被選中；[ToolkenGPT 論文](https://papers.nips.cc/paper_files/paper/2023/file/8fd1a81c882cd45f64958da6284f4a3f-Paper-Conference.pdf)明確說明原始模型的參數保持凍結。

在推論（inference）時，模型會從一般字詞與可用的 toolken 中選擇下一個 token（[PDF 第 33 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=33)）。預測出 `[square]` 就是切換本身：外圍系統暫停生成、在工具模式中要求參數、執行 `square(16)`、插入 `256`，然後繼續。模型裡並沒有另一條先決定是否要切換的規則，而且這個預測可能是錯的。

[比較（PDF 第 35 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=35)列出 ToolkenGPT 在數學與函式呼叫任務上的結果，並畫出隨可用工具數量增加時的表現。這些是論文設定下的基準測試（benchmark）結果，不保證在另一個系統中加入更多工具時仍能維持準確率。

**課堂問答：為什麼多跳工具使用比較難？** 這裡的*多跳（multi-hop）*是指需要一連串的工具，而不是單一呼叫。講者提出兩個造成困難的原因：可能的呼叫序列數量增長得非常快，而且訓練範例通常展示的是個別呼叫，而不是部署時預期會出現的較長序列。她強調搜尋空間的大小是一個主要的擔憂（[課堂錄影，49:11](https://youtu.be/s0S38lz6O7M?t=2951)）。這說明了為什麼在個別呼叫上成功，並不代表有能力選擇並完成整條呼叫鏈；但它並沒有指出每一種多跳失敗都有一個已被證實的原因。

<a id="compare-the-two-approaches"></a>

### 比較兩種方法

| | Toolformer | ToolkenGPT |
| --- | --- | --- |
| 如何學習工具使用 | 生成候選呼叫、執行它們、保留那些*結果*有助於預測文字的呼叫，然後微調。 | 為每個工具學習一個特殊 token；預測出該 token 就會讓模型切換到工具模式。 |
| 參數出現在哪裡 | 在被保留為訓練文字的取樣 API 呼叫中。 | 在選中 toolken 之後，利用工具模式提示詞填入。 |
| 應用程式仍然要做什麼 | 執行被請求的工具並回傳結果。 | 切換模式、執行被選中的工具，並回傳結果。 |

**課堂問答：token 層級的工具使用和代理人迴圈是同一回事嗎？** 一位學生問，目前的代理人是在生成過程中切換到工具，還是跨回合選擇工具。講者區分了這裡介紹的、由 token 觸發的方法，與更廣泛的代理式（agentic）系統：後者會選擇工具、檢查結果，並可能改試另一個工具（[課堂錄影，43:54](https://youtu.be/s0S38lz6O7M?t=2634)）。這兩者描述的是系統的不同層次：模型如何發出請求，以及重複的請求與觀察（observation）如何被組織起來。學會一種呼叫的表示方式，本身並不會決定外圍代理人的控制流程。

**給建構者的重點：** 學會請求工具，與決定應用程式是否應該執行該請求，是兩件不同的事。如果工作流程已經知道要執行哪個工具或查詢，這個選擇可以留在程式碼中；模型可以專注於解讀回傳的證據。更廣泛的設計選擇請見[工作流程與代理人的比較](../concepts/workflows-vs-agents.md)。

這些方法共通的可重複使用決策，請見[學習與選擇工具](../concepts/learning-and-selecting-tools.md)。

**學習檢核：** 一個計算機呼叫的參數有效，但其結果無助於預測接下來的文字。Toolformer 會把它保留為訓練範例嗎？在 ToolkenGPT 中，從預測出 toolken 到收到工具結果之間發生了什麼？

<a id="part-3-scaling-to-many-tools-pdf-pages-37-45"></a>

## 第 3 部分：擴展到大量工具（PDF 第 37–45 頁）

當有數千個可用的 API 時，模型會面臨另一個問題：找到相關的介面，並使用它真實的名稱與參數。投影片介紹 ToolLLM 與 Gorilla 作為處理這個規模問題的兩種方法。兩者都使用關於 API 的訓練資料；檢索也可以縮小針對特定請求所顯示的文件範圍。

<a id="toolllm-retrieve-candidate-apis"></a>

### ToolLLM：檢索候選 API

[ToolLLM 示意圖（PDF 第 37–38 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=37)區分了三個部分：

[![ToolBench 概覽：左側是 API 蒐集與訓練；右側是 API 檢索、重複的工具呼叫與評估](../resources/toolbench/overview.png)](../resources/toolbench/overview.png)

*ToolBench 概覽，依 [Apache License 2.0](../resources/toolbench/LICENSE) 授權，未經修改轉載自 [OpenBMB/ToolBench](https://github.com/OpenBMB/ToolBench/blob/d56fdd89faf8c91fa135090b212bb9057ee5cfc2/assets/overview.png)。點選圖片可查看完整大小。本講在 PDF 第 37–38 頁分別展示它的兩半。*

1. **ToolBench** 蒐集了超過 16,000 個真實世界的 API，並建立用於訓練與評估的指示和解題軌跡。
2. **ToolLLaMA** 是在這些工具使用軌跡上微調的 LLaMA 模型。
3. **API 檢索器**為新的指示推薦相關的 API。接著 ToolLLaMA 使用檢索到的候選 API，在給出最終答案之前可能會進行多次呼叫。

檢索器之所以重要，是因為模型不必在每個提示詞中都收到整份 API 目錄。這類似[第 3 講的檢索流程](03-rag-and-agents.md)：先找出有用的子集，再讓模型使用它。這也產生了一種依賴：如果檢索器漏掉需要的 API，模型可能永遠看不到它的文件。

**課堂問答：較小的模型能不能在拿不到較大模型隱藏推理的情況下向它學習？** 被問到在無法取得內部推理軌跡時如何建立特定領域的訓練資料，講者描述了一個分階段的合成資料流程：生成一個涉及特定工具的使用者請求，詢問一個能力強的模型會如何解決這個具體任務，再把得到的範例用於監督式微調（SFT）。她將這裡所說的*蒸餾（distillation）*與傳統的知識蒸餾區分開來，並明確表示這個流程不需要存取內部推理軌跡（[課堂錄影，53:26](https://youtu.be/s0S38lz6O7M?t=3206)）。生成的任務解題過程是被當作示範的輸出，而不是對模型內部運算的特權存取。這段討論提出的是一種建構資料的方式；它不保證學生模型能比得上老師模型，也不保證合成的示範是正確的。

<a id="gorilla-use-documentation-without-blindly-trusting-it"></a>

### Gorilla：使用文件，但不盲目信任它

[Gorilla 範例（PDF 第 39–41 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=39)展示了這種失效模式：一個 API 呼叫可能看起來合理，卻用了不支援的參數，甚至用錯了函式庫。Gorilla 的訓練集包含來自 Hugging Face、PyTorch Hub 與 TensorFlow Hub 的 1,645 筆 API 條目，欄位包括名稱、參數、需求、範例與描述。GPT-4 從這些條目生成了合成的指示/API 配對（[PDF 第 41 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=41)）。

在[感知檢索的訓練（retrieval-aware training，PDF 第 42 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=42)中，模型在微調時也會看到檢索到的 API 文件。有些檢索到的文件相關，有些則不相關；目標答案仍然是正確的 API 呼叫。目的是學會何時該使用檢索到的文件，何時該忽略不匹配的文件。在推論時，Gorilla 可以只根據請求產生 API 呼叫，也可以搭配檢索到的文件。當 API 變動的速度快於模型重新訓練的速度時，這一點很重要，但這並不會讓每份檢索到的文件都變得可靠。

<a id="check-the-calls-structure-not-just-its-appearance"></a>

### 檢查呼叫的結構，而不只是外觀

本講的 [AST 示意圖（PDF 第 43 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=43)把 API 呼叫轉換成*抽象語法樹（abstract syntax tree）*：一種表示函式路徑與參數的結構化形式。將這棵樹與 API 目錄比對，可以檢查呼叫是否使用了真實的介面與必要參數，同時允許選用參數有所不同。在 Gorilla 的評估中，呼叫一個捏造的 API 算是**幻覺（hallucination）**；以錯誤方式呼叫真實的 API 則算是**錯誤（error）**。一個呼叫可以是合法的 Python，卻仍然無法通過其中任一項檢查。

[結果（PDF 第 44 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=44)比較了不同檢索設定下的準確率與幻覺率。在投影片中使用 GPT 檢索器的結果裡，Gorilla 在 Torch Hub 與 Hugging Face 上略高於圖中其他模型，而 GPT-3.5 在 TensorFlow Hub 上略高。檢索品質會改變整體結果，因此要把每張圖表與其 API 集合和檢索器設定一起解讀，而不是當成通用排名。在這裡，結構比對是一種評估方法，不能取代執行時期的授權或行動驗證；請見[結構化輸出與驗證](../concepts/structured-output-and-validation.md)。

[摘要表（PDF 第 45 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=45)把第 2–3 部分的四種方法並列比較：

| 方法 | 呼叫如何表示 | 訓練的是什麼 | 回報的工具規模 |
| --- | --- | --- | --- |
| Toolformer | 包含 API 呼叫的文字 | 在過濾後的呼叫範例上微調的模型 | 5 個工具 |
| ToolkenGPT | 每個工具一個特殊 token | 工具 token 的嵌入（embedding） | 234 個工具 |
| ToolLLM | ReAct 風格的工具使用軌跡 | ToolLLaMA，並搭配一個 API 檢索器 | 超過 16,000 個 API |
| Gorilla | API 呼叫文字或程式碼 | 在指示/API 配對上微調的模型，可選擇搭配檢索到的文件 | 約 1,600 個 API |

這些數字描述的是論文所評估的設定，不是容量上限，也不代表某種方法總是勝出。**學習檢核：** 如果代理人必須從數千個不斷變動的 API 中做選擇，檢索少數幾份候選 API 文件能幫上什麼忙？在模型提出呼叫之後，應該檢查哪兩種不同的錯誤？

<a id="part-4-standard-interfaces-pdf-pages-47-56"></a>

## 第 4 部分：標準介面（PDF 第 47–56 頁）

第 2–3 部分著重在教模型認識工具。[過渡投影片（PDF 第 47 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=47)提出了不同的問題：應用程式如何在執行時期*描述並連接*工具，而不必為每個 API 訓練一個新模型？[三種介面的比較（PDF 第 48 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=48)從 REST、函式呼叫（function calling）一路講到 Model Context Protocol（MCP）。

<a id="three-interfaces-one-possible-workflow"></a>

### 三種介面，一個可能的工作流程

假設使用者詢問史丹佛的天氣。這些介面可以是同一個系統中的不同層：

| 層 | 投影片中的例子 | 誰使用它？ |
| --- | --- | --- |
| **REST API** | `GET /v1/current?city=Stanford` 透過 HTTP 回傳天氣資料（[PDF 第 49 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=49)）。 | 應用程式碼與天氣服務溝通。 |
| **函式呼叫** | 模型依照工具 schema 提出 `get_weather` 並帶上 `{"city":"Stanford"}`（[PDF 第 50 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=50)）。 | 主機應用程式檢查參數、分派呼叫，並把結果回傳給模型。 |
| **MCP** | 客戶端用 `tools/list` 詢問伺服器暴露了哪些工具，再用 `tools/call` 呼叫其中一個（[PDF 第 53–54 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=53)）。 | 主機可以探索並呼叫相容 MCP 伺服器所提供的工具。 |

這些並不是互斥的替代方案。一個 MCP 伺服器可能暴露一個 `get_weather` 工具，而其實作是呼叫一個 REST API。函式呼叫描述的是模型提出的行動；模型的輸出與 MCP 請求都不是天氣服務的 HTTP 回應。單純的 REST 端點本身並不提供可直接給模型使用的工具描述，不過服務*可以*發布機器可讀的 [OpenAPI 規格](https://spec.openapis.org/oas/latest.html)。

<a id="practical-extension-make-tool-choices-legible"></a>

### 實務延伸：讓工具選擇清晰可辨

介面告訴主機如何呼叫工具，但模型仍需要能區分它可以請求的各個工具。在一個任務排程器中，`task.create` 與 `task.cancel` 應該有說明各自適用時機的描述，以及指定必要參數的 schema。一致的命名可以讓目錄更容易瀏覽；但描述與範例仍必須能區分功能重疊的操作。這是一項實務上的設計考量，並不是第 4 講投影片所建立的結論。

[工具可辨識性概念筆記](../concepts/tool-legibility.md)把這個問題延伸到選擇之外：代理人能否發現某項能力、正確呼叫它、解讀有界的結果、從失敗中復原，並驗證其效果？這篇筆記取材自一篇外部的執行框架（harness）工程文章，而不是課程投影片。

<a id="mcp-host-client-server"></a>

### MCP：主機、客戶端、伺服器

在[架構圖（PDF 第 52 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=52)中，**主機（host）** 是 AI 應用程式，**MCP 客戶端（client）** 管理從該主機出發的一條連線，**MCP 伺服器（server）** 則暴露各種能力。一個主機可以連接多個本機或遠端伺服器。伺服器可以暴露工具、資源與提示詞；本講這一部分聚焦在工具上。

![一個 MCP 主機（即 AI 應用程式）包含四個 MCP 客戶端。客戶端 1 連接到本機伺服器 A，例如檔案系統；客戶端 2 連接到本機伺服器 B，例如資料庫；客戶端 3 和 4 都連接到遠端伺服器 C，例如 Sentry。](../resources/lecture-04/mcp-architecture.svg)

*根據 [PDF 第 52 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=52)的架構圖重繪。*

**口頭補充圖解：四個客戶端代表四個使用者嗎？** 講者強調，圖中的四個客戶端代表的是連線，而不是四個人。其中兩條連線可以指向同一個伺服器。客戶端負責協定層面的工作，例如交握、列出工具、轉送呼叫與回傳結果（[課堂錄影，1:10:14](https://youtu.be/s0S38lz6O7M?t=4214)）。請把這張圖理解為 AI 應用程式內部的連線管理，而不是使用者或獨立代理人的數量。

工具流程有兩個步驟：

1. **探索：** `tools/list` 回傳可用的工具及其名稱、描述與輸入 schema（[PDF 第 53 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=53)）。這讓主機知道每個工具預期哪些參數。
2. **執行：** `tools/call` 指名一個已列出的工具，並提供符合其 schema 的參數。伺服器的結果會經由主機傳回給模型（[PDF 第 54 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=54)）。

這個協定讓相容的客戶端與伺服器之間的探索與呼叫方式標準化。主機仍然要決定連接哪些伺服器、向模型暴露哪些工具，以及一個提出的呼叫是否應該執行。schema 描述的是輸入的形狀；它本身並不授權呼叫，也不能證明參數值是恰當的。

<a id="practical-extension-mcp-and-agent-skills"></a>

### 實務延伸：MCP 與代理人技能

**代理人技能（agent skill）** 提供針對特定任務的指示，例如何時執行檢查，以及如何解讀檢查結果。**MCP** 則提供一種標準方式，讓主機探索並呼叫伺服器所暴露的能力。兩者回答的是不同的問題，而且可以結合使用：技能可以告訴代理人如何調查一個問題，而檢查則可以透過 MCP、其他工具介面或應用程式碼提供。單靠技能或 MCP 都無法驗證一個提出的行動，也不會授予執行它的權限。

<a id="wrapping-a-course-api-two-permission-boundaries"></a>

### 包裝課程 API：兩道權限邊界

[課程 LMS 範例（PDF 第 55 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=55)把 `GET /assignments` 與 `POST /grade` 等 REST 路由對應到 MCP 工具。投影片使用 LMS 的 OpenAPI 描述來建立包裝層。這說明了如何重用既有的服務介面；路由到工具的對應與生成的名稱仍需要審查，尤其是像評分這樣的寫入操作。

[身分驗證示意圖（PDF 第 56 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=56)區分了兩種憑證：

| 邊界 | 投影片中的憑證 | 它回答的問題 |
| --- | --- | --- |
| 代理人/主機到 MCP 伺服器（**入站**） | `AGENT_TOKEN` | 這個呼叫者可以使用此伺服器嗎？ |
| MCP 伺服器到 LMS REST API（**出站**） | `LMS_TOKEN` | 這個伺服器可以存取 LMS 嗎？ |

![代理人以 AGENT_TOKEN 跨越入站邊界抵達課程 MCP 伺服器：這個呼叫者可以使用此伺服器嗎？伺服器以 LMS_TOKEN 跨越出站邊界抵達 LMS REST API：這個伺服器可以存取 LMS 嗎？](../resources/lecture-04/mcp-two-tokens.svg)

*根據 [PDF 第 56 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=56)的示意圖重繪。每道邊界旁的問題來自上表。*

MCP 伺服器驗證入站的呼叫者；LMS 則授權伺服器的出站請求。即使兩個憑證都有效，應用程式仍可以在 `post_grade` 這類工具修改資料之前，要求另外的驗證或人工核准。這種核准政策是系統設計上的選擇，不是介面會自動賦予的東西。

這些層之間的關係，包括代理人技能的定位，請見[工具介面與執行邊界](../concepts/tool-interfaces-and-execution-boundaries.md)。

**學習檢核：** 一個代理人以一個有效的 JSON 參數物件提出 `post_grade`。由哪個元件執行這個呼叫？除了 JSON 的形狀之外還必須檢查什麼？為什麼入站與出站的憑證不同？

<a id="part-5-evaluating-tool-use-pdf-pages-58-68"></a>

## 第 5 部分：評估工具使用（PDF 第 58–68 頁）

一個看起來有效的工具呼叫，只是成功完成任務的其中一環。最後幾張投影片比較了幾種評估：檢查呼叫本身、檢查較長的工具使用軌跡，以及檢查對話結束後留下的狀態。[BFCL 排行榜圖片（PDF 第 58 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=58)是 **2025 年 11 月的快照**，不是目前的排名。

<a id="three-benchmarks-three-views-of-success"></a>

### 三個基準測試，三種成功的觀點

| 基準測試 | 讓代理人經歷什麼 | 檢查什麼 |
| --- | --- | --- |
| **BFCL** | 在多個函式中做選擇、進行單一或平行呼叫、在沒有適用函式時放棄呼叫，以及處理多回合或有狀態的任務（[PDF 第 59–60 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=59)）。 | 依任務而定，用抽象語法樹（AST）比對呼叫、執行函式，或檢查產生的狀態。 |
| **ToolBench / ToolEval** | 使用一個大型真實 API 目錄完成指示，包括單一工具與多工具任務（[PDF 第 61–62 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=61)）。 | ToolEval 估計指示是否已完成，並用自動化評估器比較答案/軌跡品質（[ToolBench 原始資料](https://github.com/OpenBMB/ToolBench#evaluation-with-tooleval)）。 |
| **τ-bench** | 在使用領域工具並遵守政策（例如航空公司的訂位規則）的同時，與模擬使用者對話（[PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=63)）。 | 將最終的資料庫狀態與標註的目標狀態比較；重複試驗以衡量一致性。 |

[BFCL 範例（PDF 第 60 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=60)把一項容易被忽略的能力具體化：正確的回應可能是**不呼叫任何工具**。如果使用者要求乘法，但只有 `add(a, b)` 可用，那麼捏造 `mult` 或呼叫 `add` 都是錯的。另一個範例需要兩次 `add` 呼叫，所以只選對一次函式仍然不完整。除了較簡單的呼叫比對案例之外，BFCL 也包含多回合與代理式的評估（[BFCL 論文](https://proceedings.mlr.press/v267/patil25a.html)）。

ToolBench 的 [API 階層（PDF 第 62 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=62)把類別、工具與個別 API 分組。它的任務可能需要一個 API，或依序使用多個 API。[ToolBench 專案](https://github.com/OpenBMB/ToolBench)將 ToolEval 的通過率與偏好/勝率判斷描述為對最終答案或行動序列的自動化評估。這些判斷適合用來比較較長的軌跡，但與檢查一個獨立的資料庫目標狀態並不相同。投影片的標題寫 **16k APIs**，而項目符號寫 **6000+**；所連結的專案回報其已發布的目錄有 16,464 個 API，因此確切數字應該搭配資料集版本來解讀。

<a id="τ-bench-did-the-conversation-achieve-the-right-state"></a>

### τ-bench：對話是否達到了正確的狀態？

在[航空公司範例（PDF 第 63 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=63)中，使用者要求更改航班。代理人讀取訂位紀錄，發現該票價無法更改。它說明可用的替代方案並詢問使用者；在使用者把請求縮小為取消之後，代理人呼叫取消工具。一個好的評估必須考量**政策**、**使用者更新後的指示**以及**最終的訂位狀態**，而不只是 `cancel_reservation` 的參數格式是否正確。原始的 [τ-bench 論文](https://arxiv.org/abs/2406.12045)主要是將最終資料庫狀態與標註的目標比較來評分；單靠這項最終狀態檢查，並不能證明每個中間步驟都是安全的。

**實務延伸：** [τ²-Bench：當使用者也能透過工具行動時](04a-tau2-bench-dual-control.md)以一個電信領域延伸了這個單方控制的設定，在該領域中模擬使用者也能透過工具行動。它的消融實驗比較了代理人單獨工作、與使用者協作，以及遵循 oracle 計畫三種情況，以協助區分推理失敗與協調失敗。

<a id="why-repeat-the-same-task-passk"></a>

### 為什麼要重複同一個任務？`pass^k`

[可靠度投影片（PDF 第 64–65 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=64)區分了關於 `k` 次嘗試的兩個問題：

- **`pass@k`：** 是否*至少有一次*嘗試成功？這獎勵的是在多次嘗試後找到好結果。
- **`pass^k`：** 是否*全部* `k` 次嘗試都成功？這獎勵的是可重複性。

舉個簡單的例子，假設一個任務在四次記錄的執行中成功了三次。從中挑選兩次執行，得到 `pass^2 = C(3,2) / C(4,2) = 3/6 = 0.5`，而 `pass@2 = 1`，因為沒有任何一對是兩次都失敗的。[投影片的公式](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=64)會把這類估計值在各任務間取平均。因此，很高的 `pass@k` 可能與任一次執行中不可靠的行為同時存在。[演進投影片（PDF 第 66 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=66)也顯示，τ-bench 系列已經擴展到原本的零售與航空設定之外；只在清楚標明的同一版本與領域內比較結果。

![第 1 到 3 次執行通過，第 4 次失敗。在挑選兩次執行的六種方式中，有三種兩次都通過，六種全都至少有一次通過，所以 pass^2 是 3/6 = 0.5，pass@2 是 6/6 = 1。](../resources/lecture-04/pass-at-k-vs-pass-hat-k.svg)

*為本導讀根據上面的例子繪製。*

關於同一任務的重複試驗與單次執行中的重試（retry）有何不同，請見[評估長時間執行的代理人任務](../concepts/evaluating-long-running-agents.md#count-attempts-not-only-outcomes)。

<a id="failure-modes-to-test-explicitly"></a>

### 要明確測試的失效模式

[失效模式投影片（PDF 第 67 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=67)依錯誤牽涉到工作流程的範圍來分類：

| 範圍 | 例子 | 有用的檢查 |
| --- | --- | --- |
| **單一呼叫** | 錯誤或捏造的工具；憑空編造的欄位；錯誤的型別或單位。 | 這個工具是否需要、是否存在，它的參數對這個任務是否有效？ |
| **多步驟鏈** | 跳過前置步驟、順序錯誤，或在沒有復原的情況下重複一個失敗的呼叫。 | 軌跡在行動之前是否蒐集了必要的證據並回應了錯誤？ |
| **對話** | 違反政策、擅自假設使用者的意圖，或第一次通過但重試時失敗。 | 代理人是否在必要時詢問、留下正確的狀態，並且能重複成功？ |

<a id="practical-extension-recovery-and-runtime-evidence"></a>

### 實務延伸：復原與執行時期的證據

**依失敗類型來復原。** 速率限制或暫時性的服務錯誤，可能適合做有上限、帶退避（backoff）的重試。無效的參數需要先修正再嘗試；缺少證據則需要蒐集證據或詢問人。如果寫入呼叫逾時，先檢查它是否已經改變了狀態。只有在能防止重複效果時才重試，例如透過冪等鍵（idempotency key）或經過驗證的狀態檢查。盲目重複同一個有副作用的呼叫，可能會把一次失敗變成兩次行動。

**為評估與核准保留證據。** 記錄提出的工具與參數、驗證結果、實際的呼叫與結果、任何重試、核准決定與最終狀態。分別比較這些項目：正確的最終答案並不能證明中間的行動是被允許的。一個有用的權限政策會隨風險調整：唯讀檢查可以自動執行，而對外部系統的變更可能需要預覽與人工核准。這些是實作上的實務考量；上面的基準測試衡量的是工具使用的特定面向，而不是所有執行時期的防護機制（guardrail）。關於形狀、意義與權限這幾種不同的檢查，請見[結構化輸出與驗證](../concepts/structured-output-and-validation.md)。

[工具可辨識性概念筆記](../concepts/tool-legibility.md#results-and-recovery)補充了工具設計的角度：簡潔的結果應該保留真實的執行狀態以及取得完整證據的途徑，而有重大後果的行動則需要一種檢查其後置條件的方式。

**要帶走的重點：** 選擇與真實工作流程的風險和長度相符的評估。呼叫形狀的檢查能抓到部分錯誤；工具軌跡、政策檢查、最終狀態檢查與重複執行回答的是不同的問題。這些都不應該只從一段流暢的最終回應推斷出來。

這些檢查的精簡比較，請見[評估工具使用](../concepts/evaluating-tool-use.md)。

**學習檢核：** 一個代理人用有效的 JSON 呼叫了一個真實存在的工具，但用錯了帳戶 ID，然後寫出一段令人信服的摘要。本節中哪些檢查能偵測到這個錯誤的行動？一次成功的重新執行就足以信任它嗎？

<a id="practice-connections"></a>

## 實務連結

**實務延伸：** 這些貢獻者案例把介面與驗證的概念應用到本講基準測試之外的情境。

| 課程概念 | 案例與證據 | 帶回你自己系統的問題 |
| --- | --- | --- |
| 指示與執行閘門具有不同的權限。 | [Hooks 與 skills 的比較](../field-notes/hooks-as-guardrails-skills-as-advice.md)：一個外掛的模擬情境與主機測試區分了建議、阻擋與詢問。 | 你的規則中哪一部分由主機強制執行，哪一部分仍取決於模型或人？ |
| 一個有效的值仍可能需要審查。 | [OCR 到 ERP 的驗證](../field-notes/ocr-to-erp-validation-gates.md)：私有的批次與程式碼證據顯示，一個流程會阻擋未知的銀行，另一個流程則替換數值並只記錄一則警告。 | 核准者在機器人寫入之前，是否看得到被替換的欄位？ |

接著閱讀[控制與權限](../STUDY_GUIDE.md#control-and-authority)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture04.pdf
