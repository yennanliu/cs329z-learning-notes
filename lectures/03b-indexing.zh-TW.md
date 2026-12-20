<!-- translated-from: lectures/03b-indexing.md @ bfaff01b0c629ab78422bbea56cabed516100fa5 -->
<a id="choosing-chunks-and-index-structures"></a>

# 選擇區塊與索引結構

**課程連結：** [第 3 講：索引](03-rag-and-agents.md#part-2-indexing---what-can-the-retriever-search-pdf-pages-23-38) | [PDF 第 24–35 頁](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=24)

**閱讀時間：** 約 5 分鐘。

<a id="the-question"></a>

## 問題

區塊（chunk）邊界、額外加入的上下文（context），以及索引（index）結構，會如何影響 RAG 系統能檢索（retrieval）到的證據？

<a id="different-chunking-and-indexing-methods"></a>

## 不同的分塊與索引方法

本節比較七種方法。前三種決定區塊邊界。Contextual Retrieval 為區塊加上文字。Late Chunking 改變系統計算區塊向量的方式。RAPTOR 建立一棵摘要樹。GraphRAG 建立一張圖以及社群摘要。

<a id="chunking-methods"></a>

### 分塊方法

| 方法 | 如何切分或準備區塊 | 何時使用 | 主要成本 |
| --- | --- | --- | --- |
| **固定大小分塊** | 每隔固定數量的 token 切分文件。 | 長文件需要較短的搜尋單位。 | 邊界可能把一項事實與它的主體或條件分開。 |
| **重疊區塊** | 在相鄰邊界重複部分文字。 | 重要事實跨越邊界。 | 重複的文字佔用更多索引空間，結果也可能重複。 |
| **依結構、語意或模型引導分塊** | 以標題、段落、主題轉換或選定的邊界切分文字。 | 文件中有應該保持完整的章節。 | 邊界與區塊大小不一。不好的邊界仍可能遺漏條件。 |
| **Contextual Retrieval** | 為每個區塊加上一段簡短說明，通常由 LLM 產生。 | 區塊單獨閱讀時缺少重要資訊。 | 產生與儲存額外文字會增加成本。產生的上下文可能不正確。 |
| **Late Chunking** | 一次編碼整份長文件。token 向量帶有文件上下文。把每個區塊內的 token 向量合併成區塊向量。 | 區塊向量需要周圍文件的資訊。 | 需要合適的長上下文嵌入（embedding）模型。文件層級的編碼也需要更多運算。 |

前三列擴充了 [PDF 第 24–25 頁](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=24)上的分塊選項。相關的選擇是檢索單位：整個檔案、一個章節，或更小的區塊。請見[檢索單位與索引](../concepts/retrieval-units-and-indexing.md)。

<a id="methods-that-connect-information-across-the-collection"></a>

### 跨整個資料集連結資訊的方法

| 方法 | 索引有什麼改變 | 何時使用 | 主要成本 |
| --- | --- | --- | --- |
| **RAPTOR** | 以原始文字區塊作為葉節點。把語意相關的節點分組，將每組摘要成一個父節點，重複此過程形成更高的層級。 | 問題需要細節或宏觀視角。 | 摘要與樹的維護會增加成本。摘要可能遺失細節。 |
| **GraphRAG** | 從文字中擷取實體與關係，建立知識圖譜。以社群偵測形成階層，並產生社群摘要。 | 問題詢問整個資料集的主題或趨勢，證據分散在許多文件中。 | 擷取、摘要與圖的維護會增加成本，也可能引入錯誤。 |

---

<a id="fixed-size-chunking"></a>

### 固定大小分塊

系統每 N 個 token 切分一次文件。邊界與內容無關，因此邊界可能把標題與事實分開。

<a id="overlapping-chunks"></a>

### 重疊區塊

相鄰區塊共用部分文字。位於邊界的句子會同時出現在兩個區塊中，因此跨越邊界的事實仍然在一起。

<a id="structure--meaning--or-model-guided-chunking"></a>

### 依結構、語意或模型引導分塊

系統在標題、段落或主題轉換處切分文字。同一章節的內容留在同一個區塊中。

下圖比較了三種選擇邊界的方式。

![三種選擇區塊邊界的方式。固定大小：區塊 2 包含「營收成長 3%」，卻沒有公司或季度。重疊：第 3 句同時出現在兩個區塊中。依結構：每個章節連同標題留在同一個區塊。](../resources/chunking-boundaries.svg)

<a id="contextual-retrieval"></a>

### Contextual Retrieval

這個方法改變的是*被索引的文字*。

系統在建立索引之前，為每個區塊產生一次前綴。

![Contextual Retrieval：在建立索引前，LLM 閱讀整份文件與一個區塊，寫出前綴「出自 Orion Cloud 的 2025 年第二季報告。」前綴加上區塊被放進嵌入索引與 BM25 索引。](../resources/contextual-retrieval.svg)

來源：[PDF 第 26–29 頁](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=26)與 [Introducing Contextual Retrieval（Anthropic）](https://www.anthropic.com/engineering/contextual-retrieval)。

第 29 頁所述的檢索改善是那個實驗的結果。換成不同的文件集合，不保證有同樣的改善。

<a id="late-chunking"></a>

### Late Chunking

直接編碼文字，為每個 token 計算一個向量。這些 token 向量包含文字上下文的資訊。

把每個區塊內的 token 向量合併成該區塊的向量，例如取平均。

![Late Chunking 與標準做法的比較。標準做法：每個區塊單獨編碼，再對其 token 向量取平均。Late Chunking：整份文件一起編碼，再在區塊邊界切分 token 向量並取平均，因此區塊 2 的向量是在看得到「Orion Cloud」的情況下計算的。](../resources/late-chunking.svg)

來源：[PDF 第 30–31 頁](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=30)與 [Late Chunking 論文](https://arxiv.org/abs/2409.04701)。

<a id="raptor"></a>

### RAPTOR

問題可能需要不同的抽象層級：細節或宏觀主題。

- 「Orion Cloud 第二季的成長是多少？」需要**細節**。一個段落就包含答案。
- 「所有報告中的成長模式是什麼？」需要**主題**。答案分散在多個段落中，沒有任何單一段落足夠。

RAPTOR 事先建立不同抽象層級的節點。

1. 從區塊開始，這些是葉節點。
2. 依語意相似度將區塊分組。
3. 用 LLM 摘要每一組，每份摘要成為一個新節點。
4. 對這些摘要重複步驟 2 和 3。
5. 持續進行，直到無法再分組為止。

越高的節點越抽象，越低的節點包含越多細節。

分組取決於**語意**，而不是文件順序。因此，相隔很遠的段落可能屬於同一組，例如不同報告中關於成長的描述。

一種檢索方式是一起搜尋所有層級的節點。

![一棵 RAPTOR 樹：四個原始區塊被摘要成「各公司的營收成長」與「各公司的成本變化」，再匯入一份根摘要。細節問題對應到葉節點；主題問題對應到摘要節點。](../resources/raptor-tree.svg)

細節問題對應到葉節點，主題問題對應到摘要節點。同一個索引可以支援這兩類問題。

代價是摘要可能遺失段落中的細節。

來源：[PDF 第 32–33 頁](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=32)與 [RAPTOR 論文](https://arxiv.org/abs/2401.18059)。

<a id="graphrag"></a>

### GraphRAG

RAPTOR 把語意相似的文字節點分組，並摘要每一組。GraphRAG 則從整個語料庫的段落中擷取實體與關係，建立知識圖譜，接著把連結緊密的實體分成社群，並摘要每個社群。這些摘要把來自不同來源段落的相關資訊匯集起來，幫助 RAG 回答關於整個語料庫的主題或趨勢的問題。重要的關係與說法，要回到來源段落核對。

GraphRAG 以五個步驟建立索引：

1. 將文件切分成區塊。
2. 用 LLM 從每個區塊擷取實體及其關係。實體包括公司、產品和日期。
3. 把所有區塊的實體與關係合併成一張圖。
4. 用社群偵測演算法，依圖的連結模式把相關實體分組。每一組是一個**社群**。
5. 用 LLM 摘要每個社群。

在查詢時，系統用社群摘要回答宏觀問題：

1. 從每份社群摘要產生部分答案。
2. 把部分答案合併成最終答案。

下圖追蹤兩個社群從圖到最終答案的過程。上半部在建立索引時建立一次（步驟 3 到 5）；下半部針對每個宏觀問題執行。

![GraphRAG 從社群到答案。建立索引時，社群 A 以 Orion Cloud 為中心，社群 B 以 Nova Edge 為中心，各自帶有營收成長、報告期間與開發團隊等關係，並各有一份摘要。面對宏觀問題時，每份摘要產生一個部分答案，再把部分答案合併。](../resources/graphrag-communities.svg)

實體與關係擷取需要大量 LLM 呼叫。擷取也可能失敗，例如漏掉一個關係，或把兩個不同的實體當成同一個。

來源：[PDF 第 34–35 頁](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=34)與 [GraphRAG 論文](https://arxiv.org/abs/2404.16130)。

---

<a id="where-each-method-enters-the-pipeline"></a>

## 每種方法在流程中的位置

這張簡化的圖顯示了可供替換的索引路徑，並未規定必要的順序。

系統可以組合多種選擇，例如先在標題處切分，再加上上下文說明。

![每種索引方法作用的位置。來源文件在選定的區塊邊界切分後：原始區塊照原文建立索引；Contextual Retrieval 為 LLM 撰寫的上下文加上每個區塊建立索引；Late Chunking 為從整份文件編碼池化出的區塊向量建立索引；RAPTOR 為葉節點與摘要節點建立索引；GraphRAG 為社群及其摘要建立索引。這些路徑可以組合。](../resources/indexing-methods-in-pipeline.svg)

<a id="how-these-methods-help-rag"></a>

## 這些方法如何幫助 RAG

區塊邊界決定哪些事實留在一起。Contextual Retrieval 把文件上下文加進被索引的文字。Late Chunking 把文件上下文帶進區塊向量。RAPTOR 和 GraphRAG 加入摘要，幫助檢索跨段落連結資訊。

<a id="check-your-understanding"></a>

## 檢查你的理解

1. 分塊、Contextual Retrieval 和 Late Chunking 改變的東西有什麼不同？哪一種可以在不為區塊加入文字的情況下改善上下文？
2. RAPTOR 把什麼分組？GraphRAG 又把什麼分組？它們的摘要如何幫助回答需要多個段落的問題？
3. 為什麼找到一份相關的摘要，並不能證明答案有根據？在保留一個更複雜的索引之前，你會檢查什麼？
