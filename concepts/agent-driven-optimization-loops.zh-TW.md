<!-- translated-from: concepts/agent-driven-optimization-loops.md @ c4c7e9f734d4bb7cb0ac6072ac7f2c1ee5d715fd -->
<a id="agent-driven-optimization-loops"></a>

# 由代理人驅動的最佳化迴圈

**課程來源：** [第 9 講：用代理人進行最佳化](../lectures/09-optimization.md#part-4-optimization-with-agents-pdf-pages-105-116) | [PDF 第 105–116 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=105)

<a id="the-question"></a>

## 問題

一個代理人（agent）要如何執行改進實驗，同時可信地區分「更好的系統」與「看起來更好的分數」？

<a id="separate-the-optimizer-from-its-target"></a>

## 把最佳化者與它的目標分開

代理人可以檢查先前的結果、提出變更、執行實驗並記錄結果。目標可能是提示詞（prompt）設定、執行框架（harness）程式碼，或一個訓練程式。負責最佳化的代理人本身的 LLM 權重不一定需要改變。修改一個訓練腳本，可能會讓另一個模型的權重被訓練，而不需要重新訓練修改它的那個代理人。[LM 程式與以指標驅動的最佳化](lm-programs-and-optimization.md#what-changes-during-optimization)把由代理人驅動的實驗與上下文最佳化、權重最佳化並列，用來描述由誰進行實驗，而不是與另外兩者互斥的替代方案。

共同的結構是 **檢查 -> 提出 -> 執行 -> 評估 -> 記錄 -> 選擇下一個實驗**。不同系統組織候選歷史的方式不同：

| 課堂範例 | 改變的是什麼？ | 如何使用歷史 |
| --- | --- | --- |
| **Darwin Godel Machine** | 一個被選中的父代程式開發代理人修改它自己的實作。 | 封存保留各個版本；搜尋可以從較早的父代分支出去，而不只是從最新版本（[第 107–109 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=107)）。 |
| **Meta-Harness** | 一個元代理人針對負責解題的 LLM，提出外圍的執行框架程式碼。 | 提出的程式碼、執行軌跡與分數都會被儲存，供之後的提案使用（[第 110–111 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=110)）。 |
| **Auto-Research** | 一個實驗代理人修改儲存庫中的程式碼並執行實驗。 | 量測到的改進會被保留；被捨棄的嘗試仍會被記錄（[第 112–115 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=112)）。 |

父代／子代的關係描述的是候選版本，不一定是一個彼此協作的多代理人（multi-agent）團隊。能存取儲存的實驗歷史，也不代表整段歷史都必須塞進每一個提示詞。請參考[儲存的歷史與模型上下文](stored-history-and-model-context.md)。

<a id="activity-is-not-improvement"></a>

## 有在動不等於有改進

一份程式碼差異、一個完成的實驗，或一段令人信服的解釋，都不能確立有所改進。結果必須滿足事先定義的評估。缺少指標的當機，不是通過的結果。課堂的總結把評估當成核心的控制機制（[PDF 第 116 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=116)）。

[第 10 講](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#agents-continue-the-progression)把同樣的標準套用到一般的代理式程式開發上。它引用了 François Chollet 的觀點：生成的程式碼「最好被當成一個黑箱產出物，它的行為與推廣能力應該透過實證評估來管理，就像任何 ML 模型一樣」（"is best treated as a blackbox artifact whose behavior and generalization should be managed via empirical evaluation, like with any ML model"）（[PDF 第 21 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=21)）。在它描繪模型、代理人與軟體開發生命週期的圖中，評估出現在任何實驗之前，而一個「迭代」箭頭從最佳化指回評估（[PDF 第 22 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=22)）。

保留舊的候選版本與失敗實驗的日誌，有不同的用途：舊的候選版本可以作為分支點；失敗的結果可以避免重複一個壞主意，或揭露某項變更在什麼條件下會失敗。兩者都不代表要部署每一個候選版本。

<a id="practical-extension-preserve-evaluation-authority"></a>

## 實務延伸：保住評估的權威

以下是從評估上的疑慮推導出的工程預防措施，不是宣稱每個被引用的系統都實作了它們：

- 限制可以修改的產出物，並保護用來接受變更的檢查。刪掉一個失敗的測試可以提高分數，同時削弱系統。
- 保留獨立的最終評估案例；被反覆使用的搜尋案例是回饋，不是推廣能力的全新證據。
- 限制運算量、時間、工具存取與停止條件。
- 在隔離的工作區中保留候選版本、設定與日誌，這樣否決一個實驗時，不會毀掉不相關的工作。

最佳化的權限與正式環境的執行權限是分開的。一個被允許提出並測試變更的迴圈，並不自動擁有部署它的權限。請參考[代理人執行框架設計](agent-harness-design.md)與[結構化輸出與驗證](structured-output-and-validation.md)。

關於在這些系統中「自我改進」代表什麼、不代表什麼，請參考[自我改進的系統](self-improving-systems.md)。關於只針對提示詞的搜尋，請參考[反思式提示詞最佳化](reflective-prompt-optimization.md)。關於修正目前的任務嘗試、而不是可重複使用的系統，請參考[以回饋為依據的修正](feedback-grounded-revision.md)。

<a id="published-case-study"></a>

## 已發表的案例研究

[Tax AI 實務筆記](../field-notes/tax-ai-feedback-driven-improvement.md)把經過審查的從業人員更正與正式環境追蹤紀錄，連結到有邊界的工程變更。它的分析提問：如何驗證回饋、如何審查評分器的變更，以及如何區分「通過的候選版本」與「部署權限」。它根據的是一篇已發表的文章，不是對實作的稽核，也不是宣稱 Tax AI 使用了 Meta-Harness。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個實驗代理人藉由移除一個困難的測試來提高分數。是哪一個邊界失守了？即使失敗實驗的程式碼被捨棄，為什麼保留它的日誌仍然有用？
