<!-- translated-from: concepts/learning-from-failed-trajectories.md @ 5b5b83572b6e3a53433dc941e61ae3f8e7500f96 -->
<a id="learning-from-failed-trajectories"></a>

# 從失敗的軌跡中學習

**課程來源：** [第 12 講：NAT 與 EEF](../lectures/12-data-selection-and-quality.md#nat-retain-failures-with-an-explicit-outcome-label) 與 [AgentRefine](../lectures/12-data-selection-and-quality.md#agentrefine-train-for-unfamiliar-situations-and-recovery) | [PDF 第 45–50 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=45) 與 [第 61–64 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=61)

<a id="the-question"></a>

## 問題

失敗的嘗試要如何提供有用的訓練資料，同時又不把其中的錯誤當成成功的示範？

<a id="failure-can-be-local-even-when-the-outcome-is-global"></a>

## 結果是整體的，失敗卻可能是局部的

一次最後失敗的執行，仍可能包含有用的觀察（observation）、正確的子步驟，或讓後續進展得以發生的行動（action）。只保留成功案例的篩選，會把這些連同錯誤一起丟掉。當專家很少能完成較難的任務時，這可能讓示範偏向較簡單的任務。正如失敗的執行可能含有有用的步驟，成功的執行也可能含有不值得模仿的步驟；請見[軌跡品質與片段選擇](trajectory-quality-and-segment-selection.md#an-outcome-label-is-not-a-label-for-every-action)。

學習目標很重要。世界模型（world model）可以從失敗中學到行動的後果，而代理人（agent）的模仿目標則需要區分有用的行為與不該重現的行動。第 12 講的 [CWM 範例](../lectures/12-data-selection-and-quality.md#cwm-why-keep-failed-attempts)說明的是前者；以下的方法處理的是行為訓練。

<a id="three-ways-to-use-the-record"></a>

## 運用這些紀錄的三種方式

| 方法 | 如何處理失敗 | 使用的證據或標註 |
| --- | --- | --- |
| **NAT：結果標註** | 同時保留成功與失敗的軌跡（trajectory），並加上明確標示結果的前綴或後綴。 | 執行層級的成功／失敗標籤。 |
| **EEF：有益行動的選擇** | 透過學習者從中間狀態接續執行，找出失敗嘗試中有用的專家行動。 | 從檢查點出發的新模擬所得到的結果。 |
| **AgentRefine：復原示範** | 把錯誤與回饋保留為上下文，以正確的行動與修正作為訓練目標，並遮罩錯誤的目標。 | 環境回饋、行動檢查，以及錯誤／修正標註。 |

這些機制彼此不同。執行層級的標籤無法定位每一個錯誤。從中間狀態成功接續執行能提供更具體的證據，但單次取樣的接續執行並不是完美的因果測量。遮罩錯誤的輸出改變的是 SFT 的目標；它並沒有消除模型把這些輸出當作上下文來讀取的能力。

<a id="read-eefs-intermediate-states"></a>

## 解讀 EEF 的中間狀態

在 [PDF 第 49 頁的 EEF 圖](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=49)中，專家的完整執行失敗了。接著，學習者從這次執行途中經過的各個狀態嘗試接續。如果它從較早的檢查點出發會失敗，從較晚的檢查點出發卻能成功，那麼兩者之間的專家行動，就構成對學習者而言有用進展的證據。

圖下方的分支是學習者的新模擬，不是專家原本的結果。它們的目的是找出一次執行中有益的部分，而不是把最終的失敗歸咎到每一個行動上。

<a id="recovery-needs-feedback-not-just-another-guess"></a>

## 復原需要回饋，而不只是再猜一次

AgentRefine 示範了在無效或沒有效果的行動之後，回饋如何引導出修正。這與要求模型在沒有引導下自我修正不同：環境提供了關於錯誤的證據。它也不同於單純在推論時進行反思（reflection），因為修正微調（refinement tuning）會用選定的示範目標來更新模型權重。請見[以回饋為根據的修訂](feedback-grounded-revision.md)與[代理人軌跡與損失遮罩](agent-trajectories-and-loss-masking.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

一次失敗的執行找到了正確的檔案，卻編輯了錯誤的函式，觀察到測試失敗，然後停止。結果標籤能確立什麼？要選出有用的行動或建立修正示範，你還需要哪些額外證據？
