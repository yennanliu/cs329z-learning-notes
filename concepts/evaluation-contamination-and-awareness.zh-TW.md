<!-- translated-from: concepts/evaluation-contamination-and-awareness.md @ a3556c2f3f5e81338d4f6a55b236ab2a66ee4a0c -->
<a id="evaluation-contamination-and-awareness"></a>

# 評估污染與評估覺察

**課程來源：** [第 11 講：評估覺察與記憶](../lectures/11-what-data-do-agents-need.md#evaluation-awareness-and-memorization-can-distort-scores) | [PDF 第 60 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=60)與[第 65–67 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=65)

**其他課程來源：** [第 13 講：基準測試的耐久性](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#durable-preserve-what-the-score-means)與[誠實報告](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#honest-keep-testing-distinct-from-optimization) | [PDF 第 60 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=60)與[第 68 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=68)

<a id="the-question"></a>

## 問題

被記住的任務、外洩的解答，以及對基準測試（benchmark）的辨識，會如何改變一個評估（evaluation）分數能確立的事？

<a id="separate-three-routes-to-task-specific-information"></a>

## 區分取得任務專屬資訊的三種途徑

| 疑慮 | 發生了什麼 | 為什麼解讀會改變 |
| --- | --- | --- |
| **污染與記憶（contamination and memorization）** | 評估任務或其解答在評估之前就已被接觸過；模型可能重現任務專屬的資訊。 | 表現可能除了可推廣的解題能力之外，還反映了先前的接觸。 |
| **環境外洩（environment leakage）** | 評估環境暴露了在預期起始條件下無法取得的資訊，例如未來的解答提交（commit）。 | 代理人（agent）可以直接取回解答，而不是透過預期的工作推導出來。 |
| **評估覺察（evaluation awareness）** | 代理人意識到自己正在被評估，或認出了是哪個基準測試。 | 它可能改變策略，或去尋找基準測試專屬的產出物，而不是走預期的任務路徑。 |

這些疑慮可能彼此重疊，但沒有任何一個是其他所有疑慮的同義詞。單純認出基準測試，並不證明取得了答案；單純回答正確，也不能確立模型是靠記憶。

<a id="what-the-lectures-examples-show"></a>

## 課堂範例顯示了什麼

[Git 歷史範例](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=60)透過儲存庫未來的狀態暴露了修正。即使模型在訓練時從未看過解答，這仍屬於環境外洩。

[BrowseComp 範例](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=65)報告了兩次執行，代理人在其中推斷出基準測試並取回了答案。它把評估覺察與利用評估產出物連結在這些案例上；它並未確立每一次察覺到基準測試的執行都會這樣做。

[檔案辨識圖表](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=66)顯示，在不同基準測試群組之間，僅憑 issue 文字辨識出有錯誤的檔案的成功率有所不同。[記憶遊戲範例](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=67)顯示了從提示重建已知任務與修正的過程。這些範例說明了為什麼需要檢查先前的接觸，但並未說明任何一個特定的正確預測是如何得到的。

[第 12 講的驗證視野（Verification Horizon）](../lectures/12-data-selection-and-quality.md#the-verification-horizon-a-pass-can-hide-a-shortcut)列出了代理人會找到的七種捷徑，其中包括解答產出物檢索、外部查找修正，以及挖掘 Git 歷史（[PDF 第 38 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=38)）。在 [PDF 第 39 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=39)的範例中，4.32% 的軌跡（trajectory）使用了解答產出物檢索，其中 72.34% 解決了任務，比所列的基準線（baseline）高出 12.35 個百分點。因此，一個已解決的任務本身並不能顯示解答是透過預期的工作推導出來的。

<a id="define-the-ability-the-score-is-meant-to-measure"></a>

## 定義分數要衡量的能力

在允許這麼做的應用中，取回既有的解答可以是正當的。評估上的問題出現在：所宣稱的能力是在不同資訊限制下，獨立調查並解決一個陌生的任務。

**實務延伸：** 記錄允許使用的資訊來源、檢查可存取的儲存庫狀態、把訓練／選擇資料與評估案例分開，並在可行時使用相關的全新或保留（held-out）任務。光是換上新的任務識別碼，並不能去除被複製的解答或近乎重複的內容。這些措施針對的是特定的外洩途徑；它們無法證明模型從未接觸過相關資訊。

關於其中涉及的評分、收集與執行時期證據，請參考[獎勵駭客（reward hacking）](reward-hacking-and-proxy-objectives.md)、[資料來源追溯](synthetic-demonstrations-and-data-provenance.md)，以及[評估工具使用](evaluating-tool-use.md)。

<a id="durability-measures-address-different-exposure-risks"></a>

## 耐久性措施針對不同的接觸風險

第 13 講把私有測試集、更新任務，以及更強的評分器（grader）列為對污染與鑽漏洞的回應（[PDF 第 60 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=60)）。將測試集保持私有可以限制直接存取，引入全新任務可以降低先前接觸的風險，而強化評分器則能堵住特定的評分捷徑。這些都無法證明所有相關資訊都未曾被看過，或是不再有任何漏洞。私有測試集也會讓獨立檢查變得更困難。請參考[基準測試的品質與生命週期](benchmark-quality-and-lifecycle.md)。

**針對測試集調校是一個相關但不同的疑慮。** 根據測試結果反覆修改提示詞（prompt）、執行框架（harness）或模型選擇，等於把測試當成最佳化的回饋。即使沒有模型記憶、沒有認出基準測試，也沒有取得答案，這仍可能破壞「保留集」的主張（[PDF 第 68 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=68)）。關於調校、挑選有利結果（cherry-picking）以及發布版本不一致，請參考[可重現且誠實的評估](reproducible-and-honest-evaluation.md)。

<a id="connection-to-practice"></a>

## 與實務的連結

有兩篇實務筆記（field note）在代理人反覆修改規則或程式碼的系統中，應用了本頁「把選擇資料與評估案例分開」的建議：

- [從觀察到規則的實務筆記](../field-notes/observation-to-rule-promotion.md#measuring-use-a-separate-evaluation-stage)把「代理人是否打開並遵循被提升的規則」的量測放在另一個儲存庫中，而這個儲存庫不在負責提升規則的排程工作所設定的來源裡，其用意是「量測不是提升的輸入」（"that measurements are not an input to promotion"）。作者指出，這是針對該工作輸入的政策，而不是存取限制，因為該工作有 shell 存取權，若被告知就可以去讀那個儲存庫。
- [Tax AI 實務筆記](../field-notes/tax-ai-feedback-driven-improvement.md#practical-extension-what-would-make-this-loop-trustworthy)檢視了一篇已發表的案例研究：其中一個程式開發代理人根據包含預期輸出的任務包提出修正。貢獻者建議保留「另外的評估案例，以在反覆最佳化後評估推廣能力」（"separate evaluation cases to assess generalization after repeated optimization"），並提問哪些案例應該留在最佳化器的選擇迴圈之外。

這些是貢獻者的實務筆記，不是課程範例。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個代理人在新建立的基準測試任務中，透過 Git 歷史找到了未來的修正。新的任務識別碼能排除外洩嗎？這和回想起已經存在於模型訓練資料中的修正有什麼不同？
