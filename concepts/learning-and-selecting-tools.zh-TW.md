<!-- translated-from: concepts/learning-and-selecting-tools.md @ 87d21d415d7d6b865cb4c5a2aaf2c44c4b273557 -->
<a id="learning-and-selecting-tools"></a>

# 學習與選擇工具

**課程來源：** [第 4 講：學習呼叫工具](../lectures/04-tool-use.md#part-2-learning-to-call-tools-pdf-pages-22-35)與[擴展到大量工具](../lectures/04-tool-use.md#part-3-scaling-to-many-tools-pdf-pages-37-45) | [PDF 第 22-45 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=22)

<a id="the-question"></a>

## 問題

模型如何學會何時請求使用工具？系統又如何幫助它在大量可能的工具中做選擇？

<a id="two-problems-several-approaches"></a>

## 兩個問題，數種做法

**學習何時呼叫**關乎模型的行為。Toolformer 會取樣候選呼叫、執行它們，並保留那些回傳結果能降低真實後續文字損失（loss）的呼叫。ToolkenGPT 為每個工具學習一個特殊 token；預測到該 token 時，系統就會切換到填入參數並執行工具的模式。這兩者是以不同方式表示呼叫的訓練做法。兩者都不能免除宿主應用程式在執行前檢查請求的責任。

**找出要呼叫什麼**會隨著工具目錄變大或 API 變動而更加困難。ToolLLM 在產生工具使用軌跡之前，先用一個 API 檢索器把龐大的目錄縮小到相關的候選項目。Gorilla 在訓練時使用 API 文件，推論時也可選擇性使用，以幫助模型產生對真實介面的呼叫。檢索減少了模型一次需要檢視的內容，但漏掉或過時的文件仍可能導致錯誤的呼叫。課堂也使用抽象語法樹（abstract syntax tree，AST）比對，來區分捏造出來的 API 與對真實 API 的錯誤呼叫。這是一種結構上的檢查，並不能證明具有權限或任務成功。

| 決策 | 有用的問題 |
| --- | --- |
| 是否要呼叫 | 這個任務需要外部資訊、計算或行動嗎？ |
| 要呼叫哪個工具 | 所需的操作是否在實際可用的工具之中？ |
| 要傳送什麼 | 參數是否同時符合結構描述（schema）與這個任務的真實數值？ |
| 是否要執行 | 宿主的政策現在允許這次呼叫嗎？ |

如果應用程式碼已經知道正確的工具與參數，它就可以用確定性的方式做出選擇，把解讀交給模型。請見[工作流程與代理人](workflows-vs-agents.md)。各篇論文的具體例子、訓練細節與報告的規模，保留在[第 4 講筆記](../lectures/04-tool-use.md#part-2-learning-to-call-tools-pdf-pages-22-35)中。

[第 1 講的工具使用段落](../lectures/01-introduction-to-agentic-systems.md#tool-use)預先介紹了這兩個問題。Toolformer 訓練模型決定要呼叫哪個 API、何時呼叫、用什麼參數，以及如何使用結果（[PDF 第 51 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=51)）。在 Gorilla 的設定中，資訊檢索器可以從 API 資料庫中取出一個參考 API，加入模型的輸入（[PDF 第 52 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=52)）。

<a id="connection-to-practice"></a>

## 與實務的連結

[兩階段路由實務筆記](../field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md#dynamic-toolset-injection)縮小了旗艦模型可選擇的工具範圍：程式碼把每則訊息被分類出的意圖對應到一組工具結構描述，對話性的回合則不給任何工具。它的第一個版本在每則訊息都送出全部六個工具，而當使用者說「I don't think I want to visit Senso-ji anymore」時，「模型有時會呼叫 `add_itinerary_item` 而不是 `remove_itinerary_item`」。在已部署的版本中，搜尋類訊息仍會拿到全部六個工具，「作為對『搜尋並加入』這類複合使用者旅程的務實妥協」。這是一位貢獻者的系統，不是課程範例。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個檢索器向模型展示了三個 API 描述，卻漏掉了唯一能執行所請求行動的 API。這是哪一種失敗？針對這三個被檢索到的 API 改善參數生成，能解決這個問題嗎？
