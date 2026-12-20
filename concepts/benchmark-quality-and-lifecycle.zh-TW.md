<!-- translated-from: concepts/benchmark-quality-and-lifecycle.md @ a3a731ef763e79dee420b7b0ddcca09953b6a7a7 -->
<a id="benchmark-quality-and-lifecycle"></a>

# 基準測試的品質與生命週期

**課程來源：** [第 13 講：什麼樣的基準測試是好的？](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#part-4-what-makes-a-benchmark-good-pdf-pages-51-62) | [PDF 第 51-62 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=51)

<a id="the-question"></a>

## 問題

什麼讓一個基準測試（benchmark）有用？它又在什麼時候無法再區分我們在乎的系統？

<a id="difficulty-is-one-quality-among-several"></a>

## 難度只是眾多品質之一

第 13 講列出了七項品質，彼此之間存在取捨，而不是單一的普遍排名（[PDF 第 52-53 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=52)）：

| 品質 | 審查問題 |
| --- | --- |
| **具挑戰性** | 對受測系統而言，是否有實質的進步空間？ |
| **自然** | 任務是否反映人們想要完成的工作？ |
| **具鑑別力** | 它是否揭露這些系統之間的差異？ |
| **容易執行** | 其他人能否實際地設定並執行這項評估？ |
| **容易驗證** | 結果能否被實際且有意義地評分？ |
| **可解讀** | 軌跡與證據能否幫助診斷成功與失敗？ |
| **持久** | 這項測量能否長期抵抗汙染與評分捷徑？ |

一個任務可能很困難，卻是刻意造作出來的。所有系統分數都接近零的基準測試，可以揭露一個共同的缺口，卻無法揭露它們之間有用的差異。所有系統分數都接近滿分的基準測試，則可能有相反的問題。這些判斷取決於預期的系統與使用情境（[PDF 第 54-56 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=54)）。

<a id="operational-convenience-does-not-establish-validity"></a>

## 操作上的便利不能確立效度

「容易執行」關乎設定與執行，而不是任務很簡單。「容易驗證」除了需要實用的評分軟體，還需要[有用的評分訊號](verifiable-tasks-and-environment-synthesis.md#validate-acceptance-criteria-and-execution-controls)。

課堂上的電視劇本例子比較了模型評審、現場觀眾的測量，以及得獎或評論家分數之類的啟發式指標（[PDF 第 58 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=58)）。每一種都有其限制：模型判斷對提示詞敏感、行銷會影響收視率，或者獎項稀少且主觀。把一個代理指標自動化，並不能確立它測量的是想要的品質。請見[獎勵駭客與代理目標](reward-hacking-and-proxy-objectives.md)。

可解讀性又加上另一項要求：一個失敗的測試只給出結果，而一條軌跡可以幫助找出先前的錯誤或被忽略的回饋（[PDF 第 59 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=59)）。請見[評估工具使用](evaluating-tool-use.md)。

<a id="benchmarks-have-a-lifecycle"></a>

## 基準測試有生命週期

課堂描述了基準測試被提出、調整、飽和與取代的過程（[PDF 第 61 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=61)）。一個已飽和的基準測試，可能失去區分前沿系統的能力，但對較弱的系統或回歸檢查仍然有用。

後繼的基準測試可能改變任務領域、介面或評分問題。課堂上舉例的序列並非全都是直接的版本升級。在把兩個分數當作進步的證據之前，要檢查它們的[任務與協定](benchmark-tasks-and-evaluation-protocols.md)是否仍支持這樣的比較。

私有測試集、更新的任務與更強的評分器，分別處理不同的持久性風險（[PDF 第 60 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=60)）。它們並不能證明一個基準測試沒有汙染或無法被鑽漏洞。請見[評估污染與評估覺察](evaluation-contamination-and-awareness.md)。

**實務延伸：** 基準測試品質與[訓練任務難度](task-difficulty-and-adaptive-curricula.md)服務於不同的目的。課程設計（curriculum）尋求對目前策略有資訊量的學習訊號；基準測試則尋求關於受評估系統的有用證據。中等的訓練成功率並不是普遍適用的基準測試設計目標。

<a id="check-your-understanding"></a>

## 檢查你的理解

在一個由不切實際的謎題組成的困難基準測試上，每個系統都只得到 1%。哪些品質仍未被確立？如果這個基準測試後來對前沿模型已經飽和，為什麼團隊仍可能把它保留在回歸測試套件中？
