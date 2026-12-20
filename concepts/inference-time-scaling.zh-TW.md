<!-- translated-from: concepts/inference-time-scaling.md @ 0b1918a146aa4294f6a226bf619b1aeb8b8f60d9 -->
<a id="inference-time-scaling"></a>

# 推論時擴展

**課程來源：** [第 2 講：語言模型推論](../lectures/02-llms-for-builders.md#part-4-language-model-inference-slides-119-148) | [PDF 第 138-148 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=138)

<a id="the-question"></a>

## 問題

什麼時候值得為單一答案花更多計算？

<a id="ways-to-spend-the-budget"></a>

## 運用預算的幾種方式

**推論時擴展（inference-time scaling）** 是在回應請求時使用額外的計算，而不更新模型權重。課堂提出三個相關的選擇：

- **更多中間推理：** 推理模型可以在回答前花更多 token 來處理問題。[夾克範例（PDF 第 140 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=140)說明了檢查每個百分比的基準如何避免一個看似合理的錯誤。更多推理時間是發現錯誤的機會，而不是保證。
- **更多候選答案加上驗證器（verifier）：** 產生多次嘗試，再測試它們。只有在好的候選答案出現，*而且*驗證器能辨識出它時，這才有幫助。單元測試對程式碼可能很有用；但薄弱的測試仍可能接受錯誤的解法（[PDF 第 145-146 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=145)）。
- **自我一致性（self-consistency）：** 在沒有外部驗證器的情況下，取樣多條推理路徑並彙總它們的最終答案。一致是一種訊號，但這些路徑可能犯同一個錯誤（[PDF 第 147-148 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=147)）。

這不同於**推測解碼（speculative decoding）**（[PDF 第 136-137 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=136)），後者透過起草並檢查 token，目標是更快產生目標模型的輸出。一類技術花更多工夫來改進答案；另一類則試圖減少產生答案所需的時間。

對於基準測試評估，[第 13 講](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#evaluation-protocol-how-the-system-is-allowed-to-attempt-the-task)指出，評估規範必須說明每個任務有幾次嘗試、每次執行是否由回合、時間或計算量的上限來結束、套用哪些模型設定（例如推理強度），以及如何彙總各次嘗試（[PDF 第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=37)）。由於即使是同一個模型，這些設定也可能改變系統的成績，課堂要求評估者比照基準測試的預算、模型設定與每個任務的嘗試次數，或說明偏離的方式與原因（[PDF 第 65 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=65)）。在它的[透明度範例](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#transparent-show-uncertainty-and-resource-use)中，一個模型的 70% 表面上勝過另一個模型的 67%，但這三個百分點的差距落在誤差範圍內，而且分數較高的模型每個任務的成本約為三倍（[PDF 第 67 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=67)）；請見[評估的不確定性與成本](evaluation-uncertainty-and-cost.md)。

<a id="preparation-before-the-request"></a>

## 在請求之前先準備

第 7 講補充了[睡眠時間計算（sleep-time compute）](../lectures/07-agent-memory-architectures.md#sleep-time-compute-prepare-context-before-a-question-arrives)：在之後的問題到來之前先處理可用的上下文，然後在回答時重複使用這份準備好的上下文（[PDF 第 58-60 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=58)）。這改變了計算發生的時間點，而不需要更新權重。

投影片上的圖表衡量的是每個問題在測試時的平均 token 數，並不包含所有先前的準備工作。**實務延伸：** 總成本的比較應包含準備、儲存與維護、檢索，以及在重複使用該上下文的所有問題上逐次回答的成本。前期工作在被重複使用時可能值得，但單憑回答變快，並不能證明總成本較低。來源資訊改變時也可能需要重新準備；請見[記憶更新與遺忘](memory-updates-and-forgetting.md)。

<a id="why-it-matters-for-agents"></a>

## 為什麼這對代理人很重要

代理人可能會反覆呼叫模型。在每一步都使用額外推理或多次嘗試，可能讓延遲與成本成倍增加；而在關鍵決策上多花一些則可能值得。這個選擇應該依據任務的錯誤成本與可用驗證器的品質，再用具代表性的案例來測試。關於在執行前檢查行動提案這個獨立的問題，請見[結構化輸出與驗證](structured-output-and-validation.md)。

<a id="more-agents-and-correlated-answers"></a>

## 更多代理人與相關聯的答案

[第 8 講](../lectures/08-multi-agent-systems.md#when-should-we-use-one-agent-or-several)補充了團隊層級的成本：溝通、重複的上下文與整合，可能抵銷平行作業的好處（[PDF 第 11-15 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=11)）。它的[從眾範例](../lectures/08-multi-agent-systems.md#reading-slide-78-three-illustrations-of-limited-diversity)說明了為什麼不同的代理人或模型名稱，並不保證會產生真正不同的提案。

**實務延伸：** 重複取樣與多代理人協作是不同的設計，但兩者都需要一個理由，說明為什麼額外的計算應該能改善結果。好幾個一致的答案可能共用同一個沒有根據的假設。拿整個系統和單一代理人的基準線比較，檢視一致背後的證據，並把溝通與驗證成本算進去。請見[多代理人編排](multi-agent-orchestration.md)與[多代理人協調失敗](multi-agent-coordination-failures.md)。

<a id="connection-to-practice"></a>

## 與實務的連結

有兩篇實務筆記把本頁關於驗證器品質的論點應用到程式開發代理人上：

- [驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md#layer-3-authority--who-is-allowed-to-say-done)把兩條流水線規則對應到本頁：「只有在驗證器能分辨好壞時，第二次嘗試才有幫助」（"a second attempt helps only when the verifier can tell good from bad"）。突變檢查（mutation check）會刻意破壞實作，看看「測試能否分辨壞掉的程式碼和正常的程式碼」（"the test can distinguish broken code from working code"）；而在對抗回合中，第二個代理人被要求「用獨立的證據推翻每一個結論，而不是重述它」（"to overturn each conclusion with independent evidence, not to restate it."）。對抗回合要多花一次完整的派工，作者提問：是否有更便宜的檢查能抓到這個回合所推翻的大部分內容，「還是說，獨立重新推導本身就是重點？」（"or is independent re-derivation the point?"）
- [植入缺陷實務筆記](../field-notes/code-review-rules-planted-defects.md#course-connections)比較了一個審查代理人的幾個規則版本；這個審查代理人負責檢查作者的程式開發代理人所做的變更。比較使用一個小型 Python repository，其中有一個待審查的變更，以及七個事先知道答案的植入問題。作者把答案已知的植入缺陷視為「這個測試在審查者身上的小型版本」（"a small version of that test for a reviewer"），也就是本頁所要求的、用具代表性案例進行的測試，並說這類缺陷「讓漏抓變得可以計數」（"make a miss countable."）。每個版本都抓到了該變更引入的錯誤，因此這個測試無法顯示新規則是否能抓到更多錯誤。由於只有一個 repository、一個模型，每種設定只跑一到四次，作者說這個測試顯示修訂後的規則「在這裡可行，但不能說明效果有多大」（"can work here, not how large the effect is."）。該 repository 與審查者的原始輸出沒有公開，結果也沒有經過獨立驗證。

這些是貢獻者的系統，不是課程中的範例。

[模型評分器實務筆記](../field-notes/model-grader-verification.md#1-getting-the-same-result-every-time-doesnt-make-it-right)用評分準則（rubric）說明了同一個問題。三次虛構的評分執行都因為某個百分比而扣分，但答案其實明確給出了那個百分比。把判定結果和答案對照，就揭露了這個共同的錯誤。

<a id="check-your-understanding"></a>

## 檢查你的理解

假設一個代理人可以對一份工具計畫做五次嘗試。它的驗證器必須具備什麼條件，這些嘗試才會比一次嘗試更有用？
