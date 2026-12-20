<!-- translated-from: lectures/03a-rag-marginalization.md @ 951c7ec6f70b26927cf5fa6b4d0b5ba2b15d01e9 -->
<a id="marginalizing-over-retrieved-passages"></a>

# 對檢索到的段落做邊際化

**貢獻者：** [@Lung-Yu](https://github.com/Lung-Yu)
**課程連結：** [第 3 講，PDF 第 16–17 頁][lecture-slides]；[第 3 講：原始 RAG 公式多了什麼](03-rag-and-agents.md#what-the-original-rag-formulation-adds)。
**主要論文：** Lewis et al.，[*Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*][rag-paper]，NeurIPS 2020。

以下的投影片引用都使用 PDF 頁碼。

**閱讀時間：** 約 5 分鐘。

<a id="the-question"></a>

## 問題

原始的 RAG 模型會對檢索（retrieval）到的前 K 個段落求和（[PDF 第 16 頁][p16]），並以最小化正確答案的負邊際對數概似（negative marginal log-likelihood）為訓練目標（[PDF 第 17 頁][p17]）。沒有任何訓練樣本會指出哪個段落是正確的。那麼這個目標為什麼仍然能教會檢索器哪些段落有幫助？而當一個系統改成把前 K 個段落全部放進同一個提示詞（prompt）時，它放棄了什麼？

<a id="summing-out-the-passage"></a>

## 把段落加總消去

投影片第 16 頁把檢索器 `p(z | x)` 與生成器 `p(y | x, z)` 組合成：

```text
p(y | x) ≈ Σ_{z ∈ top-K} p(z | x) · p(y | x, z)
```

用投影片的話來說：「依檢索器對每個段落的評分高低，來加權該段落給出的答案。」（"Weight each passage's answer by how likely the retriever rates that passage."）

**實務延伸：一個算例。** 以課堂上的辦公時間問題（[PDF 第 10 頁](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=10)）為例，假設 K = 3，每一格存放兩個候選答案各自的 `p(z | x) · p(y | x, z)`。為了簡化，段落 2 給 "Wednesday" 的機率為零，段落 3 給 "Thursday 9am" 的機率也為零。

| 段落 `z`（權重 `p(z \| x)`） | "Thursday 9am" | "Wednesday" |
| --- | --- | --- |
| 段落 1（0.6） | 0.6 × 0.7 = 0.42 | 0.6 × 0.3 = 0.18 |
| 段落 2（0.3） | 0.3 × 0.5 = 0.15 | 0 |
| 段落 3（0.1） | 0 | 0.1 × 0.9 = 0.09 |
| **邊際：`p(y \| x)`** | **0.57** | **0.27** |

每一欄的總和寫在表格的邊際（margin）上，就是該答案的總機率。段落被加總消去了；只剩下答案。剩下的 0.16 分給了沒有列出的答案。**硬選擇（hard selection）** 只會根據段落 1 作答；邊際化則把段落 3 對 "Wednesday" 的支持保留在總和裡。

<a id="why-the-retriever-learns-without-passage-labels"></a>

## 為什麼沒有段落標籤，檢索器也能學習

這篇論文以問答對進行訓練，「對於應該檢索哪份文件，沒有任何直接監督」（"without any direct supervision on what document should be retrieved"）（[Lewis et al.，第 2.4 節][rag-paper-pdf]）。它也限制了被訓練的部分：重建索引的成本很高，所以段落編碼器與索引保持固定，只微調（fine-tune）問題編碼器與 BART 生成器。檢索器是透過改變問題的編碼方式來學習，而不是移動段落。

**實務延伸：訊號從哪裡來。** 這個推導不在投影片上。把 `p(z | x)` 視為檢索器分數 `s_z` 在 K 個段落上的 softmax。對損失 `L = −log p(y | x)` 而言：

```text
∂L / ∂s_z = p(z | x) − p(z | x, y),   where p(z | x, y) = p(z | x) · p(y | x, z) / p(y | x)
```

第二項是**後驗（posterior）**：在知道正確答案之後，段落 `z` 能解釋這個答案的程度。梯度下降會提高任何後驗大於檢索器權重的段落，並降低其他段落。

假設範例中的訓練標籤是 "Wednesday"，也就是模型目前答錯了。那麼 `p(y | x) = 0.27`，而後驗大約是 0.67、0 與 0.33。對照權重 0.6、0.3 與 0.1，段落 3 上升最多，段落 2 下降，段落 1 幾乎不動。答案揭露了哪些段落支持它。在硬選擇之下，損失中只會有段落 1，沒有任何東西會把段落 3 往上推。

同一個公式也設下了一個限制：只有被檢索到的段落會從這個樣本得到直接的學習訊號，所以被漏掉的證據無法直接教會檢索器它為什麼有幫助。問題編碼器是共用的，因此它的更新仍會改變前 K 名之外段落的分數，那些段落之後也可能進入檢索結果。這篇論文從一個預訓練好的 DPR 檢索器開始（[第 2.2 節][rag-paper-pdf]）。它的消融實驗（ablation）支持「學習檢索」的做法：凍結檢索器會讓 Natural Questions 開發集上的完全符合率，在 RAG-Sequence 從 44.0 降到 41.2，在 RAG-Token 從 43.5 降到 37.8（[表 6][rag-paper-pdf]）。

<a id="rag-sequence-versus-rag-token"></a>

## RAG-Sequence 與 RAG-Token

投影片第 16 頁提到兩種變體。論文中的公式只差在求和與連乘的順序（[第 2.1 節][rag-paper-pdf]）：

```text
RAG-Sequence:  p(y | x) ≈ Σ_z p(z | x) · Π_i p(y_i | x, z, y_<i)
RAG-Token:     p(y | x) ≈ Π_i Σ_z p(z | x) · p(y_i | x, z, y_<i)
```

| | RAG-Sequence | RAG-Token |
| --- | --- | --- |
| **段落的使用方式** | 一個段落支撐整個答案；接著對 K 個答案加權。 | 每個 token 都可以取用不同的段落。 |
| **解碼** | 每個段落各做一次 beam search，再跨段落評分（[第 2.5 節][rag-paper-pdf]）。 | 一次標準的 beam search。 |

<a id="practical-extension-what-changes-with-hosted-models"></a>

## 實務延伸：改用託管模型時有什麼不同

精確的邊際化需要每個段落的 `p(y | x, z)`：每個段落都要跑一次生成器，還要能為整個答案評分。許多託管的聊天 API 只回傳生成的文字，最多再加上它們所生成 token 的對數機率，所以這通常無法取得。常見的設計是把前 K 個段落全部放進同一個提示詞，只呼叫模型一次。這會改變三件事：

- 模型是一起閱讀這些段落，而不是在每個段落之下分別作答。
- 檢索器的機率不再為結果加權。改由段落的順序與位置決定，而有用的段落可能在很長的提示詞中被忽略（[第 3 講：迷失在中間](03-rag-and-agents.md#part-5-where-rag-fails-pdf-page-63)）。
- 檢索器與生成器不再一起訓練，所以上面描述的訊號永遠到不了檢索器。

針對每個段落各呼叫一次模型，再依檢索分數為答案加權，可以找回部分效果。這需要 K 次生成器呼叫；總成本取決於輸入與輸出的長度以及定價。

<a id="check-your-understanding"></a>

## 檢查你的理解

1. 在訓練標籤為 "Wednesday" 的情況下，硬性的 top-1 選擇與邊際化分別會讓什麼訊號傳到段落 3？
2. 一個系統把前 5 個段落放進同一個提示詞。它不再使用投影片第 16 頁公式中的哪個量？取而代之決定每個段落影響力的是什麼？

<a id="sources"></a>

## 來源

- [第 3 講投影片][lecture-slides]，PDF 第 10 頁與第 16–17 頁。
- Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., and Kiela, D.，「[Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks][rag-paper]」，NeurIPS 2020。第 2.1–2.5 節與表 6 引用自 [arXiv v4][rag-paper-pdf]。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=16
[p16]: https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=16
[p17]: https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=17
[rag-paper]: https://arxiv.org/abs/2005.11401
[rag-paper-pdf]: https://arxiv.org/pdf/2005.11401v4
