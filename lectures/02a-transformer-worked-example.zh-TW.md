<!-- translated-from: lectures/02a-transformer-worked-example.md @ 2d94740f5ac1959f134e6fe9086468fc799bd749 -->
<a id="lecture-2-companion-from-input-tokens-to-the-next-token"></a>

# 第 2 講延伸導讀：從輸入 token 到下一個 token

**實務延伸。** 句子來自第 2 講。token 嵌入、位置向量與投影規則都是為了這次手算而編造的。所有產生的分數與機率都只屬於這個玩具模型。我們追蹤一個區塊中的一個注意力頭及其殘差步驟。[句子，PDF 第 8 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=8) · [Transformer 區塊，PDF 第 50–60 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=50)

**閱讀時間：** 約 5 分鐘。

<a id="1-start-with-a-sentence-from-the-lecture"></a>

## 1. 從課堂中的一個句子開始

取 **“The class was about agents.”** 這句話，並把 **`The class was about`** 交給模型。把每個詞以及句點都當作一個 token。

<a id="2-add-token-and-position-vectors"></a>

## 2. 加上 token 向量與位置向量

把 token 嵌入與位置向量逐元素相加，得到輸入列。[第 2 講，PDF 第 28–31 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=28) · [原始 Transformer 論文，§3.5](https://papers.nips.cc/paper_files/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf#page=5)

| 位置與 token | token 嵌入 | 位置向量 | 總和 |
| --- | ---: | ---: | ---: |
| 1 · `The` | `[0, 1]` | `[0, 0]` | `[0, 1]` |
| 2 · `class` | `[1, 0]` | `[1, 0]` | `[2, 0]` |
| 3 · `was` | `[-1, 1]` | `[1, 1]` | `[0, 2]` |
| 4 · `about` | `[1, -1]` | `[0, 2]` | `[1, 1]` |

<a id="3-use-q-k-and-v-to-read-the-prefix"></a>

## 3. 用 Q、K 與 V 讀取前綴

在這個例子中，Q 是第二個座標，K 是第一個座標，V 則是整列。最後一個 token `about` 的 **Q = 1**，它可以讀取全部四個位置。把它的 Q 乘上每個 K，再對分數套用 softmax。這裡的點積縮放係數是 `sqrt(1) = 1`。[第 2 講，PDF 第 33–40 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=33)

| `about` 可以讀取的位置 | K | 分數（`Q × K`） | 權重 | V |
| --- | ---: | ---: | ---: | ---: |
| `The` | 0 | 0 | 8.26% | `[0, 1]` |
| `class` | 2 | 2 | 61.03% | `[2, 0]` |
| `was` | 0 | 0 | 8.26% | `[0, 2]` |
| `about` | 1 | 1 | 22.45% | `[1, 1]` |

把每個 V 乘上它的權重，再把結果相加：

```text
0.0826 × [0, 1] + 0.6103 × [2, 0] + 0.0826 × [0, 2] + 0.2245 × [1, 1]
≈ [1.445, 0.472]
```

把這個結果加到原本的 `about` 列 `[1, 1]` 上，得到 **`[2.445, 1.472]`**。這個加法就是殘差步驟。

<a id="4-predict-the-next-token"></a>

## 4. 預測下一個 token

在輸出層中，用第一個數字作為 `agents` 的 logit，第二個數字作為 `.` 的 logit，其他四個 token 的 logit 則各為 0。以溫度 1 套用 softmax。

| 詞彙候選 | Logit | 下一個 token 的機率 |
| --- | ---: | ---: |
| `agents` | 2.445 | 58.0% |
| `.` | 1.472 | 21.9% |
| `The`、`class`、`was`、`about` | 各為 0 | 各為 5.0% |

貪婪解碼選擇 **`agents`**。第一次的 softmax 把權重分配到**可見的位置**上。這第二次的 softmax 則把機率分配到**詞彙候選**上。[第 2 講，PDF 第 18–22 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=18) · [第 2 講，PDF 第 50–60 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=50)

<a id="5-reuse-the-cached-keys-and-values"></a>

## 5. 重複使用快取的 key 與 value

**預填**（prefill）會儲存提示詞的四組 K 與 V。一旦選定 `agents`，它的嵌入 `[-1, 2]` 與位置向量 `[1, 2]` 相加得到 `[0, 4]`。這個新的列給出 **Q = 4**、K = 0，以及 V = `[0, 4]`。

`agents` 對同一個快取中 `class` 的 K 得到的分數是 `4 × 2 = 8`。用四組快取的配對與這組新配對計算注意力，然後把新的配對儲存起來，供下一步使用。重複步驟 4，得到的 logit 約為 **`.` 的 4.020** 與 **`agents` 的 1.980**，所以貪婪解碼選擇句點。

**為什麼第一個 token 可能花比較久？** 在能選出 `agents` 之前，四個尚未快取的提示詞 token 都要先通過模型。建立 KV 快取是這次傳遞的一部分，與注意力以及每個區塊的其餘部分一起進行。[預填與解碼，PDF 第 123 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=123) · [KV 快取與延遲，PDF 第 133–135 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=133) · [預填、解碼與 KV 快取](../concepts/prefill-decode-and-kv-cache.md)

**檢查你的理解。** 當你附加 `agents` 之後，預測句點時用的是誰的 Q？哪些 K 與 V 可以從快取中讀取？
