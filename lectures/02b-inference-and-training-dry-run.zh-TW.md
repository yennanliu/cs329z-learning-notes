<!-- translated-from: lectures/02b-inference-and-training-dry-run.md @ 25ad01f19f6fafca8a02ef99f33ae048550e4277 -->
<a id="llm-inference-and-training-a-dry-run"></a>

# LLM 的推論與訓練：手算演練

**實務延伸：** 文中的候選機率、小型網路與兩次訓練更新，都是貢獻者自行設計的教學範例。

**課程連結：** [第 2 講：LLMs for Builders](02-llms-for-builders.md)，特別是解碼（decoding）與下一個 token 的訓練。請參考[課堂投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf)，以及較簡短的[前向傳播與反向傳播](../concepts/forward-and-backward-pass.md)概念導讀。

**閱讀時間：** 約 15 分鐘。

<a id="1-how-do-inference-and-training-differ"></a>

## 1. 推論與訓練有什麼不同？

- **推論（inference）：** 使用現有的參數預測下一個 token，再選出一個並附加上去。

- **訓練（training）：** 使用資料中的目標計算誤差，再調整參數。

| 比較 | 推論 | 本例中的訓練 |
|---|---|---|
| 主要目的 | 產生後續文字 | 改善預測 |
| 是否計算下一個 token 的機率？ | 是 | 是 |
| 是否需要資料中的目標 token？ | 生成時不需要 | 是 |
| 是否需要選出一個 token？ | 是，生成時需要 | 計算這個損失時不需要 |
| 是否更新模型參數？ | 一般生成時不會 | 是 |

<a id="2-inference-predict-then-select"></a>

## 2. 推論：先預測，再選擇

假設輸入是：

> The class was about to

<a id="how-does-text-become-a-prediction"></a>

### 文字如何變成預測？

```text
Text: The class was about to
        ↓
[Preprocessing | outside the model]
  Tokenizer: split text into tokens and map them to IDs
        ↓
  Sequence of token IDs
        ↓
[LLM itself | treating logits as the output boundary]
  Embedding: look up a learnable vector for each ID
        ↓
  Vector representations and position information
  (the way they are combined depends on the model)
        ↓
  Multiple Transformer layers
    · Causal self-attention: incorporate the permitted context
    · Feed-forward network: transform features at each position
    (residual connections, normalization, and other details omitted)
        ↓
  Contextual representations at each position
        ↓
  Output projection (language-modeling head)
        ↓
  Logits for tokens in the vocabulary
        ↓ Take the logits at the last position in the current sequence
[Generation control | usually handled by code outside the model]
  Softmax: convert logits into next-token probabilities
        ↓
  Decoding strategy: select the next token
  (for example, greedy decoding or sampling)
        ↓
  Append the selected token ID to the sequence
        ├─ Stopping condition not met: return to the model and predict again
        └─ Display output: the tokenizer decodes the ID sequence into text
```

**邊界：**

1. 分詞器（tokenizer）負責在文字與 token ID 之間轉換。

2. 嵌入（embedding）把離散的 token ID 轉換成向量；模型產生 logits。

3. 生成控制依照解碼策略選出一個 token。

<a id="21-the-model-predicts-the-next-token"></a>

### 2.1 模型預測下一個 token

token 是模型處理的文字單位。文字會先被轉換成 token ID。給定上下文，模型會為候選的下一個 token 計算原始分數，稱為 **logits**。Softmax 把這些分數轉換成機率：

$$
p_i=\frac{e^{z_i}}{\sum_j e^{z_j}}
$$

其中：

- 令 $z_i$ 為候選 token $i$ 的 logit。

- 令 $p_i$ 為它的預測機率。

- 分母是所有候選的分數取指數後的總和。

課堂把序列機率分解為各 token 在其前綴條件下的機率乘積。這就是根據上下文預測下一個 token 的基礎；下面的候選與機率是本補充資料自己的例子。[第 2 講，PDF 第 7 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=7)。

假設我們得到：

| 候選 token | 機率 |
|---|---|
| ` start` | 50% |
| ` begin` | 30% |
| ` end` | 15% |
| 其他所有候選合計 | 5% |

為了說明，假設每個顯示的字都是一個 token，包含所顯示的前導空格。**此時我們得到的是一個機率分布；還沒有選出任何輸出 token。**

<a id="22-greedy-decoding-choose-the-highest-probability"></a>

### 2.2 貪婪解碼：選擇機率最高的

貪婪解碼（greedy decoding）在每一步都選出最可能的候選。見 [Hugging Face: Greedy search](https://huggingface.co/docs/transformers/generation_strategies#greedy-search)。

在我們的例子中，`start` 的機率最高，產生：

> The class was about to start

<a id="23-sampling-draw-according-to-the-probabilities"></a>

### 2.3 取樣：依照機率抽選

取樣（sampling）是從機率分布中抽選，所以它不一定會選出最可能的 token。見 [Hugging Face: Sampling](https://huggingface.co/docs/transformers/generation_strategies#sampling)。

對一個在 0 與 1 之間均勻抽出的亂數 $r$：

| $r$ 的範圍 | 選出的 token |
|---|---|
| $0 \le r < 0.50$ | ` start` |
| $0.50 \le r < 0.80$ | ` begin` |
| $0.80 \le r < 0.95$ | ` end` |
| $0.95 \le r < 1$ | 其他候選，各有自己的區間 |

如果 $r=0.72$，就選 ` begin`：

> The class was about to begin

因此，即使預測的機率完全相同，取樣也可能產生不同的結果。

<a id="24-top-k-top-p-and-temperature"></a>

### 2.4 Top-k、top-p 與溫度

這些設定會調整候選集合或取樣權重。參數定義請見 [PDF 第 18–22 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=18)與 [Hugging Face: GenerationConfig](https://huggingface.co/docs/transformers/main_classes/text_generation#transformers.GenerationConfig)。

| 設定 | 效果 | 例子 |
|---|---|---|
| Top-k | 只保留機率最高的 $k$ 個候選 | 當 $k=2$ 時，保留 start 與 begin |
| Top-p | 依機率由高到低保留候選，直到累積機率達到門檻 | 當 $p=0.9$ 時，保留前三個，合計 95% |
| 溫度（temperature） | 調整分布的集中程度 | 較低的正溫度讓分布更尖銳；較高的溫度讓分布更平坦 |

移除候選之後，要對保留下來的候選重新正規化機率。例如，top-k 設為 2 時：

$$
P(\text{start})=\frac{0.5}{0.5+0.3}=0.625
$$

$$
P(\text{begin})=\frac{0.3}{0.5+0.3}=0.375
$$

<a id="temperature-example-adjust-logits-then-compute-probabilities"></a>

#### 溫度範例：先調整 logits，再計算機率

溫度不會直接修改模型權重。在生成時，把每個候選的 logit 除以同一個正的溫度 $T$，再套用 softmax：

$$
p_i(T)=\frac{e^{z_i/T}}{\sum_j e^{z_j/T}}\qquad(T>0)
$$

其中 $z_i$ 是原始分數，$p_i(T)$ 是調整後的取樣機率。步驟是：原始 logits → 除以溫度 → softmax → 取樣。見 [Hugging Face: TemperatureLogitsWarper](https://huggingface.co/docs/transformers/internal/generation_utils#transformers.TemperatureLogitsWarper)。

這是另一個獨立的教學範例，不是前面 50%、30%、15% 的分布。假設只有三個候選——start、begin 與 end——logits 為 $[2,1,0]$。套用公式並四捨五入得到：

| 溫度 $T$ | logits 除以溫度 | start 的機率 | begin 的機率 | end 的機率 |
|---|---|---|---|---|
| $0.5$ | $[4,2,0]$ | 86.7% | 11.7% | 1.6% |
| $1$ | $[2,1,0]$ | 66.5% | 24.5% | 9.0% |
| $2$ | $[1,0.5,0]$ | 50.6% | 30.7% | 18.6% |

例如，在 $T=0.5$ 時：

$$
P(\text{start})=\frac{e^{2/0.5}}{e^{2/0.5}+e^{1/0.5}+e^{0/0.5}}=\frac{e^4}{e^4+e^2+1}\approx0.867
$$

- **低溫，$0<T<1$：** 放大 logit 之間的差距，讓領先的候選優勢更大，分布更集中。

- **$T=1$：** 原始 logits 及其 softmax 分布保持不變。

- **高溫，$T>1$：** 縮小 logit 之間的差距，讓落後的候選得到更多機率，分布更平坦。有限的溫度不一定會讓分布變成均勻分布。

**溫度改變的是領先者優勢的大小；它不會改變哪個候選排第一。**

> 貪婪解碼直接挑出贏家；取樣則是抽一張彩券。Top-k 與 top-p 訂定參賽資格；溫度調整中獎權重。

<a id="25-append-to-the-context-and-predict-again"></a>

### 2.5 附加到上下文，再預測一次

假設我們選了 `begin`。下一輪使用：

> The class was about to begin

它會再次預測下一個 token。如果選出的 token 是句點，我們得到：

> The class was about to begin.

生成迴圈是：

```text
Current context
    ↓
Model computes logits
    ↓
Convert to a probability distribution
    ↓
Select the next token
    ↓
Append the token to the context
    ↓
Continue predicting
```

生成會在遇到結束 token、停止條件或長度上限時停止。見 [Hugging Face: GenerationConfig](https://huggingface.co/docs/transformers/main_classes/text_generation#transformers.GenerationConfig)。

**推論期間，上下文會改變，但一般生成不會更新模型參數。**

<a id="3-training-where-do-those-probabilities-come-from"></a>

## 3. 訓練：那些機率是從哪裡來的？

下一個問題是：

> 為什麼模型給 start 較高的機率？

訓練並不是直接把某個機率設成指定的數字，而是：

1. 用目前的參數計算預測。

2. 用資料中的目標計算損失（loss）。

3. 用反向傳播（backpropagation）計算梯度。

4. 用這些梯度更新參數。

用更新後的參數重新計算時，機率就會改變。下面的小模型讓我們可以用手算走過一遍。

<a id="31-how-do-we-turn-source-text-into-training-examples"></a>

### 3.1 如何把原始文字變成訓練樣本？

使用同一個句子，並假設每個字是一個 token：

```text
Source text: The class was about to start

Input position   1       2       3       4       5
Input token      The     class   was     about   to
Target token     class   was     about   to      start
```

在每個位置，任務是預測下一個 token：

| 模型在該位置可使用的前綴 | 目標 token |
|---|---|
| The | class |
| The class | was |
| The class was | about |
| The class was about | to |
| The class was about to | start |

<a id="32-if-the-text-is-all-there-can-the-model-peek-ahead"></a>

### 3.2 既然整段文字都在，模型能偷看後面嗎？

關鍵在於**因果遮罩**（causal mask）。整個輸入序列可以一起處理，但每個位置的自注意力只能使用該位置及其之前的 token。在這個矩陣中，列是正在處理的位置，行是它們可以注意的輸入位置：

```text
           The  class  was  about  to
The         ✓     ×     ×     ×    ×
class       ✓     ✓     ×     ×    ×
was         ✓     ✓     ✓     ×    ×
about       ✓     ✓     ✓     ✓    ×
to          ✓     ✓     ✓     ✓    ✓
```

<a id="33-training-and-generation-known-prefixes-or-your-own-continuation"></a>

### 3.3 訓練與生成：已知的前綴，還是自己的續寫？

**訓練時**，我們使用資料中正確的前綴，這通常稱為 teacher forcing。因為所有位置的輸入都是已知的，Transformer 可以在一次前向傳播中平行計算多個位置的預測，同時仍遵守因果遮罩。各有效位置的損失可以先彙總，再進行反向傳播與參數更新；不必每預測一個位置就更新一次。

**生成時**，未來的內容是未知的。我們必須先選出一個 token，把它附加到上下文，再預測一次。因此，訓練通常使用資料中的前綴，而生成則會遇到自己先前的輸出。見 [Hugging Face: Generation strategies](https://huggingface.co/docs/transformers/generation_strategies)。

接下來，把候選縮減為 start 與 end，用手算一次參數更新。

<a id="34-define-the-input-target-and-model"></a>

### 3.4 定義輸入、目標與模型

我們的例子是：

- 輸入：`The class was about to`

- 下一個 token：`start`

為了簡化，假設只有兩個候選：start 與 end。把目標表示為 one-hot 向量：

| 候選 | 目標值 $y_i$ |
|---|---|
| start | 1 |
| end | 0 |

假設上下文已經被轉換成一個固定特徵 $x=2$，接著是這個小型網路：

$$
a=wx
$$

$$
h=\operatorname{ReLU}(a)
$$

$$
z_{\text{start}}=uh,\qquad z_{\text{end}}=0
$$

其中：

- $w$ 與 $u$ 是可訓練的權重。

- $a$ 是加權後的輸入。

- $h$ 是中間特徵。

- $z$ 代表輸出分數。

- $\operatorname{ReLU}(a)=\max(0,a)$。

初始化：

$$
w=0.5,\qquad u=0
$$

這裡的 $x$ 是簡化後的上下文特徵，不是 token ID。end 的分數刻意固定為 0。這個小型網路是用來說明訓練機制的，不是 Transformer 的實作。

<a id="4-forward-compute-the-current-prediction"></a>

## 4. 前向：計算目前的預測

先計算中間特徵：

$$
a=0.5\times2=1
$$

$$
h=\operatorname{ReLU}(1)=1
$$

再計算 logits：

$$
z_{\text{start}}=0\times1=0
$$

$$
z_{\text{end}}=0
$$

套用 softmax：

$$
p_{\text{start}}=\frac{e^0}{e^0+e^0}=0.5
$$

因此兩個候選的機率都是 50%。**訓練不需要先取樣一個 token；這個機率分布就足以計算損失。**

<a id="5-loss-evaluate-the-prediction-against-the-target"></a>

## 5. 損失：對照目標評估預測

使用交叉熵（cross-entropy）：

$$
L=-\sum_i y_i\ln p_i
$$

因為目標是 start：

$$
L=-[1\times\ln0.5+0\times\ln0.5]
$$

$$
L=-\ln0.5\approx0.6931
$$

one-hot 目標就像一個開關，只保留目標 token 的負對數機率。在這個例子中，start 的機率越高，損失越低；機率越低，損失越高。

<a id="6-backward-determine-how-to-adjust-the-weights"></a>

## 6. 反向：決定如何調整權重

損失衡量目前的預測有多差。梯度回答的是：

> 如果某個參數稍微改變，損失會往哪個方向變化？

先區分三個術語：

- **導數（derivative）：** 函數隨單一輸入變數改變而變化的速率。

- **偏導數（partial derivative）：** 改變一個變數、同時固定其他變數時的影響。

- **梯度（gradient）：** 由偏導數組成的向量。

反向傳播沿著計算路徑往回走，用連鎖律計算這些梯度。見 [Karpathy, building micrograd, 38:40](https://www.youtube.com/watch?v=VMj-3S1tku0&t=2320s)。

<a id="61-start-with-the-gradient-of-loss-with-respect-to-the-logit"></a>

### 6.1 從損失對 logit 的梯度開始

為了簡潔，記作：

$$
z=z_{\text{start}},\qquad p=p_{\text{start}}
$$

因為 end 的分數固定為 0：

$$
p=\frac{e^z}{e^z+1},\qquad L=-\ln p
$$

第一步，對機率微分損失：

$$
\frac{\partial L}{\partial p}=-\frac{1}{p}=-2
$$

第二步，對分數微分機率。對 $p=\frac{e^z}{e^z+1}$ 套用商法則：分子的導數 × 分母，減去分子 × 分母的導數，再全部除以分母的平方：

$$
\frac{\partial p}{\partial z}
=\frac{e^z(e^z+1)-e^z e^z}{(e^z+1)^2}
=\frac{e^z}{(e^z+1)^2}
$$

由於 $p=\frac{e^z}{e^z+1}$ 且 $1-p=\frac{1}{e^z+1}$，可改寫為：

$$
\frac{\partial p}{\partial z}
=\frac{e^z}{e^z+1}\cdot\frac{1}{e^z+1}
=p(1-p)
$$

這一輪 $p=0.5$，所以：

$$
\frac{\partial p}{\partial z}=0.5(1-0.5)=0.25
$$

用連鎖律相乘：

$$
\frac{\partial L}{\partial z}=\frac{\partial L}{\partial p}\frac{\partial p}{\partial z}=(-2)\times0.25=-0.5
$$

負號代表在局部範圍內，提高 start 的分數會降低損失。

<a id="62-propagate-the-gradient-back-to-u-and-h"></a>

### 6.2 把梯度傳回 $u$ 與 $h$

因為 $z=uh$：

$$
\frac{\partial L}{\partial u}=\frac{\partial L}{\partial z}\frac{\partial z}{\partial u}=(-0.5)\times h=-0.5
$$

以及：

$$
\frac{\partial L}{\partial h}=\frac{\partial L}{\partial z}\frac{\partial z}{\partial h}=(-0.5)\times u=0
$$

注意 $h$ 的值是 1，梯度卻是 0。因為 $u=0$，$h$ 的任何變化仍會被乘以 0，無法影響輸出分數。

<a id="63-pass-through-relu-and-back-to-w"></a>

### 6.3 通過 ReLU，回到 $w$

因為 $a=wx=1>0$，ReLU 在這裡的導數是 1。

此外：

$$
\frac{\partial a}{\partial w}=x=2
$$

因此：

$$
\frac{\partial L}{\partial w}=\frac{\partial L}{\partial h}\frac{\partial h}{\partial a}\frac{\partial a}{\partial w}=0\times1\times2=0
$$

**這一輪 $w$ 的梯度為零，是因為 $u=0$，而不是因為 ReLU 擋住了梯度。**

<a id="64-what-is-the-chain-rule-doing"></a>

### 6.4 連鎖律在做什麼？

完整的路徑是：

```text
Forward:  w → a → h → z → p → L
Backward: L → p → z → h → a → w
```

要計算 $w$ 的梯度，就把路徑上的局部導數相乘：

$$
\frac{\partial L}{\partial w}=\frac{\partial L}{\partial p}\frac{\partial p}{\partial z}\frac{\partial z}{\partial h}\frac{\partial h}{\partial a}\frac{\partial a}{\partial w}
$$

$$
=(-2)\times0.25\times0\times1\times2=0
$$

> 往回走，乘上每一個局部導數。如果一個變數透過多條路徑影響損失，就把這些路徑的貢獻加起來。

<a id="7-update-actually-change-the-weights"></a>

## 7. 更新：真正改變權重

算出梯度之後，才更新參數。這裡使用基本的梯度下降：

$$
\theta'=\theta-\eta\frac{\partial L}{\partial\theta}
$$

學習率 $\eta$ 控制更新的大小。設 $\eta=0.5$：

$$
u'=0-0.5(-0.5)=0.25
$$

$$
w'=0.5-0.5(0)=0.5
$$

這一輪只有 $u$ 改變。**一輪中的所有梯度，都要用更新前的參數計算。不要先更新一個參數，再用它的新值計算其餘的梯度。**

<a id="8-forward-again-check-whether-the-prediction-improved"></a>

## 8. 再做一次前向：檢查預測是否改善

用更新後的參數重新計算：

$$
h'=\operatorname{ReLU}(0.5\times2)=1
$$

$$
z'_{\text{start}}=0.25\times1=0.25
$$

新的機率是：

$$
p'_{\text{start}}=\frac{e^{0.25}}{e^{0.25}+e^0}\approx0.5622
$$

新的損失是：

$$
L'=-\ln p'_{\text{start}}\approx0.5759
$$

| 數值 | 更新前 | 更新後 |
|---|---|---|
| $u$ | 0 | 0.25 |
| $w$ | 0.5 | 0.5 |
| start 的 logit | 0 | 0.25 |
| start 的機率 | 50% | 約 56.22% |
| 損失 | 約 0.6931 | 約 0.5759 |

模型在這個例子上的預測改善了。下一輪 $u$ 不再是 0，所以梯度也可能傳到 $w$。

<a id="81-a-second-training-round-the-earlier-weight-starts-learning-too"></a>

### 8.1 第二輪訓練：較前面的權重也開始學習

使用同樣的例子、模型與學習率 $\eta=0.5$。以下全部是針對這個教學模型的手算結果，不是課程的實驗資料。下標代表更新次數：一開始 $u_0=0$、$w_0=0.5$；第一次更新後，$u_1=0.25$、$w_1=0.5$。計算過程中保留額外的精確度，只在顯示時四捨五入。

<a id="step-1-forward-start-with-the-weights-from-the-first-update"></a>

#### 步驟 1. 前向：從第一次更新後的權重開始

上一節的新前向傳播，也就是第二輪計算梯度所需的前向傳播：

$$
a_1=w_1x=0.5\times2=1,\qquad h_1=\operatorname{ReLU}(a_1)=1
$$

$$
z_1=u_1h_1=0.25,\qquad p_1=\frac{e^{0.25}}{e^{0.25}+1}\approx0.5621765
$$

$$
L_1=-\ln p_1\approx0.5759394
$$

<a id="step-2-backward-this-time-the-gradient-passes-through-a-nonzero-u"></a>

#### 步驟 2. 反向：這一次，梯度會通過不為零的 u

套用同樣的連鎖律，目標仍是 start：

$$
\frac{\partial L_1}{\partial z_1}=\left(-\frac{1}{p_1}\right)p_1(1-p_1)=p_1-1\approx-0.4378235
$$

傳到輸出權重：

$$
\frac{\partial L_1}{\partial u_1}=(p_1-1)h_1\approx-0.4378235
$$

傳到中間特徵：

$$
\frac{\partial L_1}{\partial h_1}=(p_1-1)u_1\approx-0.1094559
$$

因為 $a_1>0$，ReLU 的局部導數仍是 1：

$$
\frac{\partial L_1}{\partial w_1}=\frac{\partial L_1}{\partial h_1}\times1\times x\approx-0.1094559\times2\approx-0.2189117
$$

**這一次，$w$ 有不為零的梯度。** 第一輪時，$u_0=0$ 讓傳到網路前段的梯度為零。第二輪時，$u_1=0.25$ 讓損失對中間特徵的依賴得以傳回較前面的權重。

<a id="step-3-update-calculate-gradients-with-the-same-old-weights-then-update-both"></a>

#### 步驟 3. 更新：用同一組舊權重計算梯度，再同時更新兩者

$$
u_2=u_1-\eta\frac{\partial L_1}{\partial u_1}\approx0.25-0.5(-0.4378235)\approx0.4689117
$$

$$
w_2=w_1-\eta\frac{\partial L_1}{\partial w_1}\approx0.5-0.5(-0.2189117)\approx0.6094559
$$

不要先更新 $u$，再用 $u_2$ 計算這一輪 $w$ 的梯度。兩次更新都必須使用在任何參數改變之前算出的梯度。

<a id="step-4-forward-again-verify-the-second-rounds-result"></a>

#### 步驟 4. 再做一次前向：驗證第二輪的結果

$$
h_2=\operatorname{ReLU}(w_2x)\approx1.2189117
$$

$$
z_2=u_2h_2\approx0.5715620
$$

$$
p_2=\frac{e^{z_2}}{e^{z_2}+1}\approx0.6391,\qquad L_2=-\ln p_2\approx0.4477
$$

| 數值 | 初始 | 第一次更新後 | 第二次更新後 |
|---|---|---|---|
| 權重 $u$ | 0 | 0.25 | 約 0.4689 |
| 權重 $w$ | 0.5 | 0.5 | 約 0.6095 |
| 中間特徵 $h$ | 1 | 1 | 約 1.2189 |
| start 的 logit | 0 | 0.25 | 約 0.5716 |
| start 的機率 | 50% | 約 56.22% | 約 63.91% |
| 損失 | 約 0.6931 | 約 0.5759 | 約 0.4477 |

**第二輪時，輸出權重 $u$ 與產生中間特徵的權重 $w$ 都改變了。** 這說明了反向傳播如何讓較前面層的參數學習，前提是計算路徑上的局部導數允許梯度通過。兩輪都只使用一個樣本。在這個樣本上損失降低，並不能證明能推廣到其他句子，而梯度下降也不保證每一步都會降低損失。

<a id="9-summary"></a>

## 9. 總結

推論：

```text
Context → Forward → Probabilities → Select token → Append to context
```

這裡示範的訓練流程：

```text
Context + target token → Forward → Loss → Backward → Update model parameters
```

> 推論用參數做預測；訓練用目標調整參數。

模型並不是單純儲存一張固定的下一個字機率表。在這個例子中，我們實際修改的是權重。logits 與機率是用新權重重新計算出來的結果。
