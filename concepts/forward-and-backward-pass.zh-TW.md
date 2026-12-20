<!-- translated-from: concepts/forward-and-backward-pass.md @ 7c29b0b1e550ed2c6f917f395ae61cbe13dd318b -->
<a id="forward-pass-and-backward-pass-in-training"></a>

# 訓練中的前向傳遞與反向傳遞

**課程來源：** [第 2 講：語言模型訓練](../lectures/02-llms-for-builders.md#part-3-language-model-training-slides-92-118) | [PDF 第 93-100 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=93)

<a id="the-question"></a>

## 問題

當課程進入推論與自我一致性（self-consistency）時，「前向傳遞」（forward pass）與「反向傳遞」（backward pass）這兩個名稱就會出現，但投影片從未定義這兩個詞（已用全文搜尋整份投影片確認）——儘管構成它們的各個步驟，在更早之前都已分別教過。哪些步驟屬於哪一個？

<a id="forward-pass-the-pipeline-already-taught-in-parts-1-3"></a>

## 前向傳遞：第 1-3 部分已教過的流程

**前向傳遞**是把輸入從頭到尾推過模型以得到輸出。以下每個步驟都已個別介紹過：

1. token 嵌入加上位置資訊（第 2 部分）。
2. 堆疊的 Transformer 區塊，每個區塊執行注意力（query 與 key 的分數、softmax、對 value 的加權總和）以及一個前饋步驟（第 2 部分）。
3. 語言模型頭（language-model head）（第 2 部分）。
4. Softmax，產生下一個 token 的機率分布（第 2 部分）。
5. 這個分布接下來的用途依情境而不同：在**訓練**時，下一個 token 已經從文字中得知，所以分布只用來讀出分配給那個已知 token 的機率，再以 `-log(probability)` 作為損失（第 3 部分）；在**生成**時，沒有已知的下一個 token，所以分布會交給一種解碼方法，由它選出一個 token（第 1 部分）。

無論模型是在訓練還是生成，步驟 1-4 都完全相同——只有步驟 5 不同。這就是為什麼訓練與推論都會執行前向傳遞，也是為什麼生成*只*執行前向傳遞。

<a id="backward-pass-only-during-training"></a>

## 反向傳遞：只在訓練時進行

**反向傳遞**（反向傳播，backpropagation）從前向傳遞之後計算出的損失開始，沿著模型往回運算，為每一個權重計算一個梯度——調整該權重能讓損失降低多少、往哪個方向。課堂描述了結果（「調整模型的權重，讓預測變得更好」），但沒有為這個步驟命名或詳細說明。反向傳遞只產生梯度；接著由最佳化器（optimizer）套用實際的權重更新。

<a id="forward-pass-vs-backward-pass"></a>

## 前向傳遞與反向傳遞的比較

| | 前向傳遞 | 反向傳遞 |
| --- | --- | --- |
| 方向 | 從輸入到輸出 | 從損失到每個權重的梯度 |
| 訓練時使用 | 是 | 是 |
| 生成時使用 | 是——兩者中唯一使用的 | 否 |
| 改變權重 | 否 | 計算調整量；由最佳化器套用 |

<a id="why-it-matters-for-agents"></a>

## 為什麼這對代理人很重要

在權重凍結的一般推論中，生成並不會更新模型的參數——對話中回應變得更好，本身並不能證明權重有更新。（有些系統刻意打破這一點，在服務期間進行訓練——請見 [test-time training](https://arxiv.org/abs/2305.18466)，它針對每個測試輸入，用檢索到的範例進行微調——但那是一種特定的設計選擇，不是一般推論會做的事。）這也解釋了一種成本上的不對稱：推論（只有前向傳遞）比訓練（前向加反向）便宜，這是使用模型遠比訓練模型便宜的部分原因。

**實務延伸：** 數值上的逐步解說，請見[第 2 講推論與訓練的試算](../lectures/02b-inference-and-training-dry-run.md#4-forward-compute-the-current-prediction)，其中在一個小型教學網路上計算了前向傳遞、損失、連鎖律梯度，以及兩次權重更新。

<a id="check-your-understanding"></a>

## 檢查你的理解

一位隊友說：「模型在這次對話中學到了新東西，因為它後來的回應變好了。」運用前向傳遞與反向傳遞的區別，你會請他先檢查什麼，才接受這個主張？
