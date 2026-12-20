<!-- translated-from: concepts/benchmark-tasks-and-evaluation-protocols.md @ 5cbcde3394eb86844c548a2ac7a60754abff8446 -->
<a id="benchmark-tasks-and-evaluation-protocols"></a>

# 基準測試任務與評估協定

**課程來源：** [第 13 講：代理人基準測試](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#part-3-agent-benchmarks-task-definition-and-evaluation-protocol-pdf-pages-29-50) | [PDF 第 29-50 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=29)

<a id="the-question"></a>

## 問題

一個基準測試定義了什麼？預算、工具、嘗試次數與停止規則又如何改變比較？

<a id="separate-the-task-from-the-attempt-conditions"></a>

## 把任務與嘗試的條件分開

代理人基準測試結合了**任務設定**（task formulation）與**評估協定**（evaluation protocol）。光知道任務集合，並不能告訴我們系統被允許以什麼方式解題。

| 層級 | 它規定了什麼 | 例子 |
| --- | --- | --- |
| **問題陳述** | 目標、限制與預期的交付成果。 | 修復一個 issue 中描述的錯誤。 |
| **環境** | 初始狀態、資產、可用的行動與觀察。 | 一份 repository 快照、相依套件與終端機存取權。 |
| **驗證** | 什麼算是成功，或可以得到部分分數。 | 針對修復內容與既有行為的測試。 |
| **評估協定** | 系統如何嘗試任務，以及結果如何彙總。 | 每個 issue 的嘗試次數、時間限制、模型設定、工具存取與報告規則。 |

前三項定義了任務設定（[PDF 第 32-36 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=32)）。協定則提供實驗的條件（[PDF 第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=37)）。關於建構可執行的練習，請見[可驗證的任務與環境合成](verifiable-tasks-and-environment-synthesis.md)。

[第 18 講對程式開發基準測試的比較](../lectures/18-coding-and-software-agents.md#compare-benchmarks-by-the-work-they-ask-agents-to-do)說明了問題陳述如何改變分數的意義。SWE-bench 給代理人一個已回報的 issue。SWE-sweep 則給它一個 repository，要求它找出並修復未指明的錯誤。第二種設定除了修復，也測量發現錯誤的能力。比較分數時，要考慮任務提供了哪些線索，以及驗證器把什麼算作成功的修復。[PDF 第 46 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=46) · [PDF 第 82 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=82)

<a id="grade-the-evidence-the-task-requires"></a>

## 為任務所要求的證據評分

文字回應的評估可以為回傳的答案評分。互動式評估則可能還需要提交的檔案、最終的環境狀態或軌跡（[PDF 第 30-31 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=30)）。最後聲稱訂單已變更，並不能確立資料庫真的改變了。

代理人的交付成果仍可以是文字，例如 BrowseComp。驗證器也不一定要檢查每一個行動：相關的證據取決於任務的要求。[評估工具使用](evaluating-tool-use.md)把呼叫、軌跡、結果與可重複性的檢查分開。

<a id="a-stopping-rule-is-not-a-success-rule"></a>

## 停止規則不是成功規則

一次執行可能因為代理人提交、達到回合上限，或時間或運算預算用盡而結束。這些條件決定嘗試何時停止。驗證器則決定如何為產出的成果評分。

同樣地，一次完整的試驗中可能包含數次工具重試。重複整個試驗，與在試驗中重試某個活動，是不同的操作；請見[評估長時間執行的代理人](evaluating-long-running-agents.md)。

<a id="state-which-system-is-being-compared"></a>

## 說明比較的是哪一個系統

固定執行框架的比較，與自備執行框架的比較，回答的是不同的問題。後者可以刻意比較搭配不同鷹架（scaffold）的完整系統。兩者都不容許在宣告的資源或存取規則上出現未經說明的變更。

**實務延伸：** 如果一個系統只有一次嘗試，另一個系統有五次嘗試再加上一個選擇提交結果的機制，那麼較高的分數測量的是在那套擴充程序下的表現。它無法單獨分離出基礎模型的進步。要把選擇機制與資源使用當作被評估系統的一部分來報告。請見[代理人執行框架設計](agent-harness-design.md)、[可重現且誠實的評估](reproducible-and-honest-evaluation.md)與[評估的不確定性與成本](evaluation-uncertainty-and-cost.md)。

<a id="connection-to-practice"></a>

## 與實務的連結

[參考答案實務筆記](../field-notes/extraction-scores-and-changing-ground-truth.md#course-connections)把第 13 講的任務設定，應用到一個以顧客提供的參考表評分的文件擷取評估上。審查發現，預期值中有些是從文件複製而來，有一個值是由商業慣例提供，還有一些地址存在於後台紀錄中，卻不在文件裡。作者把請求、環境與驗證規則解讀為「決定一個值應該被讀取、推導，還是從其他來源取得」的選擇，並指出，無論有沒有約定好的填值規則，為任務評分「都需要先確定這個區別」。這是貢獻者的經驗，不是課程範例。

<a id="check-your-understanding"></a>

## 檢查你的理解

兩個系統使用相同的 issue 集合與測試，但只有其中一個可以瀏覽網際網路並重試整個任務。它們的任務設定有哪些部分相同？哪些協定條件不同？它們的分數比較能支持什麼樣的主張？
