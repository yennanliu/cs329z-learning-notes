<!-- translated-from: concepts/execution-based-evaluation-of-code.md @ fce7c586cfc2d0a1781599bbcbb6535f18013c6a -->
<a id="execution-based-evaluation-of-code"></a>

# 以執行為基礎的程式碼評估

**課程來源：** [第 18 講：評估 I](../lectures/18-coding-and-software-agents.md#part-3-evaluation-i---from-code-similarity-to-real-software-tasks-pdf-pages-26-50) | [PDF 第 28–33 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=28)、[第 46–49 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=46)與[第 80 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=80)

<a id="the-question"></a>

## 問題

通過測試能證明生成的程式碼具備什麼？又可能留下哪些未知？

<a id="check-behavior-where-it-matters"></a>

## 在關鍵之處檢查行為

以執行為基礎的評估（execution-based evaluation）會執行提交的程式碼，並把觀察到的行為與某個標準比較。在課堂的階乘例子中，一個遞迴實作在輸入 5 時回傳 120。另一個看起來更像參考解答的候選實作卻回傳 24，因為它漏掉了最後一個因數。測試直接檢查所要求的結果。[PDF 第 29 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=29)

| 基準測試 | 執行的對象 | 通過代表什麼 |
| --- | --- | --- |
| **HumanEval** | 一個補完的 Python 函式。 | 該函式在受測案例上產生預期的結果。[論文](https://arxiv.org/abs/2107.03374) |
| **SWE-bench** | 套用候選修補（patch）之後的程式庫。 | 修補處理了受測的 issue 行為，並保留了測試套件所檢查的既有行為。[論文](https://arxiv.org/abs/2310.06770) |
| **ProgramBench** | 對某個參考執行檔所建置出的重新實作。 | 新程式在基準測試所涵蓋的行為上與參考程式一致。[論文](https://arxiv.org/abs/2605.03546) |

<a id="distinguish-applying-a-patch-from-resolving-the-task"></a>

## 區分「套用修補」與「解決任務」

能套用的修補，代表它可以安裝到指定的程式庫快照上。**失敗轉通過測試（fail-to-pass tests）** 應該在修復前失敗、修復後通過，顯示修補改變了目標行為。**通過轉通過測試（pass-to-pass tests）** 應該在修復前後都通過，作為這些案例沒有出現回歸的證據。一個修補可以乾淨地套用，卻仍然在任一組測試中失敗。[PDF 第 46–49 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=46)

行為測試允許與歷史修正不同的實作，只要它們滿足受測的需求即可。涵蓋範圍與公平性仍然重要。一個測試套件可能漏掉某個回歸，也可能因為要求任務從未指定的東西而拒絕有效的解法。請見[評分器設計與證據](grader-design-and-evidence.md)與[可驗證的任務與環境合成](verifiable-tasks-and-environment-synthesis.md)。

<a id="distinguish-grading-from-feedback-during-the-attempt"></a>

## 區分評分與嘗試過程中的回饋

以執行為基礎的評分器可以在單次提交之後執行。在 InterCode 這類互動式協定中，模型在工作時也會看到執行結果，並能修改下一個行動。兩種評估可能使用相同的最終檢查，卻給予系統不同的機會去調查與修正錯誤。比較它們的結果時，要報告可用的工具與回合預算。[PDF 第 34–41 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=34)

<a id="check-your-understanding"></a>

## 檢查你的理解

一個修補能套用，也通過了回報錯誤的測試，但某個既有行為沒有通過它的回歸測試。每一項檢查各自證明了什麼？如果兩個實作都通過了完整的測試套件，你接下來會測試什麼來比較它們的表現？
