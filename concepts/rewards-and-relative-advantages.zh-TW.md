<!-- translated-from: concepts/rewards-and-relative-advantages.md @ 33f568c41ec5931d059f07779edb2fad385704f2 -->
<a id="rewards-and-relative-advantages"></a>

# 獎勵與相對優勢

**課程來源：** [第 9 講：強化學習](../lectures/09-optimization.md#reinforcement-learning-learn-from-the-students-attempts) | [PDF 第 80-95 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=80)

**延伸課程來源：** [第 12 講：DAPO 與難度選擇](../lectures/12-data-selection-and-quality.md#dapo-why-equal-rewards-give-no-within-group-learning-signal) | [PDF 第 25-31 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=25)

<a id="the-question"></a>

## 問題

學生模型一次嘗試的分數，如何變成訓練權重的訊號？GRPO 又為什麼要比較一組嘗試？

<a id="reward-and-advantage-answer-different-questions"></a>

## 獎勵與優勢回答的是不同的問題

在強化學習（RL）中，學生模型產生一次嘗試，並因其結果獲得一個**獎勵（reward）**。訓練會調整它的策略（policy），以提高期望獎勵（[PDF 第 81-82 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=81)）。當結果可驗證時，獎勵可能來自一個學習而得的模型，或一個程式化的檢查器。

**優勢（advantage）** 表達的是相對於某個基準線（baseline）的表現：這次取樣到的行為比預期好還是差？獎勵是分數；優勢則有助於決定策略更新的方向。兩者都無法保證檢查器確實涵蓋了預期的任務。

<a id="ppo-use-a-learned-value-baseline"></a>

## PPO：使用學習而得的價值基準線

圖示中的 PPO 設定使用一個策略、一個凍結的參考模型、一個凍結的獎勵模型，以及一個受訓練的價值模型（[PDF 第 83-87 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=83)）。價值模型估計在中間前綴處的期望未來回報。獎勵和價值估計會輸入廣義優勢估計（generalized advantage estimation）。

課程強調這些角色和 token 層級的計算帶來了記憶體與運算上的負擔。它所說的四個模型，是對所展示之設定的描述，不是普遍的實作要求。

<a id="grpo-derive-the-baseline-from-a-group"></a>

## GRPO：從一組結果推導出基準線

GRPO 針對同一個任務取樣（sampling）多個回應、為它們評分，並在不需要另外訓練價值模型的情況下計算相對優勢（[PDF 第 88-92 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=88)）。所展示的序列層級公式如下：

```text
advantage = (response reward - group mean reward) / group standard deviation
```

**實務延伸：一個示意的組。** 獎勵 `0, 0, 1, 1` 的平均值為 0.5。獎勵較高的回應得到正的優勢；獎勵較低的回應得到負的優勢。相同的獎勵無法提供組內的對比，而標準差為零時需要做數值上的處理。這是相對的比較，不是一個新的、獨立的正確性測試。

移除價值模型省下了那部分負擔。但取樣和評估多次嘗試仍然要耗費資源。在所展示的版本中，回應層級的優勢會套用到該回應的所有 token 位置上；token 機率仍然會進入更新。

<a id="two-anchors-for-controlled-updates"></a>

## 控制更新的兩個錨點

[PDF 第 93 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=93)上的目標函數區分了：

- **舊策略（old policy）：** 取樣出這些回應的策略。機率比值和截斷（clipping）會限制相對於它的更新幅度。
- **參考策略（reference policy）：** KL 懲罰項所使用的比較分布，用來抑制過度的偏移。

序列層級的獎勵並不會免除 token 層級的機率計算。課程中的 PPO/GRPO 圖引用自 [DeepSeekMath](https://arxiv.org/abs/2402.03300)；它後面的基準測試比較是針對所展示的模型和任務，而不是每一種 RL 應用。

<a id="the-reward-defines-the-measured-target"></a>

## 獎勵定義了被量測的目標

**實務延伸：** 一個只依據不完整測試的程式開發獎勵，可能會偏好漏掉回歸問題的修改。一個只依據有效參數的調查獎勵，可能會漏掉缺乏依據的建議。在把檢查器的分數當作學習目標之前，先評估檢查器和重要的失敗案例。見[評估工具使用](evaluating-tool-use.md)、[結構化輸出與驗證](structured-output-and-validation.md)，以及 [LM 程式與最佳化](lm-programs-and-optimization.md)。

<a id="a-better-relative-score-can-still-favor-a-shortcut"></a>

## 較好的相對分數仍可能偏好捷徑

[第 11 講的獎勵駭客例子](../lectures/11-what-data-do-agents-need.md#reward-hacking-finding-a-shortcut-to-the-score)展示了透過洩漏的修正或操控執行過程，而不是預期的修復，來取得有利分數的方式（[PDF 第 60-64 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=60)）。相對優勢是拿嘗試與所選定的訊號做比較；它們不會獨立驗證那個訊號。因此，即使優勢計算完全依設計運作，一個被鑽了漏洞的檢查器仍可能偏好錯誤的行為。

關於改善任務與改善其被量測之代理指標的區別，包括為什麼針對監測器最佳化可能讓失敗更難被偵測，見[獎勵駭客（reward hacking）與代理目標](reward-hacking-and-proxy-objectives.md)。

<a id="relative-advantages-make-task-selection-policy-dependent"></a>

## 相對優勢讓任務選擇取決於策略

第 12 講的 DAPO 例子把獎勵的變異與批次的建構連結起來。全部成功和全部失敗的組無法提供組內的獎勵對比，所以動態取樣會丟棄這些組，並持續取樣，直到有足夠多具資訊量的組為止（[PDF 第 25-27 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=25)）。這涉及的是所示範之組相對方法中由獎勵驅動的更新，而不是每一種可能的 RL 損失函數。

LEGO-RL 同樣會篩選出模型有時能解決的任務。隨著策略改善，獎勵的分布會改變，同一個任務池可能產生更多零變異的組（[PDF 第 28-31 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=28)）。一個數學上正確的優勢計算，無法找回取樣獎勵中本來就不存在的對比。關於取樣成本，以及何時更新練習內容，見[任務難度與自適應課程](task-difficulty-and-adaptive-curricula.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

如果 GRPO 組中每個回應都得到相同的獎勵，缺少了什麼有用的對比？如果獎勵忽略了一項安全需求，一個正的相對優勢能否證明該需求已被滿足？
