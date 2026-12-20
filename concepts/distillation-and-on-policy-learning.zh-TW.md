<!-- translated-from: concepts/distillation-and-on-policy-learning.md @ c227a1a38d2e66eb42bcac77ec2868ce65e40685 -->
<a id="distillation-and-on-policy-learning"></a>

# 蒸餾與同策略學習

**課程來源：** [第 9 講：權重最佳化](../lectures/09-optimization.md#part-3-weight-optimization-pdf-pages-70-104) | [PDF 第 74-79 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=74)與[第 96-104 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=96)

<a id="the-question"></a>

## 問題

模仿教師示範的解法，與在學生自己的嘗試上接受教師指導，兩者有何不同？

<a id="sft-and-distillation-overlap"></a>

## SFT 與蒸餾有所重疊

**監督式微調**（supervised fine-tuning，SFT）以示範中的參考 token 或行動進行訓練。**蒸餾**（distillation）把行為從教師模型轉移到學生模型。因此，用教師生成的解法做 SFT，是一種序列層級的蒸餾。SFT 也可以使用人類撰寫的範例，所以模型對模型的蒸餾並不是所有 SFT 固有的特徵。

OpenThoughts-Agent 與 FireAct 示範了如何收集並篩選教師軌跡，用於學生的微調（[PDF 第 74-79 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=74)）。它們的範例可以包含推理與工具使用序列。如果改把同樣的紀錄當作少樣本提示範例，就不會更新權重；請見[示範與自舉](few-shot-demonstrations-and-bootstrapping.md)。

<a id="whose-trajectory-produces-the-training-context"></a>

## 是誰的軌跡產生了訓練上下文？

**策略**（policy）根據上下文選擇下一個 token 或行動。**同策略**（on-policy）學習從學生目前的策略中取樣嘗試。**離策略**（off-policy）的示範訓練則使用來自其他來源（例如教師）的軌跡，而不是目前的學生。

| 課堂中展示的設定 | 軌跡來源 | 回饋 |
| --- | --- | --- |
| **教師生成的 SFT** | 收集到的教師解法。 | 要模仿的參考 token。 |
| **RL** | 學生的嘗試。 | 任務獎勵；請見[獎勵與相對優勢](rewards-and-relative-advantages.md)。 |
| **同策略蒸餾** | 學生的嘗試。 | 在學生生成的前綴上，教師給出的 token 機率。 |

**前綴**（prefix）是某個 token 之前已生成的歷史。在同策略蒸餾中，教師以學生的歷史為條件來評估 token，其中包括教師在自己的解法中可能不會犯的錯誤（[PDF 第 97-100 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=97)）。這在學生實際到達的狀態上提供指導。

課堂展示的損失函數，在學生取樣的回應上，以從學生到教師的 KL 散度比較學生與教師的機率。它更新的是學生的權重。純文字的教師評語，與這個設定所使用的 token 機率是不同的訊號。

<a id="why-the-distinction-matters"></a>

## 為什麼這個區別很重要

**實務延伸：一個學習上的類比。** 教師生成的 SFT 就像研讀專家寫好的解答；同策略蒸餾則像專家針對你自己的嘗試給予指導。兩者都轉移知識，但在這個比較中，只有後者以學生目前的嘗試作為軌跡來源。

課堂上的算術例子，把 RL 的單一最終獎勵，與教師在許多 token 位置上的指導做對比（[PDF 第 98-99 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=98)）。密集的指導可以區分局部的決策，但教師的機率並不是事實正確性的獨立證明。課堂上報告的效率比較只適用於其實驗，並不是普遍的排名。

[課堂引用的說明文章](https://thinkingmachines.ai/blog/on-policy-distillation/)進一步闡述了這個機制。關於訓練階段的背景，請見[訓練階段](training-stages.md)；關於如何選擇方法，請見 [LM 程式與最佳化](lm-programs-and-optimization.md)。

<a id="teacher-performance-and-teaching-value-are-different"></a>

## 教師的表現與教學價值是兩回事

[第 11 講中的教師消融實驗](../lectures/11-what-data-do-agents-need.md#training-trends-specialization-collapse-and-teacher-choice)比較了以不同教師軌跡訓練出的學生（[PDF 第 74 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=74)）。在那個設定中，GPT-5.3-Codex 的示範所產生的學生結果比 GLM-4.7 的示範差，儘管前者的解題表現更強。這張表測量的是下游學生的行為，而不只是教師的準確率。

因此，選擇教師需要測量學生從其示範中學到了什麼。報告中的排序並不能確立有一個普遍最好的教師，也不能確立差異的原因。要把這一點與同策略／離策略的區別分開：教師的選擇與訓練前綴的來源，回答的是不同的問題。關於範例與標註如何產生，請見[合成示範與資料來源](synthetic-demonstrations-and-data-provenance.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

一位教師在學生訓練開始前生成了 10,000 個解法。只因為這是蒸餾，用這些解法做 SFT 就會變成同策略嗎？如果改由教師在目前學生生成的前綴上為 token 評分，會有什麼改變？
