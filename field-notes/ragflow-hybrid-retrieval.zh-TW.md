<!-- translated-from: field-notes/ragflow-hybrid-retrieval.md @ bc2035831241f6deb9f2d41ad25437d9f61b1513 -->
<a id="ragflow-tracing-hybrid-retrieval"></a>

# RAGFlow：追蹤混合檢索

**貢獻者：** [@bohr109](https://github.com/bohr109)

**來源類型：** 開源實作研究，不是個人部署經驗。

**證據基礎：** 檢查固定版本的原始碼和檢索測試文件。實作範例和評估案例都是提案；為了這篇筆記並沒有實際執行 RAGFlow。

**上游快照：** [RAGFlow commit `2400ca8`](https://github.com/infiniflow/ragflow/tree/2400ca8eb51432b1d304266d0de9ca232d9b53fa)（2026 年 10 月 3 日）。下方的程式碼連結都使用這個 commit，讓所描述的路徑不會無聲地改變。

**課程連結：** [第 3 講：索引](../lectures/03-rag-and-agents.md#part-2-indexing---what-can-the-retriever-search-pdf-pages-23-38)、[檢索與評估](../lectures/03-rag-and-agents.md#part-3-retrieval-ranking-and-measurement-pdf-pages-40-54)，以及 [RAG 在哪裡失敗](../lectures/03-rag-and-agents.md#part-5-where-rag-fails-pdf-page-63)。另見[詞彙式、稠密式與混合檢索](../concepts/lexical-dense-and-hybrid-retrieval.md)。

<a id="case-and-context"></a>

## 案例與背景

<a id="the-question-this-implementation-helps-answer"></a>

### 這個實作有助於回答的問題

一個知識庫可能同時包含精確的識別碼，以及用不同字詞描述同一個問題的內容。檢索器如何把正確的區塊（chunk）帶進候選集？我們又要如何判斷一個糟糕的答案，是始於檢索，還是始於模型閱讀結果的方式？

RAGFlow 的 [RAG 概述][rag-overview]描述了混合關鍵字（BM25）與向量檢索（retrieval）。它的[檢索測試指南][retrieval-testing]建議在除錯聊天模型之前，先檢查回傳的區塊。這是一種有用的操作上的區分：生成器無法引用它從未收到的證據，但找到一個相關的區塊，並不保證答案會正確地使用它。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="what-the-code-does"></a>

### 程式碼做了什麼

以下追蹤固定版本 Go 實作中的一般搜尋路徑；引擎和設定的選擇可能會改變細節。

| 階段 | 從固定版本原始碼中觀察到的 |
| --- | --- |
| 範圍 | [Search][search] 會套用資料集和請求的篩選條件，包括一個可用性篩選。中繼資料篩選可能在考量相關性之前就移除某個區塊。 |
| 候選檢索 | 當有嵌入模型時，[Search][search] 會建立一個文字比對表達式、把問題嵌入（embedding）以進行稠密比對，並把兩者連同一個融合表達式送到文件引擎。它也可以只執行關鍵字搜尋或只執行向量搜尋。 |
| 空結果處理 | [Search][search] 可能會以較寬鬆的比對重試，或退回只用稠密檢索。重試會改變被考量的證據；在評估一個失敗的查詢時，值得把它記錄下來。 |
| 最終排序 | [Retrieval][retrieval] 收集候選、呼叫 [scoreSearchResult][scoring]、依分數排序、套用門檻，然後回傳一頁區塊。設定了重新排序（rerank）模型時，會走一條與預設不同的評分路徑。 |

檢索測試中的主要路徑如下；上表涵蓋了選擇性的重試和取決於設定的分支：

```mermaid
flowchart LR
  Q["Query + test settings"] --> S["Dataset and metadata scope"]
  D["Parsed, enabled chunks"] --> S
  S --> M["Text match + dense match when configured"]
  M --> C["Engine-specific candidate fusion"]
  C --> R["Score or rerank candidates"]
  R --> T["Apply threshold and Top"]
  T --> V["Inspect returned chunks in Retrieval Testing"]
```

在把程式碼與 UI 的 **Vector similarity weight**（向量相似度權重）做比較時，有一個細節很重要。對 Infinity 而言，[候選融合表達式][fusion]使用的是所請求的詞彙／向量權重。對這條路徑中的其他引擎，候選融合則使用固定的 `0.001,1` 權重組合來偏重向量召回；所請求的權重在之後的評分階段才套用。[標準重新排序器][reranker]結合了詞彙相似度與向量相似度；[以模型為基礎的重新排序][model-reranker]則結合了詞彙相似度與重新排序模型的分數。因此，UI 上的權重不一定是第一次引擎查詢所使用的權重。RAGFlow 的[測試指南][retrieval-testing]以 `0.3` 的向量權重和 `0.7` 的關鍵字權重作為範例，而不是明確說明的預設值。

<a id="retrieval-testing-in-practice"></a>

### 實際使用 Retrieval Testing

RAGFlow 的 [Retrieval Testing 指南][retrieval-testing]描述了對一個已解析、已啟用之資料集的互動式測試。輸入一個貼近真實的查詢、選擇設定，然後點擊 **Run**。**Results** 面板會依排序顯示回傳的區塊、它們的相關性資訊和來源文件，以及結果數量。它的 **File** 篩選讓你檢視來自單一文件的結果；它篩選的是顯示出來的結果，而 **Metadata** 設定則是限制檢索的範圍。

指南列出了下列控制項及其診斷用途：

| 設定 | 修改它時要檢查什麼 |
| --- | --- |
| **Similarity threshold** | 低於門檻的區塊會被排除。調高門檻可能移除不相關的區塊，但也可能移除需要的那一個；指南說明預設值為 `0.2`。 |
| **Vector similarity weight** | 在受測設定中調整向量相關性與文字相關性之間的平衡；如上所述，引擎和重新排序器會影響這個權重在哪裡套用。比較一個精確識別碼的查詢和一個換句話說的查詢，而不是假設一個權重同時適合兩者。 |
| **Rerank model** | 當正確的區塊有出現但排名不佳時，重新排列檢索到的候選；指南提到可能有延遲成本。 |
| **Top** | 限制回傳結果的數量。排在這個截止點之後的有用區塊，不會進入下一個階段。 |
| **Metadata / cross-language search** | 檢查篩選條件是否排除了正確的文件，或所選的語言是否涵蓋了查詢和來源內容。 |

<a id="worked-example-finding-one-incident-chunk"></a>

### 實作範例：找到一個事件區塊

這個例子是假設性的；它不是量測出來的 RAGFlow 結果。假設一份已解析、已啟用的維運手冊（runbook）中，在事件 `INC-4821` 底下有一個區塊："Checkout requests timed out after the database connection pool filled up. Check active connections before changing the pool limit."（結帳請求在資料庫連線池滿了之後逾時。在修改連線池上限之前，先檢查活躍的連線。）下面兩個查詢的預期證據都是同一個區塊，而不只是維運手冊中的任何結果。

| 查詢 | Top 5 時的示意結果 | 接下來要檢查什麼 |
| --- | --- | --- |
| `INC-4821 checkout timeout` | 預期的區塊排在第一。 | 確認它的文字確實包含原因和檢查步驟；光是識別碼相符是不夠的。 |
| `Why did checkout requests start timing out when database connections were busy?` | 預期的區塊沒有出現。 | 確認該區塊存在且已啟用，接著在修改排序設定之前，先檢查中繼資料篩選和目前的門檻。 |

對於第二個查詢，想像在其他設定都不變的情況下調低相似度門檻後，該區塊出現在第四名。這會顯示測試在較寬鬆的門檻下能回傳這個區塊；但它無法確立是單靠向量檢索找到了它，也無法確立原本的門檻是唯一的問題。也要檢查其他四個結果：調低門檻可能會放進不相關的區塊。如果目標被回傳了，但對應用程式而言排名太低，請用*兩個*查詢一起比較向量權重或重新排序模型。記錄每次執行的設定和排名。如果即使擴大測試範圍，目標仍然沒有出現，那麼在對 BM25 或嵌入下結論之前，先檢查解析和區塊邊界。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="how-to-evaluate-a-change"></a>

### 如何評估一項變更

準備一小組帶有預期來源區塊的查詢：一個精確的事件代碼、同一事件的換句話說版本、一個需要跨區塊資訊的問題，以及一個沒有可支持之答案的問題。每次執行後，記錄需要的區塊是否出現、它的來源和排名，以及回傳的文字是否包含足以回答的證據。一次只改一項設定，然後重新執行整組查詢；改善一個查詢可能會傷害另一個。指南建議，當目標區塊缺少時，先檢查解析、生成的區塊和中繼資料，再調整檢索參數。如果正確的區塊都有出現，但最終答案是錯的，就檢查生成過程，以及它的引用是否支持其主張。

UI 支援檢視個別結果和比較設定；指南並沒有描述這個工作流程有自動的、基於標註的召回率或精確率分數。這些量測需要另外準備一組預期區塊，以及一種將它們與回傳排名比較的方式。

根據[指南][retrieval-testing]，Retrieval Testing 的設定**不會**自動沿用到 Chat 或 Agent 的設定。因此，一次成功的測試確立的是在那個測試設定中發生了什麼，而不是在每一條已部署的流程中。

<a id="course-connections"></a>

## 課程連結

<a id="connection-to-lecture-3"></a>

### 與第 3 講的連結

[第 3 講的混合搜尋投影片](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=49)說明了**倒數排名融合（reciprocal rank fusion，RRF）**，它結合的是在各結果清單中的位置。上面的 RAGFlow 路徑使用的是加權分數，以及依後端而異的候選融合。兩者都使用詞彙與語意證據，但它們的分數、調整參數和失效模式都不同。我們不應該推論 RAGFlow 實作了投影片上的 RRF 公式。上面的測試把缺少證據、排名不佳，以及答案錯誤處理了檢索到的證據這三者分開，依循的是第 3 講對檢索量測與答案有據（grounding）的區分。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

<a id="boundaries"></a>

### 邊界

這是對一個上游快照及其文件的解讀。我們沒有在任何語料庫上執行 RAGFlow，沒有量測 BM25 與向量的召回率比較，也沒有驗證每一種文件引擎的行為。所提出的測試案例和心得是我們的分析，不是該專案的效能主張。

[rag-overview]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/docs/basics/rag.md
[retrieval-testing]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/docs/guides/dataset/retrieval_testing.md
[retrieval]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/internal/service/nlp/retrieval.go#L94
[scoring]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/internal/service/nlp/retrieval.go#L450
[fusion]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/internal/service/nlp/retrieval.go#L601
[search]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/internal/service/nlp/retrieval.go#L671
[reranker]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/internal/service/nlp/reranker.go#L913
[model-reranker]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/internal/service/nlp/reranker.go#L92
