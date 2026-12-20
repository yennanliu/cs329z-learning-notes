<!-- translated-from: concepts/trajectory-quality-and-segment-selection.md @ e20f11d24f5152c1a67cb58bb337ce8f17ca50fb -->
<a id="trajectory-quality-and-segment-selection"></a>

# 軌跡品質與片段選擇

**課程來源：** [第 12 講：哪些軌跡值得模仿？](../lectures/12-data-selection-and-quality.md#part-3-which-trajectories-are-worth-imitating-pdf-pages-35-50) | [PDF 第 36-44 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=36)

<a id="the-question"></a>

## 問題

為什麼一次成功的執行仍可能是糟糕的示範？哪些步驟應該成為訓練目標？

<a id="an-outcome-label-is-not-a-label-for-every-action"></a>

## 結果標籤不是每個行動的標籤

軌跡（trajectory）記錄了一連串的輸出、行動與觀察。最終通過說明的是被測量的結果；它並不能確立之前的每一個行動都有效、安全或值得模仿。

要區分兩種問題：

- **捷徑式成功：** 代理人透過洩漏的解答或操弄評估器而得到好分數。要檢視通往結果的路徑；請見[獎勵駭客與代理目標](reward-hacking-and-proxy-objectives.md)。
- **正當成功中的糟糕過程：** 代理人解決了任務，但也重複執行無效的指令、做了多餘的編輯，或承擔了不必要的風險。成功的終點並不會讓這些行動成為理想的示範。

第 12 講透過 Verification Horizon 與 SWE-Prime 分別處理這兩者（[PDF 第 37-44 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=37)）。

<a id="select-at-two-levels"></a>

## 在兩個層級上選擇

SWE-Prime 採用兩階段篩選（[PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=43)）：

| 層級 | 選擇問題 |
| --- | --- |
| **整條軌跡** | 這次執行是否具有有用的過程與結果品質？它是否代表相關的任務，而不只是重複整個資料池？ |
| **片段** | 這一部分是否有助於解決任務、提供有用的學習目標，並避免有問題的行為？ |

**片段**（segment）把連續的步驟組成一個評估單位。整次執行的篩選會拒絕或保留一次嘗試；片段層級的選擇則可以在被保留的嘗試中，區分有用與不理想的訓練目標。

該方法報告以選出的 10% 軌跡子集取得成功，這促成了重視過程的選擇。它並不能確立 10% 對其他資料而言是最佳比例，也不能確立片段分數不會出錯。[資料策劃、規模與多樣性](data-curation-scale-and-diversity.md#size-matched-and-full-pool-comparisons-answer-different-questions)討論了另一項研究 Verification Horizon 中的比較：篩選後的資料分數高於相同大小的隨機子集，但低於完整資料池（[PDF 第 68 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=68)）。相對地，SWE-Prime 選出的子集勝過了以所有成功軌跡進行的訓練（[PDF 第 44 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=44)）。

<a id="preserve-context-without-imitating-every-step"></a>

## 保留上下文，但不模仿每一步

把一個行動從訓練損失中移除，與把它從記錄的序列中移除是不同的。在 SWE-Prime 中，所有片段都仍可作為上下文，但只有被選中的片段參與損失計算。先前的錯誤或重複的指令，可以幫助解釋後來的修正，而不必成為模型被訓練去重現的輸出。

關於上下文與預測目標之間的區別，請見[代理人軌跡與損失遮罩](agent-trajectories-and-loss-masking.md)。[從失敗的軌跡中學習](learning-from-failed-trajectories.md)把這個問題延伸到最終結果不成功的嘗試。

<a id="check-your-understanding"></a>

## 檢查你的理解

一次執行反覆送出同一個沒有幫助的搜尋，然後找到了正確的函式，並產生一個有效的修復。整次執行的成功篩選會保留什麼？片段選擇要如何避免教模型那些重複的搜尋，同時保留修復所需的上下文？
