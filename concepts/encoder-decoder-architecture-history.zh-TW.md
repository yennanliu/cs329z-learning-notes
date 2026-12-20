<!-- translated-from: concepts/encoder-decoder-architecture-history.md @ 5d22712e2d22bd9b1b89f3ff45bad61973426958 -->
<a id="from-n-gram-lookup-to-decoder-only-transformers"></a>

# 從 n-gram 查表到僅解碼器（decoder-only）Transformer

**課程來源：** [第 2 講：解碼是一種設計選擇](../lectures/02-llms-for-builders.md#decoding-is-a-design-choice)

以下大部分內容是追溯這種架構歷史的外部研究，並非課程內容的摘要。文中各處都附有引用，完整資訊請見參考文獻。

<a id="the-deepest-root-a-communication-engineering-problem"></a>

## 最深的根源：一個通訊工程問題

Shannon 當時想解決的是一個通訊工程問題：如何在頻寬有限、充滿雜訊的通道（例如電話線或電報）上，把訊息從一點準確地傳到另一點。這個問題牽涉的是編碼、頻寬和訊號品質——一開始跟「語言」毫無關係。

結果發現，有效率又準確的傳輸，取決於一個數學問題：有效率的編碼方案必須先知道一則訊息實際攜帶多少資訊。如果文字中的每個字母出現機率都相同、彼此也毫無關聯（純隨機），那麼每個字母攜帶的資訊量都一樣，也就無法壓縮。真實的語言並不是這樣——「Q」後面極有可能接著「U」。這種統計規律代表英文文字沒有看起來那麼隨機，原因不在於可能的組合數量很少，而在於這些組合出現的機率並不相等。

**動機：** Shannon 需要一種方法，具體展示真實語言有多少統計規律，藉此回答一則訊息理論上最少需要多少位元來編碼。

**方法：** 他建構了一系列逐步逼近英文的近似——從隨機字母，到依頻率加權的字母，再到雙字母組（digram）結構、三字母組（trigram）結構——顯示考慮的前文越多，產生的文字就越接近真正的英文。這證明了英文的統計結構是真實且可以量化的；這個量後來成為**熵**（entropy），也正是 Shannon 回答壓縮／傳輸效率問題時真正需要的東西。*（這是作者的詮釋，不是 Shannon 本人的主張：這種「根據前文預測下一個符號」的框架，也是今日所謂生成式 AI 的核心機制。）*

**一句話總結：** 為了解決有效率傳輸的工程問題，Shannon 需要量化語言的統計規律，而他的方法——用越來越長的前文來逼近真實語言——意外成為後來所有生成式語言模型的共同祖先。

<a id="2003--bengio-et-al-a-neural-probabilistic-language-model-1"></a>

## 2003 — Bengio et al., *A Neural Probabilistic Language Model* [1]
1. **先前做法：** n-gram 查找表——記錄訓練資料中看過的每一種詞組合，以及其後接續內容的機率。
2. **問題：** 詞組合的數量呈組合式成長；任何訓練語料不論多大，都無法全部涵蓋，因此遇到沒看過的組合時查表就會失敗。
3. **提出的解法：** 用神經網路取代查找表。把每個詞表示成一個向量，再從固定視窗內前面幾個詞的向量，預測下一個詞的機率分布。
4. **為什麼有效：** 語意相近的詞會有相近的向量，因此模型可以靠向量相似度、而不是精確查表，推廣到沒看過的組合。
5. **仍存在的限制：** 仍然受限於固定長度的上下文視窗——用來預測下一個詞沒問題，但不適合翻譯這類任務，因為翻譯的輸入與輸出是長度不同、彼此不對齊的序列。

**n-gram 與神經網路——兩者估計的是同一件事，只是方法不同：**

| | n-gram 查找表 | 神經網路 |
|---|---|---|
| 估計的對象 | 給定上下文時，下一個詞的機率 | 相同 |
| 估計的方式 | 離散計數：出現次數 ÷ 總數 | 連續向量 + 可訓練的函數 |
| 沒看過的組合 | 表中沒有這一項；查表失敗 | 若該組合在向量空間中接近某個看過的組合，仍然可以給出機率 |
| 本質上是什麼 | 統計估計 | 統計估計（不同的實作方式） |

<a id="20132015--fixed-length-to-variable-length-several-groups-converge-on-encodedecode"></a>

## 2013–2015 — 從固定長度到可變長度：多個團隊不約而同走向編碼／解碼

Bengio 式的固定視窗，無法處理輸入與輸出是長度不同、且事先無法得知長度之序列的任務。Sutskever et al. 直接點名了三種這類任務：**機器翻譯**（一個句子和它的譯文長度很少一致）、**語音辨識**（一段音訊串流對應到一份逐字稿，兩者長度沒有固定關係），以及**問答**（問題可能很短、答案卻很長，反之亦然）。另外兩個常被引用、但這篇論文沒有點名的例子是**摘要**和**對話**。

以下論文依時間順序排列。它們描述的是幾個研究團隊在大約兩年內各自研究密切相關的想法，而不是一條單一的直接傳承線——Sutskever et al. 自己描述與其他論文關係時用的字眼是「密切相關」（"closely related to"）和「相關」（"related to"），而不是「以……為基礎」（"based on"）。

**2013（10 月）— Kalchbrenner & Blunsom, *Recurrent Continuous Translation Models* [2]**
以卷積網路表示來源句子；以遞迴語言模型產生譯文。作者報告，相對於標準譯文（gold translations）的困惑度（perplexity），比當時最先進的、基於對齊的翻譯模型低了 43% 以上；而在對 n-best 翻譯清單重新評分時，表現與最先進的系統相當。Sutskever et al. 後來形容這篇論文是第一個把整個輸入句子映射成一個向量的研究。

**2014（6 月）— Cho et al., *Learning Phrase Representations using RNN Encoder–Decoder* [3]**
提出 RNN 編碼器–解碼器（RNN Encoder–Decoder）：一個 RNN 把長度可變的來源序列編碼成固定長度的向量；另一個 RNN 再把該向量解碼回長度可變的目標序列。在這篇論文中，模型的輸出只被當作既有的、基於片語的統計機器翻譯（SMT）系統評分函數中的一個額外特徵——而不是獨立的翻譯器。論文也提出了一種新的閘控隱藏單元，有兩個閘（重設閘與更新閘），並明確說明它受到 LSTM 單元的啟發，但計算更簡單（LSTM 單元有四個閘控單元）。

**2014（9 月）— Sutskever, Vinyals & Le, *Sequence to Sequence Learning with Neural Networks* [4]**
採用同樣的編碼器／解碼器想法，搭配深層 LSTM，直接產生譯文，不經過 SMT 系統。在 WMT'14 英翻法任務上，得到的 BLEU 分數（34.8）超過在同一測試集上評估的、基於片語的 SMT 基準線（33.3）。

**2014（9 月）— Cho et al.（第二篇論文）, *On the Properties of Neural Machine Translation: Encoder–Decoder Approaches* [5]**
測試上述論文中的編碼器–解碼器方法，發現隨著句子長度與未知詞數量增加，翻譯品質會迅速下降。

**2015 — Bahdanau, Cho & Bengio, *Neural Machine Translation by Jointly Learning to Align and Translate* [6]**
直接引用上述發現作為動機：「Cho et al. (2014b) 顯示，基本的編碼器–解碼器的表現確實會隨著輸入句子長度增加而迅速惡化。」（"Cho et al. (2014b) showed that indeed the performance of a basic encoder–decoder deteriorates rapidly as the length of an input sentence increases."）提出**注意力機制**（attention mechanism）：在每個解碼步驟中，解碼器對來源句子的每個位置進行軟搜尋，並（軟性地）選出相關的部分，而不是只依賴單一的固定向量。

<a id="2017--vaswani-et-al-attention-is-all-you-need-7"></a>

## 2017 — Vaswani et al., *Attention Is All You Need* [7]
1. **先前做法：** 基於 RNN、搭配注意力機制的編碼器–解碼器。
2. **問題：** RNN 是依序計算隱藏狀態的（h_t 取決於 h_{t-1}），這在本質上就排除了在單一訓練樣本內平行化的可能。
3. **提出的解法：** 完全捨棄遞迴，只用注意力來建構模型——也就是 **Transformer**。
4. **為什麼有效：** 沒有了遞迴，整個序列可以平行處理；注意力仍然能捕捉任意距離的依賴關係。
5. **仍存在的限制：** 仍然是完整的編碼器–解碼器架構，適合翻譯這類輸入與輸出確實是不同東西的任務。

<a id="2018--radford-et-al-gpt-1-improving-language-understanding-by-generative-pre-training-8"></a>

## 2018 — Radford et al.（GPT-1）, *Improving Language Understanding by Generative Pre-Training* [8]
1. **先前做法：** 大多數 NLP 任務依賴監督式學習，每個任務都用標註資料從頭訓練；當時運用未標註文字最有說服力的嘗試，僅限於詞層級的預訓練詞嵌入。
2. **問題：** 大多數 NLP 任務的標註資料都很稀少，而人工標註既慢又昂貴。
3. **提出的解法：** 兩階段做法——先進行非監督式的生成式預訓練（語言建模目標），再進行監督式微調。架構是 Transformer，具體來說是僅解碼器的變體——一個既有的設計選擇，搭配語言建模目標。模型本身在各任務之間保持不變（與任務無關，task-agnostic）；微調時搭配感知任務的輸入轉換（task-aware input transformations），把每個任務的結構化輸入轉換成單一的 token 序列，只需要對架構做最少的修改。
4. **為什麼有效：** 預訓練已經捕捉到廣泛的語言知識，因此微調只需要少量標註資料就能適應；相較於先前為每個任務設計專屬架構的做法，這讓同一個模型架構能推廣到各種任務，只改變輸入格式，而不改變架構本身。

**標註資料稀少是什麼樣子，以及這與先前做法的對比：**

舉例來說，一家電商公司要建置客服自動化，可能需要三種能力：（1）把顧客訊息分類為正面或負面，（2）分類訊息是關於退貨、運送還是產品規格，以及（3）根據產品說明回答顧客問題。這些任務各自都需要人工標註的範例，任務越多，需要的標註工作就越多。在先前的做法下，這三個任務通常各自需要一份標註資料集和一個個別訓練的模型——而大量未標註的文字（產品評論、論壇貼文、新聞文章）則沒有被利用。問題就變成：這些未標註的文字，能否減少每個任務所需的標註資料量？

**生成式預訓練與微調各自做什麼：**

1. **生成式預訓練：** 模型先在大量未標註文字上訓練做一件簡單的事——預測下一個詞。例如，給定「今天的天氣非常」，模型學會預測下一個詞可能是「好」、「晴朗」、「冷」等等。這個階段完全不需要人工標註，因為文字本身就已經包含「下一個詞是什麼」的答案。模型在這個階段學到廣泛的語言知識。
2. **微調：** 預訓練之後，只需要少量標註資料，就能讓模型適應各個特定任務。關鍵在於**模型架構本身不會改變**（同一個模型可以用於情感分類、意圖分類或問答）——改變的是**輸入格式**，它會被轉換成每個任務專屬的 token 序列（這就是「感知任務的輸入轉換」）。

**不同的輸入格式如何轉換成單一的 token 序列：**

相較於先前的做法——在遷移過來的表示之上加一個任務專屬的架構（論文以 [43][44] 引用的那類做法）——GPT-1 用純粹的輸入格式轉換取代了這一步，幾乎不動模型架構。論文針對四種任務類型給出了具體的轉換方式，每種都使用特殊 token（開始 ⟨s⟩、結束 ⟨e⟩、分隔符 $），把輸入變成單一連續的序列：

- **分類：** 輸入本來就是一段連續的文字，所以不需要轉換。
- **文字蘊含（textual entailment）：** 把前提 p 和假設 h 串接起來，中間放分隔符：`⟨s⟩ p $ h ⟨e⟩`。
- **相似度：** 由於「A 與 B 相似」等同於「B 與 A 相似」，順序不應影響答案，所以兩種順序都會跑一次（`⟨s⟩ A $ B ⟨e⟩` 與 `⟨s⟩ B $ A ⟨e⟩`），並把得到的兩個表示相加後再送進輸出層。
- **問答／常識推理：** 給定文件 z、問題 q，以及每個候選答案 a_k，各自組成自己的序列 `⟨s⟩ z q $ a_k ⟨e⟩`，每個候選答案都獨立通過模型。

**最終預測如何解碼：**

序列通過模型之後，取出最後一個位置的隱藏狀態，送進一個線性層，再依任務解讀：

- 分類／蘊含：線性層為每個類別輸出一個分數，經過 softmax 得到機率分布；機率最高的類別就是預測結果。
- 相似度：先把兩個方向的表示相加，再送進線性層與 softmax。
- 問答／常識推理：每個候選答案各得到一個分數，所有候選答案的分數一起經過 softmax；機率最高的候選答案就是模型選擇的答案。

<a id="not-yet-covered-known-to-exist-not-verified-for-this-page"></a>

## 尚未涵蓋（已知存在，但本頁尚未查證）

- **LSTM 的起源**（Elman 1990 → Hochreiter & Schmidhuber 1997）——RNN 一開始為什麼會演化出 LSTM 這種閘控設計；這是 Sutskever et al. 和 Cho et al. 用來當作編碼器／解碼器之 LSTM 的技術祖先。
- **n-gram 稀疏資料平滑的支線**（Good 1953 → Jelinek & Mercer 1980 → Katz 1987 → Kneser-Ney 1995）——在神經網路接手之前，n-gram 查找表做法如何修補自身的稀疏資料問題；這是與 Bengio（2003）不同的另一條脈絡。
- **GPT-1 之後的架構分支**（GPT-2/GPT-3、BERT、T5）——僅解碼器架構確立後，領域如何分化，包括僅編碼器（BERT）與完整編碼器–解碼器（T5）等替代方案。
- **GPT-1 本身引用的、支持僅解碼器生成的原始論證**（該論文的參考文獻 [34]）——GPT-1 實際上據以做出僅解碼器選擇的那篇較早論文，以及那篇論文如何為此辯護。
- **Hermann and Blunsom（2014）**——同一時期一條平行、非生成式的研究路線，比較的是跨語言的句子表示，而不是對序列進行編碼與解碼。
- **Pouget-Abadie et al.（2014）**——作者與 Cho et al.（2014b）大致相同，針對同一個長句品質下降問題提出不同的修正，使用自動句子切分而不是注意力。

<a id="check-your-understanding"></a>

## 檢查你的理解

Bengio 2003 年的模型和 GPT-1 都預測下一個詞的機率分布。兩者之間具體改變了什麼，讓 GPT-1 能處理 Bengio 的模型做不到的任務——又有什麼*沒有*改變？

<a id="references"></a>

## 參考文獻

1. Bengio, Y., Ducharme, R., Vincent, P., & Jauvin, C. (2003). A Neural Probabilistic Language Model. *Journal of Machine Learning Research*, 3, 1137–1155.
2. Kalchbrenner, N., & Blunsom, P. (2013). Recurrent Continuous Translation Models. In *Proceedings of EMNLP 2013*, pages 1700–1709.
3. Cho, K., van Merriënboer, B., Gulcehre, C., Bougares, F., Schwenk, H., & Bengio, Y. (2014). Learning Phrase Representations using RNN Encoder–Decoder for Statistical Machine Translation. EMNLP 2014. arXiv:1406.1078.
4. Sutskever, I., Vinyals, O., & Le, Q. V. (2014). Sequence to Sequence Learning with Neural Networks. arXiv:1409.3215.
5. Cho, K., van Merriënboer, B., Bahdanau, D., & Bengio, Y. (2014). On the Properties of Neural Machine Translation: Encoder–Decoder Approaches. Eighth Workshop on Syntax, Semantics and Structure in Statistical Translation. arXiv:1409.1259.
6. Bahdanau, D., Cho, K., & Bengio, Y. (2015). Neural Machine Translation by Jointly Learning to Align and Translate. ICLR 2015. arXiv:1409.0473.
7. Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., & Polosukhin, I. (2017). Attention Is All You Need. NeurIPS 2017. arXiv:1706.03762.
8. Radford, A., Narasimhan, K., Salimans, T., & Sutskever, I. (2018). Improving Language Understanding by Generative Pre-Training. OpenAI Technical Report.

Shannon, C. E. (1948). A Mathematical Theory of Communication. *The Bell System Technical Journal*, 27(3), 379–423, 623–656.
