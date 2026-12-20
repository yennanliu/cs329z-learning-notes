<!-- translated-from: concepts/lexical-dense-and-hybrid-retrieval.md @ b33f2e2683a8f0712ee11dc2192cc449de85e6f1 -->
<a id="lexical-dense-and-hybrid-retrieval"></a>

# 詞彙、稠密與混合檢索

**課程來源：** [第 3 講：檢索與排序](../lectures/03-rag-and-agents.md#part-3-retrieval-ranking-and-measurement-pdf-pages-40-54) | [PDF 第 40–54 頁](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=40)

<a id="the-question"></a>

## 問題

當問題中同時包含確切的識別碼與換句話說的描述時，系統該如何找到證據？

<a id="the-approaches"></a>

## 各種方法

| 方法 | 比較的對象 | 適合的起點情境 | 需要留意 |
| --- | --- | --- | --- |
| **BM25** | 查詢詞與已索引段落中的詞，並考量稀有度、重複次數與長度。 | 字面上出現的錯誤代碼、名稱或政策用語。 | 換句話說的查詢若用詞與原文不同，就可能找不到。 |
| **稠密檢索，例如 DPR** | 查詢向量與預先計算好的段落向量。 | 用不同字詞表達的相近意思。 | 相近的段落可能與問題相關，卻無法回答問題。 |
| **ColBERT** | 透過延遲互動（late interaction）比較查詢 token 向量與段落 token 向量。 | 細粒度的比對重要到值得使用更大的索引時。 | 比每個段落一個向量需要更多儲存空間與比對工作。 |

**混合檢索（hybrid retrieval）** 會合併詞彙式與稠密式的候選清單。課堂中展示的倒數排名融合（reciprocal rank fusion，RRF）合併的是*排名*，而不是把 BM25 分數與向量相似度當成同一個尺度。之後的**交叉編碼器（cross-encoder）** 可以同時讀取問題與每個候選項目，對短名單重新排序。這對每個候選項目都需要更多運算，因此通常是第二階段，而不是用來掃描整個集合的方法。

舉例來說，對 `ERR-42` 而言，BM25 可能是最好的第一道檢查；當有人問到「記憶體耗盡」（"memory exhaustion"），而文件只寫了「OOM」時，稠密檢索可能會有幫助。兩種方法都不能證明回傳的段落包含答案。要檢查實際的證據，然後衡量增加的階段是否足以改善你的系統實際收到的問題，進而值得它們帶來的延遲與成本。已知的「警示對應技能」對照表，則既不需要詞彙搜尋，也不需要語意搜尋就能找到技能。

<a id="connection-to-practice"></a>

## 與實務的連結

[RAGFlow 混合檢索研究](../field-notes/ragflow-hybrid-retrieval.md#what-the-code-does)閱讀了一個開源系統特定版本的原始碼。這個系統可以把文字比對與稠密比對一起送到它的文件引擎，再用加權分數對候選項目排序；作者將此與課堂中的倒數排名融合例子做對照。由於有些引擎會用固定權重融合候選項目，並在之後的評分階段才套用所要求的權重，作者指出，介面上的向量權重「不一定是第一次引擎查詢所使用的權重」（"is not necessarily the weight used in the first engine query."）。這份筆記提議的查詢集包含一個確切的事件代碼，以及對同一事件的換句話說描述，也就是本頁所對照的兩種問題。作者建議一次只改一個設定，並重新執行整個查詢集，因為「改善一個查詢可能會損害另一個」（"improving one query can hurt another."）。

這是對一個開源系統的實作研究，不是課程中的例子，也不是經過測量的結果。

<a id="check-your-understanding"></a>

## 檢查你的理解

你的文件包含精確的警示代碼與文字敘述的事件報告。為什麼 BM25 與稠密檢索可能對同一個問題回傳不同的結果？你會在什麼時候嘗試混合搜尋？在決定保留它之前，你會衡量什麼？
