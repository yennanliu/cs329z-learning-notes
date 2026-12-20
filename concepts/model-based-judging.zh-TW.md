<!-- translated-from: concepts/model-based-judging.md @ e4d225c5540909507f7d2ea5a7b95399d6e79bfb -->
<a id="model-based-judging"></a>

# 以模型進行評判

**課程來源：** [第 15 講：以 LM 擔任評審](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#part-3-lm-as-a-judge-pdf-pages-24-68) | [PDF 第 24–68 頁](https://web.stanford.edu/class/cs329z/slides/lecture15.pdf#page=24)

<a id="the-question"></a>

## 問題

模型要如何評估答案、偏好或代理人（agent）的行動？它給出的分數又代表什麼？

<a id="specify-the-judgment-before-choosing-a-model"></a>

## 先定義評判內容，再選擇模型

模型評審（judge）接收評判標準與證據，然後產出一份評估。**評分準則（rubric）** 說明評判標準，以及各個評分如何對應這些標準。模型能產生流暢的回饋，並不代表它的評估是正確的。

| 形式 | 問題 | 重要限制 |
| --- | --- | --- |
| 逐點式（pointwise） | 單一回應符合評分準則的程度如何？ | 數字評分不會自動等同於正確的機率。 |
| 成對比較（pairwise） | 兩個回應中哪一個比較好，還是兩者相當？ | 比較好的候選回應仍可能沒有完成任務。 |
| 參考答案引導（reference-guided） | 候選回應與提供的參考答案相比如何？ | 參考答案可能不完整或不適用；這種形式可以搭配逐點式或成對比較評分使用。 |
| 斷言式（assertion-based） | 輸出是否滿足某個指定的陳述？ | 評審需要能支持該陳述的證據。 |

一個評估回應措辭的模型，除非取得相關的狀態證據，否則並沒有在檢查資料庫狀態。先從[評分器設計與證據](grader-design-and-evidence.md)開始，決定評審應該檢視什麼。

<a id="different-scoring-mechanisms-are-not-interchangeable"></a>

## 不同的評分機制不能互相替代

課程用 G-Eval 和 GPTScore 來區分兩種機制：

- **以評分為基礎的計分：** G-Eval 先產生評估步驟，再要求給出評分，並利用評分 token 的機率來修正分數。這個分布是針對評分，而不是針對任務是否真的成功。
- **以候選文字似然度為基礎的計分：** GPTScore 評估的是：在一段描述任務與期望品質的指示下，候選文字出現的機率有多高。它不只是產生一個評分 token。

[課堂逐步解說](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#phase-1-nlp-metrics-pdf-pages-26-35)對這兩者都有說明。模型給出有利的機率，仍然只是一個代理指標，必須拿來對照我們原本想衡量的品質加以驗證。

<a id="prompting-a-judge-and-training-a-judge-are-different"></a>

## 用提示詞驅動評審與訓練評審是兩回事

有些系統是用評分準則對通用模型下提示詞（prompt）。另一些系統則是用評判範例或人類偏好來訓練評估模型。**獎勵模型（reward model）** 預測一個用來近似偏好的分數；它不一定需要產生評語。

分數可以扮演兩種角色：

- **評估：** 比較或回報行為。
- **最佳化：** 提供回饋或獎勵，藉此改變策略或可重複使用的系統。

訓練獎勵模型與用它的分數來最佳化策略，是兩個獨立的步驟。Prometheus 說明了專門化、以評分準則為基礎的評估模型訓練；InstructGPT 則說明了示範資料、獎勵模型訓練與策略最佳化。詳細的研究內容請見[第 15 講的偏好章節](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#phase-2-human-preferences-pdf-pages-36-53)。訓練訊號請見[獎勵與相對優勢](rewards-and-relative-advantages.md)，其限制請見[獎勵駭客](reward-hacking-and-proxy-objectives.md)。

<a id="an-agent-judge-can-gather-evidence"></a>

## 代理人評審可以自行蒐集證據

以截圖為基礎的評審會評估已記錄下來的觀察。Agent-as-a-Judge 則加入了工具，用於尋找檔案、搜尋，以及檢視工作區或軌跡（trajectory）。這改變的是蒐集證據的過程，而不是驗證最終判決的必要性。

**實務延伸：** 一個只看得到最終訊息的報告評估器，只能評判那則訊息。讀取已存檔的報告，才能做產出物檢查；能存取報告的來源資料，才能與底層紀錄比對。即使如此，漏看檔案或解讀錯誤仍可能導致錯誤的判決。能使用工具本身並不代表已完成完整的驗證。

<a id="read-the-result-with-its-validation-method"></a>

## 搭配驗證方法來解讀結果

Spearman 相關係數衡量排名上的關聯；Pearson 相關係數衡量分數之間的線性關聯；判決一致率則計算標籤相符的次數。這些指標都不能等同於代理人的任務成功，也不能證明每一次評判都是正確的。請見[評審偏差與驗證](judge-biases-and-validation.md)以及[評估的不確定性與成本](evaluation-uncertainty-and-cost.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

G-Eval 評分 token 上的機率，與 GPTScore 的候選文字似然度有何不同？當評審能夠檢視檔案時，什麼改變了？即使它回傳了詳細的理由，又有什麼仍然沒有被驗證？
