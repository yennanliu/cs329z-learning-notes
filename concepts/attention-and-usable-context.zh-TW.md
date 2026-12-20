<!-- translated-from: concepts/attention-and-usable-context.md @ fdcc63b1bbba6600da3c90d9d3319632384ec0c9 -->
<a id="attention-and-usable-context"></a>

# 注意力與可用的上下文

**課程來源：** [第 2 講：語言模型架構](../lectures/02-llms-for-builders.md#part-2-language-model-architecture-slides-24-91) | [PDF 第 28–91 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=28)

<a id="the-question"></a>

## 問題

語言模型如何使用前面的文字？為什麼一個明明放得進上下文視窗（context window）的細節，模型仍可能難以處理？

<a id="the-idea"></a>

## 概念

僅解碼器（decoder-only）的 Transformer 會把 token 轉成向量，加上位置資訊，再讓它們通過一層層重複的區塊。在區塊中，**因果自注意力（causal self-attention）** 讓每個位置可以使用自己與先前位置的資訊，但不能使用未來位置的資訊。課堂的注意力示意圖把這項限制呈現為因果注意力遮罩（causal attention mask）（[PDF 第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=37)）；課程也用*遮罩*（mask）一詞指稱另外兩種機制，比較請見[三種遮罩有何不同](agent-trajectories-and-loss-masking.md#three-masks-do-different-jobs)。目前位置的**查詢（query）** 會與先前的**鍵（key）** 比較；所得的權重決定如何組合它們的**值（value）**。接著，模型用最終的表示來預測下一個 token（[PDF 第 28–60 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=28)）。

架構會影響文字變長時發生的事：

| 設計 | 如何使用先前的 token | 主要取捨 |
| --- | --- | --- |
| 完整 softmax 注意力 | 可以把新位置直接與先前 token 的表示做比較。 | 處理整個序列時，注意力的運算量大約隨長度的平方成長；生成時的 KV 快取會隨上下文增長。 |
| 線性注意力 | 使用壓縮後的累積狀態，而不是直接重新查看每一個先前的 token。 | 可以使用較少的注意力運算與固定大小的狀態，但在很長的歷史中可能遺失細節。 |

課堂也展示了混合這兩種做法的**混合式（hybrid）** 模型（[PDF 第 83–90 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=83)）。模型宣稱的上下文視窗告訴你它能接受多少輸入，而不是它能多可靠地在輸入中找到並使用某個特定事實。位置的處理方式、訓練與架構都有影響。

<a id="why-it-matters-for-agents"></a>

## 為什麼這對代理人很重要

代理人（agent）可能累積工具結果、日誌與先前的決策。更多的上下文可以讓相關細節變得可取得，但也可能增加延遲，並把那個細節淹沒。選擇模型時，應該同時考慮上下文容量，以及模型在代理人實際執行的那類長歷史任務上的表現。[上下文工程](context-engineering.md)討論的是另一個選擇：要把什麼放進那段歷史。

<a id="check-your-understanding"></a>

## 檢查你的理解

如果一個模型接受了很長的日誌，卻漏掉了開頭附近的一行重要內容，在斷定它的上下文視窗太小之前，你會先測試什麼？
