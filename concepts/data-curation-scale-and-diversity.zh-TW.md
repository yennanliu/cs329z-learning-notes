<!-- translated-from: concepts/data-curation-scale-and-diversity.md @ 99391247b07fbfbd1d971e6f44f9e822f89feb5c -->
<a id="data-curation-scale-and-diversity"></a>

# 資料策劃、規模與多樣性

**課程來源：** [第 12 講：更多資料，還是更好的資料？](../lectures/12-data-selection-and-quality.md#part-4-more-data-or-better-data-pdf-pages-51-67)與[重點整理](../lectures/12-data-selection-and-quality.md#part-5-takeaways-pdf-pages-68-70) | [PDF 第 51-68 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=51)

<a id="the-question"></a>

## 問題

我們要如何區分來自更好的選擇、更多的範例，或更廣的涵蓋範圍所帶來的進步？

<a id="three-dimensions-can-change-independently"></a>

## 三個面向可以各自獨立變化

| 面向 | 改變的是什麼？ | 只看數量會漏掉什麼 |
| --- | --- | --- |
| **策劃** | 保留哪些範例，以及如何檢查或標註它們的行為。 | 一條成功的軌跡仍可能包含不理想的步驟。 |
| **規模** | 使用多少訓練範例。 | 更多範例可能只是重複既有的行為，或加入誤導性的訊號。 |
| **多樣性** | 任務、環境、repository 與行為的涵蓋範圍。 | 大小相同的資料集，可能讓學習者接觸到非常不同的情境。 |

選擇可以提升品質，同時也縮小涵蓋範圍。增加規模可能引入新的情境，也可能大多只是加入近乎重複的內容。有用的比較會指出實際上改變了哪些面向。

<a id="ask-what-each-experiment-holds-fixed"></a>

## 問清楚每個實驗固定了什麼

課堂中的研究回答的是不同的問題：

- **LIMI：** 展示了一個經過密集策劃的小型資料集，並附有關於基準測試與環境的重要限定條件。範例少並不代表策劃的工夫少（[PDF 第 53-57 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=53)）。
- **Orchard：** 固定模型、SFT 配方與執行框架（harness），改變規模與選擇策略。比較同一列可看出固定規模下的選擇效果，比較同一欄可看出單一策略內的規模效果（[PDF 第 58-60 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=58)）。
- **AgentRefine：** 利用多樣的合成環境與「犯錯再修正」的行為，研究遷移能力與穩健性（[PDF 第 61-64 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=61)）。
- **SWE-smith：** 把軌跡數量固定在 700，改變 repository 的涵蓋範圍。這測試的是超越單純增加軌跡數量的多樣性（[PDF 第 65-67 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=65)）。

這些發現並不意味著名為「diverse」的選擇器總是勝出，也不意味著小型策劃資料集或大型資料池其中之一普遍最好。候選資料池、模型、配方與評估目標都會影響比較結果。

<a id="size-matched-and-full-pool-comparisons-answer-different-questions"></a>

## 規模相同的比較與完整資料池的比較，回答不同的問題

[PDF 第 68 頁的最終比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=68)報告的分數為：9,139 個隨機選取的範例得到 21.61，9,139 個篩選後的範例得到 23.52，完整的 19,050 個範例得到 24.75。

在數量相同時，篩選有幫助，但完整資料池的分數還要更高。當篩選移除了低價值的範例、卻也丟掉了有用的資訊時，就可能發生這種情況。這個結果既不代表篩選沒有意義，也不能確立所有有疑慮的資料都應該保留。

<a id="generalization-depends-on-the-evaluation-target"></a>

## 泛化取決於評估目標

**分布內**（held-in）評估涵蓋熟悉的環境分布；**分布外**（held-out）評估則測試超出這些設定的遷移能力。分布內不一定代表訓練時使用了完全相同的評估範例。專精於某個 repository，可能對那裡有幫助，卻降低在其他地方的表現。

**實務延伸：** 評估一項選擇上的變更時，要記錄候選資料池、規則、保留數量、模型、配方與評估設定。盡可能固定其他變數。在一個不變的目標上進步，是關於那個目標的證據，並不會自動成為更廣泛泛化的證據。

關於行為品質，請見[軌跡品質與片段選擇](trajectory-quality-and-segment-selection.md)；關於依目前模型選擇練習內容，請見[任務難度與自適應課程](task-difficulty-and-adaptive-curricula.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個小型篩選資料集勝過同樣大小的隨機子集，卻輸給完整資料池。每一項比較各確立了什麼？你要如何測試更廣的 repository 組合是否在軌跡數量之外獨立地帶來幫助？
