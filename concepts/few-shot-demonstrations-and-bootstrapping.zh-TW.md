<!-- translated-from: concepts/few-shot-demonstrations-and-bootstrapping.md @ 2d0c1657481af6b4eb27e50e0767f66700577113 -->
<a id="few-shot-demonstrations-and-bootstrapping"></a>

# 少樣本示範與自舉

**課程來源：** [第 9 講：上下文最佳化](../lectures/09-optimization.md#part-2-context-optimization-pdf-pages-12-69) | [PDF 第 13-22 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=13)與[第 27-34 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=27)

<a id="the-question"></a>

## 問題

我們要如何為模型挑選有用的完整解題範例？當資料集只有最終答案時，這些範例又可以從哪裡來？

<a id="demonstrations-are-context-not-weight-updates"></a>

## 示範是上下文，不是權重更新

一個 **shot** 是提示詞中一個完成的範例。輸入與答案的配對可以展示任務與回應格式；完整解題範例還可能包含生成的推理。要回答的新問題本身並不是另一個示範。少樣本提示（few-shot prompting）在生成時使用這些範例，而不改變目標模型的權重（[PDF 第 14 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=14)）。

範例的選擇與排序都是設計選擇。同一組示範換個順序，可能產生不同的預測。課堂上的排序研究使用一個探測集（probing set）比較候選順序，而不是假設所有排列都一樣有效（[PDF 第 15-18 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=15)）。

這項研究區分了**全域熵**（global entropy），也就是預測標籤在各個探測輸入間的分布，以及**局部熵**（local entropy），也就是單一輸入在各標籤之間的不確定性，再對整個集合取平均。它用來選擇排序的訊號並不把探測標籤當作正確答案。這些基於預測的訊號並不等於準確率本身：有信心的答案可能是錯的，而多樣的預測也不一定正確。範例請見[課堂逐步解說](../lectures/09-optimization.md#global-versus-local-entropy-without-the-formulas)。

<a id="bootstrap-candidate-worked-examples"></a>

## 自舉候選的解題範例

DSPy/MIPROv2 的模式會生成推理與輸出，再用任務指標篩選這些嘗試（[PDF 第 21-22 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=21)、[第 27-34 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=27)）：

1. 把一個輸入送進 [LM 程式](lm-programs-and-optimization.md)執行。
2. 依照任務的要求為生成的輸出評分。
3. 把被接受的輸入、推理依據與答案保留為候選示範。
4. 搜尋示範的組合，並評估產生出的程式。

例如，Iris 的逐步解說保留了一筆紀錄，其中包含花的測量值、一段生成的推理依據，以及一個物種答案。原始標籤有助於評估這次嘗試；生成的推理依據則提供了只有標籤的資料集所缺少的解題說明。

被接受只能確立指標所檢查的部分。正確的物種答案並不能驗證其推理依據中的每一句陳述。也要區分在提示詞中被讀取的示範，以及用來為設定好的程式評分的評估輸入。

<a id="what-happens-to-a-retained-trace"></a>

## 被保留的軌跡會怎樣？

一條成功的軌跡可以成為提示詞上下文，也可以成為訓練資料。DSPy 只用於上下文的做法會讓模型權重保持固定。[PDF 第 20 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=20)介紹的 STaR 則也會把收集到的範例用於微調。關於這個區別，請見[蒸餾與同策略學習](distillation-and-on-policy-learning.md)；關於在示範之外一併搜尋指令，請見[反思式提示詞最佳化](reflective-prompt-optimization.md)。

**實務延伸：** 保留獨立的評估案例，而不是把每個案例都拿來生成或挑選示範。在反覆用於挑選的案例上表現更好，並不能確立泛化能力。

<a id="check-your-understanding"></a>

## 檢查你的理解

一段生成的解釋透過一個錯誤的中間主張，得到了正確的最終答案。只看答案的指標會保留它嗎？如果這條被保留的軌跡是插入提示詞，相對於用於 SFT，會有什麼不同？
