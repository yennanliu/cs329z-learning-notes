<!-- translated-from: lectures/02-llms-for-builders.md @ 095cdc0da8672a4d8b73a47beefcbaf54a1995f7 -->
<a id="lecture-2-llms-for-builders"></a>

# 第 2 講：給建構者的 LLM 入門

**課程資料：** [第 2 講投影片][lecture-slides] | [課堂影片](https://youtu.be/Vr1NzH8bT44) | [課程時程](https://cs329z.stanford.edu/)

**閱讀時間：** 約 30 分鐘。**建議先讀：** 不需要。本頁從語言模型是什麼開始講起。

這一講分成五個部分：語言模型是什麼、語言模型架構、訓練、推論（inference），以及用於代理人（agent）的 LLM。五個部分都已在下方完成初稿；本頁仍在審閱中。

較短的概念導讀：[注意力與可用上下文](../concepts/attention-and-usable-context.md)；[訓練階段](../concepts/training-stages.md)；[前向傳遞與反向傳遞](../concepts/forward-and-backward-pass.md)；[prefill、decode 與 KV cache](../concepts/prefill-decode-and-kv-cache.md)；[推論時擴展](../concepts/inference-time-scaling.md)；[結構化輸出與驗證](../concepts/structured-output-and-validation.md)；[上下文工程](../concepts/context-engineering.md)；[編碼器－解碼器架構的歷史](../concepts/encoder-decoder-architecture-history.md)；[解碼策略的歷史](../concepts/decoding-strategy-history.md)。

<details>
<summary>本頁如何引用來源</summary>

下方的投影片引用使用 PDF 頁碼，並連結到所引用的頁面。

有些重點來自講者口頭所說，而非投影片。這些內容會引用[課堂影片](https://youtu.be/Vr1NzH8bT44)並附上時間戳連結，例如「課堂影片，52:13」。時間戳取自影片的自動字幕，字幕每行的起始時間約相隔 8 秒（從不超過 15 秒），因此所引用的重點會在連結時間之後 15 秒內開始。由於字幕是機器產生的，含有辨識錯誤，口頭內容以轉述呈現，只引用簡短且不會有歧義的片語。

</details>

<a id="llm-stack"></a>

## LLM 技術堆疊

雖然 CS 329Z 聚焦於 LLM 技術堆疊應用層的代理人，但了解下面幾層，能幫助我們選擇模型，並依照模型的長處與限制來設計代理人系統。

![LLM 技術堆疊：應用層（代理人、聊天機器人、RAG）建立在調適層（微調、蒸餾、情境內學習、LoRA、從回饋中學習）之上，調適層又建立在工程層（tokenizer、架構、預訓練、後訓練、RL、縮放定律、GPU kernel、分散式運算）之上。](../resources/llm-stack.svg)

<a id="part-1-what-are-language-models-slides-6-23"></a>

## 第一部分：語言模型是什麼？（投影片第 6–23 頁）

<a id="a-probability-model-over-token-sequences"></a>

### 定義在 token 序列上的機率模型

語言模型會為一串 **token** 序列指定一個機率。根據機率的連鎖律，整個序列的機率等於各個下一個 token 機率的乘積，而每個機率都以前面的 token 為條件（[投影片第 7–9 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=7)）：

```text
P(x1, x2, ..., xn) = P(x1) * P(x2 | x1) * ... * P(xn | x1, ..., x(n-1))
```

以投影片中的句子「The class was about agents.」為例，模型會根據已經看到的前綴，為每個接續的 token 打分數。把許多很小的機率相乘會得到極小的數字，所以實作上通常改為加總**對數機率**（log probabilities）。這個本質很重要：即使應用程式要求模型給出答案、計畫或工具呼叫（tool call），模型當下的預測仍然是一個在可能的下一個 token 上的分布。

<a id="why-generation-follows-from-the-model"></a>

### 為什麼生成能力來自模型本身

這一講對比了兩類模型：**判別式**（discriminative）模型負責區分類別，**生成式**（generative）模型則學習資料的分布（[投影片第 10–13 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=10)）。既然語言模型提供下一個 token 的分布，我們就可以反覆選出一個 token、把它接到前綴後面，再要求下一個分布。這個迴圈就能生成文字（[投影片第 14–19 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=14)）。被選中的 token 會改變前綴，因此也會改變之後所有的預測。

<a id="decoding-is-a-design-choice"></a>

### 解碼是一項設計選擇

**機率分布要怎麼變成文字？** 我們選擇一種**解碼方法**（decoding method）來挑出下一個 token，把它接到文字後面，然後重複。例如，貪婪解碼（greedy decoding）每次都選最可能的下一個 token，而取樣（sampling）則可能選到機率較低的 token。第一個選擇會改變前綴，所以也會改變之後所有的預測。這就是為什麼兩種方法從同樣的起始文字出發，可能產生不同的續寫。

最可能的下一個 token 不一定會產生最好的*整個序列*。這一講介紹了幾種把下一個 token 機率轉成輸出的方式（[投影片第 18–22 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=18)）：

| 方法 | 基本概念 | 需要注意的取捨 |
| --- | --- | --- |
| 貪婪解碼 | 每一步都選最可能的 token。 | 簡單又快速，但局部最佳的 token 可能導致較差的續寫。 |
| 溫度（temperature） | 在選擇前重塑下一個 token 的分布。 | 較低的值會把機率集中在可能的 token 上；較高的值會增加多樣性。 |
| Top-k 取樣 | 只從機率最高的 `k` 個 token 中取樣。 | 去除長尾，但即使分布異常尖銳或平坦，仍保留固定數量的候選。 |
| Nucleus（top-p）取樣 | 從累積機率達到 `p` 的最小 token 集合中取樣。 | 候選集合的大小會隨分布調整。 |
| 束搜尋（beam search） | 保留數個高分的部分序列，並一起擴展。 | 能看得比單一局部最佳選擇更遠，但時間與記憶體成本較高。 |

溫度改變的是方法偏好高機率 token 的程度；它本身並不會選出 token。**技術補充：** 溫度那張投影片描述的是把機率除以 `T` 再重新正規化。在標準解碼中，溫度是在 softmax 之前作用於 *logits*（等價於把機率取 `1/T` 次方再重新正規化）。這就是為什麼降低 `T` 會讓分布變尖銳，而不是維持不變。

**實務延伸：溫度與 top-p。** 在一個玩具分布中，A 和 B 一開始分別是 80% 和 20%。在 `T = 0.5` 時，把兩個機率平方。把 0.64 和 0.04 除以它們的和 0.68，得到 A 約 94.1%、B 約 5.9%。

在 `top-p = 0.9` 時，A 的 94.1% 單獨就超過門檻，所以過濾後 A 擁有 100% 的機率。在 `T = 1` 或 `T = 2` 時，必須保留 B 才能達到門檻。圖中顯示的是過濾前的機率。

![在固定的 top-p 門檻 90% 下，T = 0.5 時只保留 A；T = 1 和 T = 2 時 A 和 B 都會保留。](../resources/lecture-02/temperature-and-top-p.svg)

在問答時間，講者對溫度補充了幾點。投影片上顯示的數值並不是通用的上下限：溫度是一個縮放因子，用來讓分布攤開或集中，所以像 5 這樣的特定值並沒有直接的解釋（[課堂影片，11:51](https://youtu.be/Vr1NzH8bT44?t=711)）。被問到在生成過程中改變溫度時，講者表示沒怎麼看過這種做法，而且「一時想不到」（"off the top of my head"）有什麼理由會讓 KV cache 失效（[課堂影片，13:28](https://youtu.be/Vr1NzH8bT44?t=808)）。講者說溫度通常不是學出來的：它不在訓練中使用，通常是在之後、模型被使用時才設定，這也包括強化學習，因為推演（rollout）是從模型取樣而來。講者給的理由是它沒有梯度訊號，因為它主要用於推論（[課堂影片，14:29](https://youtu.be/Vr1NzH8bT44?t=869)）。溫度也會影響推理模型，而為推理模型調整溫度是另一項設計決策（[課堂影片，15:37](https://youtu.be/Vr1NzH8bT44?t=937)）。

**技術補充：** 這兩段話描述的都是標準設定，而不是數學上的限制。標準的 softmax 溫度要求 `T > 0`，當 `T` 趨近 0 時的極限就是貪婪解碼，所以真正缺少的是一個通用的上限。在標準的語言模型訓練中，取樣溫度是在推論時選定的超參數，而不是被最佳化的參數。但它也可以是：`softmax(logits / T)` 對 `T` 可微分，而溫度縮放（temperature scaling）這種在驗證集上擬合單一 `T` 的校準方法，就是一個既有的例子（[Guo et al., 2017, section 4.2](https://proceedings.mlr.press/v70/guo17a/guo17a.pdf#page=6)）。

被問到在沒有搜尋目標的情況下，束搜尋如何在各個 beam 之間做選擇時，講者說這取決於任務：外部的驗證器（verifier）或價值函數可以引導選擇，例如在數學問題上；或者語言模型本身也可以往前多看幾個 token，判斷某個序列是否更有可能（[課堂影片，13:44](https://youtu.be/Vr1NzH8bT44?t=824)）。

[這一部分的結尾投影片（投影片第 22 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=22)從任務與預算的角度來看這些選擇：像程式碼或數學這類可預測的輸出，通常偏好較低的多樣性；創意寫作則可能受益於較高的多樣性。束搜尋也會花費更多運算與記憶體。這些是需要測試的傾向，而不是正確性的保證。

**這些方法從何而來？** 這一講把這張表當作一個快照呈現；它沒有解釋這個領域為什麼從一種方法轉向下一種。關於這段歷史，請見[編碼器－解碼器架構的歷史](../concepts/encoder-decoder-architecture-history.md)（為什麼編碼與解碼會是分開的步驟，從 Shannon 1948 到 GPT-1）以及[解碼策略的歷史](../concepts/decoding-strategy-history.md)（為什麼從大約 2016 年開始，束搜尋讓位給 top-k 與 top-p）。

**實務延伸：** [推論與訓練的手算演練](02b-inference-and-training-dry-run.md#2-inference-predict-then-select)用示意性的 token 機率，一步步走過貪婪選擇、取樣、top-k、top-p 與溫度。

<a id="what-this-suggests-for-agent-builders"></a>

### 這對代理人建構者有什麼啟示

這一部分說明了為什麼同一個提示詞（prompt）不一定每次執行都會產生相同的行動文字：生成取決於一個分布和解碼程序。但光是降低取樣的多樣性，並不能證明某個行動、參數或解釋是正確的。這是從這一講的機制推得的系統設計含義；後面的部分會談到結構化 I/O 和上下文工程（context engineering），在那裡我們可以檢視更強的控制手段。

**學習檢核：** 如果代理人對同一個提示詞執行兩次，提出了不同的工具呼叫，生成迴圈中的什麼可以解釋這個差異？如果你改用貪婪解碼，兩次執行現在都回傳同一個呼叫，這能證明那個呼叫是正確的嗎？

<a id="part-2-language-model-architecture-slides-24-91"></a>

## 第二部分：語言模型架構（投影片第 24–91 頁）

<a id="transformer-and-decoder-in-plain-language"></a>

### 用白話說明 Transformer 與解碼器

**Transformer** 是一種處理 token 及其相互關係的模型架構。它的核心機制**注意力**（attention）讓一個 token 的表示可以取用其他相關 token 的資訊。**僅解碼器 Transformer**（decoder-only Transformer）用這種架構來生成下一個 token：它讀取目前為止的文字，預測下一個 token 的分布，在選出一個 token 後重複這個過程。它的**因果**（causal）注意力可以使用較早的 token，但不能往後偷看未來的 token。

這裡的「解碼器」（*decoder*）指的是模型架構的一部分。而*解碼方法*（第一部分）則是另一條規則，用來從模型輸出的機率中選出 token。模型產生機率；解碼方法把機率轉成文字。

<a id="from-tokens-to-a-next-token-distribution"></a>

### 從 token 到下一個 token 的分布

這一講簡短回顧了語言模型的演進，從 n-gram、循環神經網路與 LSTM，一路到 Transformer（[投影片第 25–27 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=25)）。接著一步步建構出一個**僅解碼器 Transformer**（[投影片第 28–60 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=28)）。過程中，輸入的 token 變成 token 與位置資訊，通過重複堆疊的 Transformer 區塊，最後到達輸出下一個 token 機率的語言模型頭（language-model head）。下方注意力範例之後的圖呈現了整個迴圈。

每個 token 都會被轉成一個向量，稱為**嵌入**（embedding）。模型還需要位置資訊：沒有它，同樣的 token 向量無法告訴模型某個詞是否出現在另一個詞之前。投影片以把位置嵌入加到 token 嵌入上來呈現這一點（[投影片第 28–31 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=28)、[原始 Transformer 論文 §3.5](https://papers.nips.cc/paper_files/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf#page=5)）。接著一疊 Transformer 區塊會轉換這些向量。最後，語言模型頭為可能的下一個 token 產生分數，softmax 再把分數轉成機率（[投影片第 50–60 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=50)）。這些就是第一部分討論的機率。

**實務延伸。** 跟著 `The class was about` 走過 token 與位置向量、注意力、下一個 token 預測，以及第一個重複使用快取 key 與 value 的步驟。[Transformer 實例演算](02a-transformer-worked-example.md)

<a id="what-attention-does"></a>

### 注意力在做什麼

想想「The worker crashed because it ran out of memory.」這句話。要理解「it」，關於前面「worker」的資訊很有用。**自注意力**（self-attention）讓某個位置的表示可以納入同一序列中其他位置的資訊。它不提供字典定義，也不保證得出正確的解釋；它給模型一種結合上下文的方法。

投影片用輸入向量的三種學習而來的投影來建構注意力：**查詢（queries, Q）**、**鍵（keys, K）** 與**值（values, V）**（[投影片第 33–40 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=33)）。查詢會和鍵比較以產生相關性分數；這些分數變成注意力權重，決定值向量要如何組合。大致上就是：*哪些較早的資訊與這裡相關，又該貢獻多少？*

**實例演算：** 以「The worker crashed because it ran out of memory」為例，看看「it」所在的位置。它的查詢會和直到「it」為止每個可用位置的鍵比較（因果遮罩會排除「it」之後的所有內容）；假設得到的原始分數是「The」0.5、「worker」4.0、「crashed」1.0、「because」0.3，以及「it」本身 1.2。**這就是 softmax 登場的地方：** 它對每個分數取指數（`e^0.5 ≈ 1.65`、`e^4.0 ≈ 54.6`、`e^1.0 ≈ 2.72`、`e^0.3 ≈ 1.35`、`e^1.2 ≈ 3.32`，總和約 `63.6`），再把每個取指數後的分數除以總和，把五個原始分數轉成加總為 1 的權重——約 0.03、0.86、0.04、0.02 和 0.05。由於取指數會放大分數之間的差異，「worker」在原始分數上不算大的領先（4.0 對上次高的 1.2）會變成權重中的壓倒性占比。接著「it」的新表示就是用這些權重對五個值向量做加權總和，所以它最後主要攜帶的是「worker」的資訊。**這個注意力計算發生在每一個堆疊的 Transformer 區塊內，而不是在它們之前只做一次**——每個區塊都有自己學習而來的 Q/K/V 投影，所以「it」的表示會在所有層中逐步精煉。在最後一個區塊之後，語言模型頭只取最後一個位置得到的向量——是單一向量，而不是上面比較的那幾個候選位置——並把它和詞彙表中的每個詞比較，產生下一個 token 的分數。

![生成迴圈：前綴變成 token 嵌入加上位置資訊，通過重複的 Transformer 區塊，語言模型頭為最後一個位置的向量打分數，得出下一個 token 的機率。模型外部的解碼方法挑出一個 token，接到前綴後面，然後迴圈重複。](../resources/next-token-loop.svg)

**因果遮罩**（causal mask）防止一個位置注意到它之後的 token（[投影片第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=37)）。在預測下一個 token 時，模型不能偷看未來的 token。這門課也把「遮罩」（*mask*）一詞用在另外兩種機制上：第 6 講的觀察（observation）遮罩，以及第 11 講的損失遮罩，它們的作用各不相同。請見[三種遮罩有何不同](../concepts/agent-trajectories-and-loss-masking.md#three-masks-do-different-jobs)。

被問到為什麼需要遮罩時，講者解釋：訓練時整個序列都是已知的，但推論時模型無法以尚未生成的 token 為條件。沒有遮罩的話，對「The」之後那個 token 的預測就會已經以「class」為條件；遮罩讓訓練與生成保持一致（[課堂影片，23:27](https://youtu.be/Vr1NzH8bT44?t=1407)）。接下來有人追問：既然遮罩已經依循 token 順序，為什麼還需要位置嵌入？講者回答，沒有位置嵌入，模型就不會知道「was」出現在「class」之前（[課堂影片，24:18](https://youtu.be/Vr1NzH8bT44?t=1458)）。現場另一個人補充，沒有位置嵌入的話，遮罩是順序資訊進入網路的唯一地方，但資訊量少到網路通常學不起來：模型得靠一種在序列上「數數」的方式推算每個 token 的位置，而位置嵌入則直接提供了位置（[課堂影片，25:24](https://youtu.be/Vr1NzH8bT44?t=1524)）。

**多頭注意力**（multi-head attention）用不同的學習投影重複做注意力計算，再把它們的輸出結合起來（[投影片第 44–49 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=44)）。這讓模型有多種關聯 token 的方式，而不需要我們規定每個頭應該學什麼。

Transformer 區塊還包含前饋網路、層正規化與殘差連接；這一講把區塊堆疊很多次，然後才接到語言模型頭（[投影片第 50–59 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=50)）。注意力是核心，但不是整個模型。

<a id="what-softmax-does-in-attention"></a>

### softmax 在注意力中做什麼

**Softmax** 把分數轉成加總為 1 的正權重。例如，分數 `2`、`1`、`0` 會變成約 `0.67`、`0.24`、`0.09` 的權重。在注意力中，這些權重控制要從每個可用 token 取多少資訊。同樣的數學運算也出現在語言模型頭，但在那裡它把*詞彙分數*轉成*下一個 token 的機率*。注意力權重與下一個 token 的機率回答的是不同的問題。

<a id="why-context-length-changes-the-cost"></a>

### 為什麼上下文長度會改變成本

對於一個有 `n` 個 token 的序列，**完整 softmax 注意力**（full softmax attention）會在整個序列上比較位置。在處理整個序列時，它的注意力運算量隨序列長度呈平方成長，即 `O(n^2)`（[投影片第 61 和 87 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=61)）。和循環模型不同，它在訓練時跨位置的運算可以在 GPU 上有效率地平行化（[投影片第 61 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=61)）。在自迴歸生成時，實作可以在 **KV cache** 中重複使用先前算好的鍵與值；這個快取會隨上下文長度成長（[投影片第 87 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=87)）。

這一講接著介紹**線性注意力**（linear attention）（[投影片第 63–83 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=63)）。為什麼它要改動 softmax？在標準注意力中，某個查詢的 softmax 加權取決於它和所有可用鍵的比較。這會妨礙一種簡單的重新組合：讓我們把所有較早的鍵與值一次彙總到一個固定大小的狀態中。線性注意力方法使用不同的加權計算，讓運算可以重新組合：較早的 token 更新一個持續累積的狀態，新的 token 讀取這個狀態，而不是直接和每個較早的 token 比較。這可以讓注意力運算量隨序列長度線性成長，並讓狀態維持固定大小，而不是讓完整注意力的 KV cache 不斷變大（[投影片第 83 和 87 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=83)）。投影片稱之為「拿掉 softmax」（"dropping softmax"），但實際可用的線性注意力設計需要自己的加權與正規化規則；直接從 Transformer 刪掉 softmax 並不是一種可以直接替換的最佳化。

這種壓縮是有代價的。在完整注意力下，新的 token 可以直接參照較早的 token；在線性注意力下，它讀取的是這些 token 的壓縮表示。這一講展示了長上下文下的效能落差（[投影片第 84 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=84)），接著介紹結合完整注意力與線性注意力的**混合**設計（[投影片第 86–90 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=86)）。重點是取捨，而不是某種架構永遠勝出。

<a id="context-windows-are-not-the-same-as-usable-memory"></a>

### 上下文視窗不等於可用的記憶

[上下文長度的說明（投影片第 85 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=85)強調，位置處理方式與訓練會影響模型使用長輸入的效果。一個系統在技術上可能接受很長的上下文，卻仍難以找出或運用埋在其中的某個細節。實際的上下文上限也取決於模型的設定與服務部署方式。對代理人來說這很重要，因為工具結果、日誌和先前的步驟會讓輸入變得非常長；**容量**、**成本**與**資訊的有效運用**是不同的問題。

關鍵的架構對比是：

| | 完整 softmax 注意力 | 線性注意力 |
| --- | --- | --- |
| 較早的上下文 | 直接存取先前 token 的表示 | 透過壓縮的累積狀態存取 |
| 整個序列的注意力運算量 | 隨序列長度為 `O(n^2)` | 隨序列長度為 `O(n)` |
| 投影片比較中的生成時記憶體 | KV cache 隨上下文成長 | 狀態大小維持固定 |
| 主要的張力 | 上下文越長越昂貴 | 壓縮可能讓長距離的細節更難運用 |

<a id="why-these-foundations-matter-for-agents"></a>

### 為什麼這些基礎對代理人很重要

代理人位在 LLM 技術堆疊的上層附近，但它們的設計仍取決於底下的模型。[投影片第 91 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=91)把這些基礎連結到四項考量：

- **長上下文：** 代理人的歷史紀錄可能變得極長，使得上下文處理成為一個架構層面的問題。
- **推論效率：** 設計代理式（agentic）系統時，處理上下文與生成 token 的成本很重要。
- **模型選擇：** 了解架構有助於我們選擇適合應用的模型。
- **執行框架（harness）設計：** 依照所選模型的長處與弱點，建構周邊的工具、上下文管理與控制流程。

因此，第一、二部分給了我們選擇模型並圍繞它設計系統的基礎。

**學習檢核：** 一個會讀取很長工具結果歷史的代理人，為什麼可能同時在意模型的上下文視窗（context window）大小和它的注意力架構？

<a id="part-3-language-model-training-slides-92-118"></a>

## 第三部分：語言模型訓練（投影片第 92–118 頁）

<a id="how-does-a-model-learn-from-text"></a>

### 模型如何從文字中學習？

第一部分描述的是**生成**：模型預測下一個 token 的機率，再由解碼方法選出一個 token。在基本的語言模型**訓練**中，我們已經從訓練文字知道下一個 token 是什麼。我們把模型對這個實際 token 預測的機率和實際發生的情況比較，然後調整模型權重，讓預測更好。投影片用「The class was about how agents work...」當例子：在「The class was about」之後，實際的下一個 token 是「how」（[投影片第 93–100 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=93)）。

這個誤差量度稱為**損失**（loss）。對於一個正確的下一個 token，它的交叉熵損失是模型給該 token 的機率取負對數。機率高代表損失小；機率低代表損失大。訓練會在許多 token 位置與範例上把這個損失最小化。和生成不同，這個學習步驟用已知的文字當作目標；它不需要取樣出一段續寫來得知下一個 token 是什麼。

**計算說明：** [投影片第 99 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=99)顯示 `-log(0.0124) = 1.907`。這個數字用的是以 10 為底的對數。交叉熵通常以自然對數回報，此時 `-ln(0.0124)` 約為 `4.39`。結論相同：給實際的下一個 token 很低的機率，會招致較大的損失。

**實務延伸：** 接著看[訓練的手算演練](02b-inference-and-training-dry-run.md#3-training-where-do-those-probabilities-come-from)，了解位移後的目標與因果遮罩，再跟著在一個小型教學網路中手算兩輪損失、反向傳播與參數更新。

<a id="pretraining-learning-from-a-broad-data-mix"></a>

### 預訓練：從廣泛的資料組合中學習

**預訓練**（pretraining）把這個預測任務大規模地套用到廣泛的文字組合上（[投影片第 101–107 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=101)）。這一講強調原始素材不是直接倒進模型的。它的[資料處理流程（投影片第 102 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=102)會擷取文字、辨識語言、套用規則式與品質過濾，並移除重複內容，然後才產生訓練資料。[資料範例（投影片第 105 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=105)說明了來源可以有多麼多元。

**資料混合**（data mixing）要回答的是每個來源或領域要放多少（[投影片第 107 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=107)）。這個選擇有助於決定模型會看到哪些內容夠多次而學得起來。模型架構與訓練演算法很重要，但資料的組成與品質同樣是設計決策。

被問到預訓練是否會用完好的資料時，講者指出，現今的開放模型通常是用不超過大約 36 兆個 token 預訓練的，而每天都會生成數兆個 token，所以用合成方式生成全部預訓練資料已經是可行的（[課堂影片，51:14](https://youtu.be/Vr1NzH8bT44?t=3074)）。講者並不建議這樣做，因為網際網路的多樣性正是它的強項；講者也認為，我們最終有可能把網際網路能提供的東西用到飽和，轉而依賴 RL 之類的方法進一步推進模型（[課堂影片，51:31](https://youtu.be/Vr1NzH8bT44?t=3091)）。

<a id="midtraining-shifting-toward-target-domains"></a>

### 中期訓練：轉向目標領域

這一講用**中期訓練**（midtraining）指稱較後面的一個階段，在這個階段把訓練資料組合轉向程式碼或數學等目標領域（[投影片第 108–111 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=108)）。它仍然類似於繼續進行語言模型預訓練，但範例會更刻意地對準我們想要的能力。投影片主張，在以指令為主的後訓練之前，把目標領域的素材帶進這個階段會有幫助。可以把它想成改變*模型練習的內容*，還不是教它遵循聊天式的指令格式。

<a id="posttraining-shaping-useful-behavior"></a>

### 後訓練：塑造有用的行為

**後訓練**（posttraining）從廣泛的文字預測，轉向我們希望助理具備的行為（[投影片第 112–116 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=112)）：

| 方法 | 給初學者的說明 | 投影片強調的重點 |
| --- | --- | --- |
| [指令微調（PDF 第 113 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=113) | 用指令與有用回應配對的範例來訓練。 | 幫助模型回應請求，而不只是續寫任意文字。 |
| [從人類偏好中學習（PDF 第 114 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=114) | 請人比較不同的回應，再用這些判斷來改進模型。 | 範例流程從比較結果訓練一個獎勵（reward）模型，並用強化學習來最佳化策略。 |
| [可驗證獎勵的強化學習（PDF 第 116 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=116) | 獎勵能通過明確檢查的輸出。 | 單元測試、形式證明、完全比對與系統狀態都能提供檢查，特別是在程式碼或數學上。 |

回饋品質是一項限制，而不是附註。[人類回饋那張投影片（投影片第 115 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=115)指出了標註者不一致、偏好各不相同、會誘使模型諂媚或展現不當權威，以及資料取得上的倫理問題。可驗證的獎勵能避免部分模糊之處，但**驗證器**必須檢查我們真正在意的東西。通過一個薄弱的測試，並不等於解決了真正的任務。

講者用自己在個人化方面的研究說明第一個問題：一個人選了某個回應比較好，幾週後被問同一個問題，卻偏好另一個回應（[課堂影片，45:31](https://youtu.be/Vr1NzH8bT44?t=2731)）。關於資料取得，講者說位於極低收入地區的標註者以很低的報酬去看令人不安的資料，而且有些資料工作者的工作時數至今仍不理想（[課堂影片，46:25](https://youtu.be/Vr1NzH8bT44?t=2785)）。

被問到預訓練、中期訓練和後訓練有何不同時，講者稱之為「很看感覺的事」（"a very vibes thing"）：學習率的冷卻方式可能會改變，但主要改變的是資料分布（[課堂影片，51:54](https://youtu.be/Vr1NzH8bT44?t=3114)）。照別人向講者描述的說法，這些階段的差別在於你對資料的了解程度。在預訓練中，你其實不太知道裡面有什麼。在中期訓練中，你大概知道（例如，裡面有一些好的數學內容），也會看看樣本，但數量仍然重要。在後訓練中，你確切知道自己在用什麼訓練（[課堂影片，52:13](https://youtu.be/Vr1NzH8bT44?t=3133)）。

![三個訓練階段：預訓練使用廣泛、經過過濾與去重的文字組合；中期訓練把資料組合轉向程式碼或數學等目標領域；後訓練則以指令微調、人類偏好與可驗證獎勵來塑造行為。下方的長條顯示你對資料的了解程度，從「不太了解」到「確切了解」。](../resources/lecture-02/training-stages.svg)

*本導讀根據[投影片第 101–116 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=101)與上述講者的回答繪製。*

<a id="training-for-agent-tasks"></a>

### 為代理人任務而訓練

這一講以 [SWE-Smith（投影片第 117–118 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=117)作為這一節的結尾，這是一個從真實儲存庫與測試產生軟體工程任務實例的例子。[流程圖（投影片第 117 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=117)呈現了環境建立、任務生成與經過驗證的測試。對代理人訓練來說，範例與檢查需要反映與環境的互動，而不只是一個漂亮的最終答案。這是這一講舉的代理人專屬訓練例子；它並不表示每個代理人建構者都需要訓練模型。

[![SWE-smith 流程：從真實儲存庫，經過環境建立與任務生成，到經過驗證的任務實例](../resources/lecture-02/swe-smith-figure-2.png)](../resources/lecture-02/swe-smith-figure-2.png)

*圖 2 出自 John Yang 等人的 [SWE-smith](https://arxiv.org/abs/2504.21798)，也出現在[投影片第 117 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=117)。從論文裁切；[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。*

在回答一位學生的問題時，講者補充了兩點關於訓練的內容。第一是**長上下文延伸**：模型是以某個序列長度預訓練的，之後會延伸到用更長的文件訓練，因為位置嵌入必須針對長上下文訓練過（[課堂影片，49:25](https://youtu.be/Vr1NzH8bT44?t=2965)；可對照[上下文視窗與可用的記憶](#context-windows-are-not-the-same-as-usable-memory)）。第二是 **RL 環境**：現在有許多公司在製作像投影片第 117 頁那樣的環境，做法是僱人或從儲存庫產生高品質的合成資料，成果可用來評估模型或訓練模型；講者稱這是一門非常賺錢的生意（[課堂影片，49:50](https://youtu.be/Vr1NzH8bT44?t=2990)）。程式碼是目前為止最容易、也最常見的領域（[課堂影片，50:31](https://youtu.be/Vr1NzH8bT44?t=3031)）。

**學習檢核：** 把已知的下一個 token 當作訓練目標，和在生成時選擇下一個 token，有什麼不同？預訓練、中期訓練和後訓練分別如何改變模型學習所用的資料或回饋？

<a id="part-4-language-model-inference-slides-119-148"></a>

## 第四部分：語言模型推論（投影片第 119–148 頁）

<a id="what-happens-when-we-ask-a-model-to-respond"></a>

### 當我們要求模型回應時，會發生什麼事？

**推論**是指使用一個訓練好的模型來產生輸出；在這個請求中，模型的權重不會被更新。這一講把一個請求分成兩個階段（[投影片第 120–135 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=120)）：

| 階段 | 發生什麼事 | 使用者會注意到什麼 |
| --- | --- | --- |
| **Prefill** | 模型處理輸入的提示詞，並準備生成所需的資訊，包括存入 KV cache 的注意力鍵與值。提示詞的各個 token 位置可以一起處理。 | 很長的提示詞會拉長等待第一個輸出 token 的時間。 |
| **Decode** | 模型使用較早的 token 與快取，一個接一個地產生輸出 token。每個新 token 都取決於已經生成的 token。 | 回應開始後出現的速度。 |

[時間軸（投影片第 123 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=123)顯示提示詞在 prefill 中處理，接著是一連串的 decode 步驟。[KV cache 示意圖（投影片第 133 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=133)顯示儲存的鍵與值。[指標投影片（投影片第 135 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=135)列出了**首個 token 時間**（time to first token）與**每個輸出 token 時間**（time per output token）。它們衡量的是體驗中不同的部分：一個模型可能起步慢但串流快，也可能起步快但生成慢。

![Prefill 一起處理提示詞 token The、quick、brown、fox，並快取它們的鍵與值，產生第一個 token jumps。接著 decode 把每個新 token 送回去，每一步一個，產生 over 等等。在時間軸上，prefill 是一段連續區間，以首個 token 時間衡量；之後的 decode 步驟則以每個輸出 token 時間衡量。](../resources/lecture-02/prefill-and-decode.svg)

*根據[投影片第 123 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=123)的 prefill 與 decode 示意圖，以及[投影片第 135 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=135)的指標時間軸重繪。*

現在有三個相似的術語，各有不同的作用：**僅解碼器 Transformer** 是一種模型架構（第二部分）；**解碼方法**從機率中選出 token（第一部分）；**decode 階段**則是推論中逐一產生 token 的那一段。

<a id="why-the-two-phases-have-different-performance-limits"></a>

### 為什麼兩個階段有不同的效能瓶頸

[Roofline 投影片（第 122 和 134 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=122)比較了運算與在記憶體間搬移資料的成本。在這一講的簡化圖像中，prefill 通常能善用 GPU 的平行運算，可能是**受運算限制**（compute-bound）；一次一個 token 的 decode 則通常花相對較多時間搬移模型資料，可能是**受記憶體頻寬限制**（memory-bandwidth-bound）。兩者的平衡取決於模型、硬體、批次大小與請求的形態。這就是為什麼縮短提示詞和讓輸出 token 更便宜是相關但不同的最佳化。

[KV cache 示意圖（投影片第 133 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=133)把這一點與第二部分連結起來：保留較早的鍵與值，就不必為每個新 token 重新計算它們。快取節省了運算，但會隨著上下文成長而占用記憶體。

<a id="getting-tokens-out-faster-speculative-decoding"></a>

### 更快產出 token：推測式解碼

在**推測式解碼**（speculative decoding）中，一個較小或較快的*草稿模型*提出數個 token，*目標模型*再一起檢查它們（[投影片第 136–137 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=136)）。被接受的草稿 token 讓系統能以較少次的循序目標模型呼叫前進多個位置。如果提議常常被拒絕，起草與檢查的額外負擔可能會抵銷加速效果。這一講顯示接受率因領域而異；較可預測的續寫可能比較容易成功起草。搭配適當的接受程序，這是一種保留目標模型輸出分布的加速技術，而不是讓目標模型推理得更好的方法。

![草稿模型在 Once 之後一次一個 token 地提出 upon、a、time、there。目標模型在一次傳遞中檢查全部四個，接受 upon、a 和 time，拒絕 there。](../resources/lecture-02/speculative-decoding.svg)

*根據[投影片第 136 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=136)的示意圖重繪。*

<a id="spending-more-computation-on-an-answer"></a>

### 在一個答案上花更多運算

這一節剩下的部分談的是**推論時（測試時）擴展**（inference-time / test-time scaling）：在*一個請求的過程中*使用更多運算，而不改變模型的權重（[投影片第 138–148 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=138)）。這一講提出了幾種做法：

- **思維鏈與推理模型：** 在最終答案之前保留空間給中間推理（[投影片第 139–144 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=139)）。[投影片第 140 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=140)的夾克例子顯示，一條推理路徑修正了「漲價 25% 和打 25% 折會互相抵銷」的錯誤想法：`$80 * 1.25 * 0.75 = $75`。較高的推理強度設定可能會用掉更多 token 與時間；這是一個預算選擇，而不是正確性的保證。
- **重複取樣搭配驗證器：** 生成多個候選答案，再用單元測試或證明檢查器之類的檢查來選出有效的答案（[投影片第 145–146 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=145)）。這有兩道各自獨立的關卡：至少生成一個好的候選，然後可靠地把它辨識出來。
- **不靠外部驗證器的自我一致性：** 取樣數條推理路徑，彙整它們的最終答案（[投影片第 147–148 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=147)）。一致可能有幫助，但多條路徑可能犯同樣的錯；多數決並不是來自外部世界的獨立證據。

推理強度設定是怎麼訓練出來的？[投影片第 144 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=144)展示了兩種方案。對於 Inkling（Thinking Machines），講者解釋模型是用可驗證的獎勵訓練的，而它使用的 token 數量在低、中、高強度下會受到不同程度的懲罰，因此模型學會在設定為低時生成較少內容（[課堂影片，1:02:34](https://youtu.be/Vr1NzH8bT44?t=3754)）。對於 Kimi K3（Moonshot），投影片給出的獎勵是：答對得 1，答錯得 0，答錯且超出預算得 -1（[課堂影片，1:03:09](https://youtu.be/Vr1NzH8bT44?t=3789)）。講者的解讀是：會答對的模型可以稍微超出預算，但會答錯的模型最好不要超出（[課堂影片，1:03:26](https://youtu.be/Vr1NzH8bT44?t=3806)）。Kimi K3 接著訓練了九個教師模型，三個領域（一般任務、一般代理人與程式開發代理人）各有一個對應每種強度等級的模型，再把它們蒸餾到最後釋出的那一個學生模型中（[課堂影片，1:03:34](https://youtu.be/Vr1NzH8bT44?t=3814)）。

**實務延伸：自我一致性不是對推理路徑做注意力。** 這兩個概念都把多個訊號結合成一個輸出，因此容易讓人聯想在一起，但它們作用在不同的對象上，機制也不同。[自注意力](#what-attention-does)在每一次模型[前向傳遞](../concepts/forward-and-backward-pass.md)內運作，也就是在上圖迴圈中每一個下一個 token 步驟內：學習而來的查詢、鍵與值投影，把*token 位置*之間的相關性分數轉成權重，而該位置的新向量就是值向量的加權總和。在權重與輸入固定時它是確定性的，在每個區塊中都會重複，而且是模型的一部分。自我一致性則彙整多次完整取樣生成的最終答案：同一個模型被取樣數次，每個樣本都是由許多這類步驟組成的一整條推理路徑，只比較最終答案，通常用多數決。它是隨機的，不改變任何模型權重，並且是在解碼時施加的。它提供的是同一模型多個樣本之間的變異降低；如同上面的項目所說，這些路徑仍可能犯同樣的錯，所以一致並不是獨立的證據。注意力中的 softmax 把權重正規化，是為了讓較早 token 的資訊按比例混合，而不是為了計算候選答案的票數，所以注意力並沒有已經內建投票。對代理人來說，兩者處理的是不同的失效模式（failure mode）：注意力與[可用上下文](../concepts/attention-and-usable-context.md)決定相關證據是否能到達決策；自我一致性決定在上下文固定後，決策會有多大的變動。兩者都無法提供代理人原本沒有的觀察，這正是兩者與工具呼叫的區別。這段解讀是把這一講的兩個小節放在一起比較所得的詮釋，並不是投影片提出的主張。

對代理人來說，這些選擇同時影響**延遲**與**品質**。很長的工具結果歷史會提高 prefill 與快取成本；很長的回應或許多代理人步驟會讓 decode 時間成倍增加。額外的推理或重複嘗試可能有助於困難的決策，但每次呼叫都會增加時間與成本。這些是從這一講推得的設計含義，並不是宣稱某個設定適用於每一項代理人任務。

**學習檢核：** 如果代理人產生第一個 token 很慢，你會先調查哪個階段？如果它起步很快但生成很慢，你會調查哪個階段？為什麼取樣五個答案和讓一個答案生成得更快是不同的事？

<a id="part-5-llms-for-agents-slides-149-173"></a>

## 第五部分：用於代理人的 LLM（投影片第 149–173 頁）

<a id="structured-io-a-contract-between-components"></a>

### 結構化 I/O：元件之間的契約

代理人把模型連接到工具、資料與其他軟體。這些元件需要一份**共同的契約**來交換資訊（[投影片第 151–152 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=151)）。如果某個工具預期收到 `service_id` 和 `time_range`，那麼一句自由形式的句子，會比具有命名、型別化欄位的回應更難可靠地使用。結構讓輸出更容易被程式解析與驗證；但它本身並不會讓數值變得正確。

這一講展示了幾種縮小模型可產生內容範圍的方法：

| 做法 | 它限制什麼 | 投影片中的例子 |
| --- | --- | --- |
| **受限解碼**（constrained decoding） | 下一個可以輸出哪些 token，讓結果符合要求的格式或文法。 | SGLang 使用有限狀態機來引導結構化生成（[PDF 第 153–154 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=153)）。 |
| **型別化的輸入／輸出簽章** | 要求模型填寫的欄位名稱與型別。 | 一個 DSPy signature 要求 `name`、可選的 `email`，以及從指定選項中選出的 `intent`（[PDF 第 155–156 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=155)）。 |
| **分類** | 可以從定義好的集合中選出哪個標籤或行動。 | 分類器把輸入表示對應到標籤；「system one」例子為可調整的行動候選打分數（[PDF 第 157–158 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=157)）。 |

關於 System One 的例子，講者提醒，近來引發這類模型關注的那家公司對其方法守口如瓶，而投影片第 158 頁展示的公開例子不一定與該公司的做法相似（[課堂影片，1:08:28](https://youtu.be/Vr1NzH8bT44?t=4108)）。

這些是不同層級的控制。型別化的提示詞告訴模型要產生什麼形狀；受限解碼把生成本身限制在有效的形狀內；分類器則是在候選之中選擇，而不是寫出任意文字。[工具呼叫範例（投影片第 159 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=159)說明了當模型的輸出是在請求執行某個操作時，這一點為什麼重要。即使格式完美的工具呼叫，也可能選錯工具或填錯參數，所以周邊系統仍然需要驗證。

<a id="context-engineering-choosing-what-the-model-sees"></a>

### 上下文工程：選擇模型看到什麼

**上下文**（context）是隨請求送出的資訊。對代理人來說，這可能包括系統提示詞（system prompt）、訊息歷史、記憶、工具結果與附加檔案（[投影片第 160–162 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=160)）。上下文工程是一個持續進行的選擇：要納入*哪些*項目、*何時*納入，以及隨著任務進展*如何*讓它們保持可用。[投影片第 161 頁的示意圖](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=161)對比了單輪提示詞與由許多可能來源組合而成的代理人上下文。

為什麼不把所有東西都放進去？[上下文腐化（context rot）投影片（第 163–164 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=163)說明，較長的輸入可能讓模型更難找到並結合相關細節，即使這些細節都在宣稱的上下文視窗範圍內。講者舉的例子是 OOLONG，一個長上下文基準測試（benchmark），例如模型必須瀏覽許多新聞文章並計數，才能回答九月還是八月有比較多關於經濟的文章（[課堂影片，1:11:42](https://youtu.be/Vr1NzH8bT44?t=4302)）。在[投影片第 164 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=164)，講者指出 Gemini（gemini-2.5-pro）在短上下文、文件很少時得分接近 0.9，但隨著文件增加跌到大約 0.1，並得出結論：我們不想把所有東西都放進上下文（[課堂影片，1:12:20](https://youtu.be/Vr1NzH8bT44?t=4340)）。更多素材也會花費時間與 token。這一講提供了幾種實際的管理方式（[投影片第 165–171 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=165)）：

- **避免臃腫：** 只給模型這項任務所需的工具與指示；檢索（retrieval）相關的檔案或記憶，而不是全部載入（[投影片第 166–167 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=166)）。在投影片第 166 頁的執行框架比較中（第 5 講在[執行框架可能改變結果](05-frameworks-and-orchestration.md#the-harness-can-change-the-result)中討論過），只有 read、write、edit 和 bash 的 Pi，除了 Claude Fable 5 以外，在圖中每個模型上都有最高或並列最高的成功率；講者把這當作證據，說明一個聚焦的上下文可能就是你所需要的全部（[課堂影片，1:12:55](https://youtu.be/Vr1NzH8bT44?t=4375)）。
- **依序加入上下文：** 盡可能保持前綴不變，讓服務系統可以重複使用快取的運算。在投影片的例子中，在先前已快取的 token 前面插入文字，會改變它們的位置並讓快取失效（[投影片第 168–169 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=168)）。這是效能上的考量，不是省略任務所需資訊的理由。
- **評估這個選擇：** 測試上下文的改動是否真的改善了任務結果，而不是假設較長或較短的提示詞比較好（[投影片第 170 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=170)）。
- **謹慎壓縮：** 當歷史變得太長時，決定哪些內容必須保留在較小的上下文中。保留太多會導致很快又要再壓縮一次；丟掉關鍵的需求則可能改變代理人的行為（[投影片第 171 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=171)）。講者補充了第 1 講提過的例子：壓縮丟掉了「刪除電子郵件前要先確認」的指示，結果代理人就把郵件刪了（[課堂影片，1:15:32](https://youtu.be/Vr1NzH8bT44?t=4532)；見[第 1 講的說明](01-introduction-to-agentic-systems.md#agent-memory)）。

![上：在 The class was about 之後附加一個 token，位置 1 到 4 不變，所以它們快取的鍵與值會被重複使用，只需計算新的 token。下：在開頭插入 Actually，會讓之後的每個 token 移到新位置，所以全部都必須重新計算。](../resources/lecture-02/kv-cache-append-vs-insert.svg)

*根據[投影片第 168–169 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=168)的「依序加入」（"Add sequentially"）示意圖重繪。*

這一講也介紹了**遞迴語言模型**（recursive language models），作為處理非常大量素材的另一種方式：把素材保存在外部環境中，檢視其中的部分，並把子問題委派出去，而不是把所有東西放進單一次模型呼叫（[投影片第 172–173 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=172)）。展示的結果是單一個基準測試的例子，並不保證遞迴對每項任務都是最好的。

**學習檢核：** 受限解碼和型別化簽章有什麼不同？為什麼格式正確的工具呼叫仍然可能是錯的？如果代理人在歷史變得太長時就壓縮它，可能會出什麼問題？你要怎麼知道壓縮是否有幫助？

<a id="connection-to-the-alert-investigation-agent"></a>

<a id="practice-connections"></a>

## 實務連結

**實務延伸：** 這些案例把這一講的上下文選擇連結到特定系統，但並不構成一套通用的提示詞配方。

| 課程概念 | 案例與證據 | 帶回你自己系統的問題 |
| --- | --- | --- |
| 檢查模型實際收到的輸入。 | [繼承的 CLI 設定](../field-notes/cli-calls-inherit-user-config.md)：一個私人開發環境在應用程式本身的提示詞日誌之外，加入了個人設定。 | 你會到哪裡找由主機加入的上下文？在移除它之前，你會量測什麼？ |
| 選擇有用的上下文，而不是全部載入。 | [OpenWrt 目錄選擇](../field-notes/openwrt-directory-selection.md)：親身使用讀取／略過指示的經驗，沒有對照比較。 | 一份固定的略過清單，是否可能排除了處理另一類問題所需的證據？ |

接著閱讀[上下文與記憶](../STUDY_GUIDE.md#context-and-memory)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture02.pdf
