<!-- translated-from: concepts/judge-biases-and-validation.md @ 124151e8c1124720d30899df9da7e65c7487c7f6 -->
<a id="judge-biases-and-validation"></a>

# 評審偏差與驗證

**課程來源：** [第 15 講：偏差與驗證判斷](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#part-4-biases-and-validating-judgment-pdf-pages-69-82) | [PDF 第 69–82 頁](https://web.stanford.edu/class/cs329z/slides/lecture15.pdf#page=69)

<a id="the-question"></a>

## 問題

我們怎麼知道一個模型評估者量測的是預期的品質，而不是呈現順序、冗長程度或風格？

<a id="separate-variation-from-systematic-bias"></a>

## 把變異和系統性偏差分開

重複呼叫可能產生不同的判定：這是評估的變異性。對某個不相關屬性的系統性偏好，則是偏差。平均更多次的呼叫，可以讓一個有偏差的評審之偏好估計更穩定，卻不會修正那個偏差。

| 影響因素 | 診斷問題 |
| --- | --- |
| 位置 | 改變內容不變之答案的順序，會不會改變哪個答案勝出？ |
| 長度 | 被獎勵的是有用的額外資訊，還是只是更多的字？ |
| 自我偏好 | 評審是否在評分準則要求之外，偏好它自己的輸出或風格？ |

較長的答案或評審自己的輸出，可能真的比較好。光是有差異並不能證明有偏差；要檢查任務標準是否能合理說明這個差異。

<a id="balance-positions-and-inspect-conflicting-verdicts"></a>

## 平衡位置，並檢視互相衝突的判定

課程中討論的位置偏差研究，以不同的順序評估相同的回應。在交換順序時要追蹤回應的身分：兩次都選「Assistant 1」，可能代表選了不同的內容。

它的校準框架結合了：在評分前先提出評估證據、跨不同呈現順序加以彙總，以及針對透過不一致所找出的困難案例，由人工協助。順序一致性很有用，但並不能證明正確性。評審可能一貫地誤解評分準則，而解釋也可能為一個錯誤的判定找理由。

[課堂筆記](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#position-bias-swap-the-answers-without-changing-their-content)指出了投影片第 72–74 頁上重複出現的 DevAI 文字，並改為依循相關的圖表與所引用的論文。

<a id="control-a-known-influence-without-changing-the-answers"></a>

## 在不改變答案的情況下，控制一個已知的影響因素

長度控制的 AlpacaEval（Length-controlled AlpacaEval）擬合一個迴歸，從系統、指示和回應長度差異等因素預測偏好。接著它在長度差異設為零的情況下進行預測，以估計等長情況下的偏好。

這是在一個擬合模型之下調整所報告的估計值。它不需要截斷或改寫回應。對冗長的敏感度降低，並不代表所有偏差都消失了，也不是說較短的回應永遠比較好。[課程的長度控制一節](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#length-controlled-alpacaeval-adjust-the-preference-estimate)把報告的系統排名相關性與逐一答案的準確度區分開來。

<a id="learn-criteria-and-weights-from-human-feedback"></a>

## 從人類回饋中學習標準與權重

AutoMetrics 把產生出來的評審標準，和從既有指標庫中檢索到的候選指標結合起來，再根據人類標註擬合它們的組合。它的目的是逼近某個任務可取得的人類訊號，而不是假設一套通用的評分準則已經捕捉到它。

課程報告了在小型人類標註集上的進步；[附有來源限定的逐步說明](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#autometrics-learn-an-evaluator-from-a-small-human-labeled-set)解釋了報告中 33.4% 的相關性提升是一個「最高可達」（"up to"）的結果。學習得到的組合，仍然受限於標註的涵蓋範圍、人類之間的不一致，以及對新案例的推廣能力。

<a id="practical-extension-reserve-evidence-for-validation"></a>

## 實務延伸：保留證據用於驗證

以下是工程上的綜合整理，不是課程報告的另一項實驗：

1. 定義適合該任務的評分準則、證據輸入與參考評分者。
2. 記錄人與人之間的不一致，而不是假設某一個標註是一致公認的真相。
3. 使用開發用的標註來修改提示詞、選擇指標或擬合權重。
4. 在保留的標註上評估得到的評估者；在同一批範例上擬合又驗證，會誇大推廣能力的證據。
5. 檢視偽陽性、偽陰性、順序效應與重要的任務切片，而不只是看彙總的相關性。
6. 為不確定或無法取得的判斷設定升級處理政策，並在評估者的模型、評分準則或任務分布改變時重新檢查它。

關於把最佳化與評估分開，請見[可重現且誠實的評估](reproducible-and-honest-evaluation.md)。[評分器設計](grader-design-and-evidence.md)解釋了為什麼缺少的判定不應該默默變成核准。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個評審總是選第一個答案。重複同樣的順序量測的是什麼？交換回應的順序又會揭露什麼？為什麼在用來擬合指標權重的標註上取得一致，提供的證據會比在保留案例上取得一致來得弱？
