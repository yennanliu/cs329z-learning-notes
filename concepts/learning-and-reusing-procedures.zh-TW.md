<!-- translated-from: concepts/learning-and-reusing-procedures.md @ b707f2e3ed8827ebda4cb8637a56ae8bb0d6a247 -->
<a id="learning-and-reusing-procedures"></a>

# 學習與重複使用程序

**課程來源：** [第 7 講：從經驗中學習程序](../lectures/07-agent-memory-architectures.md#pattern-1-learning-procedures-from-experience-pdf-pages-30-41) | [PDF 第 30–41 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=30)

<a id="the-question"></a>

## 問題

代理人（agent）要如何把過去一次成功的執行，轉化為對其他任務也有用的程序？

<a id="from-an-episode-to-a-reusable-method"></a>

## 從單次經歷到可重複使用的方法

**軌跡（trajectory）** 記錄了一次執行中的行動與觀察。可重複使用的程序所延續的是一種方法，而不只是那次經歷的結果或確切的行動。課堂舉了幾種表示方式：

| 表示方式 | 課堂中的例子 | 重複使用的機制 |
| --- | --- | --- |
| **可執行的程式碼** | Voyager 的技能庫 | 透過描述檢索技能，再用程式碼協助建構行動（[PDF 第 31–32 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=31)） |
| **一般化的行動序列** | Agent Workflow Memory（AWM） | 擷取反覆出現的步驟，替換可變的細節，並把工作流程放進提示詞中（[PDF 第 35–37 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=35)） |
| **指示與資源** | 技能目錄 | 先從簡短的描述開始，再載入相關的指示與支援檔案（[PDF 第 39–40 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=39)） |

**一般化（generalization）** 會移除在不同任務間應該變動的細節，同時保留重要的條件與步驟。AWM 的歸納提示詞明確要求用具描述性的變數取代不固定的元素。技能檔案只是把程序打包起來；它並不能證明代理人是自主學會這個程序的。

AWM 也揭示了一個術語上的陷阱。記在提示詞裡的「工作流程」（workflow）可以引導模型的決策，但並不會讓程式碼決定每一個下一步。請比較[工作流程與代理人](workflows-vs-agents.md)。

<a id="reuse-has-conditions"></a>

## 重複使用是有條件的

課堂警告，程序儲存庫在不斷變化的環境中可能失效（[PDF 第 41 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=41)）。檢索找到的是候選程序；它並不能證明這個程序仍然適用。報告中 Voyager 與 AWM 的結果描述的是特定的實驗，並不保證能遷移到每一個任務。

**實務延伸：** 訂票程序應該把航班與旅客參數化，而不是保留某個舊的航班 ID。如果網站改版了，檢查目前的控制項與行動結果，比重播舊的點擊更重要。要保留「有用的做法」與「它這次確實成功的證據」之間的區別。[記憶更新與遺忘](memory-updates-and-forgetting.md)討論了在條件改變時如何維護程序與事實。

<a id="connection-to-practice"></a>

## 與實務的連結

[從觀察提升為規則的實務筆記](../field-notes/observation-to-rule-promotion.md)描述了從系統自身日誌中提升而來、並以類似技能的方式打包的規則：工作階段開始時會讀取一行的索引列，只有在需要時才讀取完整檔案。這些程序來自經驗，而不是手寫的，而且大多數在 30 天內從未被打開過。這是一位貢獻者的系統，不是課堂中的模式。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個代理人儲存了一連串確切的成功點擊。哪些部分必須一般化？哪些條件應該保留？你要如何偵測這個程序已經不再適用？
