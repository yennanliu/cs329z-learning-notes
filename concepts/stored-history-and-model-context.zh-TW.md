<!-- translated-from: concepts/stored-history-and-model-context.md @ e10df171cb3f1031a73a0cb4c599680310e3b8f0 -->
<a id="stored-history-and-model-context"></a>

# 儲存的歷史與模型上下文

**課程來源：** [第 6 講：上下文管理模式](../lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75) | [PDF 第 56–75 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=56)

<a id="the-question"></a>

## 問題

如果一個代理人（agent）有一長串行動（action）與觀察（observation）的紀錄，每一個位元組都必須出現在它下一次的模型提示詞（prompt）中嗎？

<a id="the-record-and-the-view"></a>

## 紀錄與視圖

**事件日誌（event log）** 可以保留原始的行動、觀察與訊息。**模型上下文（model context）** 則是為下一個決定所建構的、經過選擇的視圖。OpenHands 說明了這種分離：儲存的事件會被轉換成一次模型呼叫用的訊息，所以保留一個事件，並不代表每次都要送出它的完整內容（[PDF 第 62–63 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=62)）。Pi 的分支式工作階段歷史是另一個例子：下一個提示詞會沿著被選中的分支，而不是每一個替代的接續（[PDF 第 80–81 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=80)）。

有幾種模式會改變這個視圖，而不需要讓原始紀錄消失：

| 模式 | 現在送到模型的是什麼 | 之後必須仍然可以做到的事 |
| --- | --- | --- |
| **記憶卸載（memory offloading）** | 與目前任務相關、被取回的事實。 | 需要時能再次找到儲存的項目。 |
| **壓縮（compaction）** | 以摘要取代部分較早的細節。 | 如果摘要遺漏了關鍵的限制與證據，能把它們找回來。 |
| **觀察遮蔽（observation masking）** | 以一個簡短的佔位符取代較舊、冗長的工具結果。 | 如果之後的步驟需要，能檢查原始結果。 |
| **上下文隔離（context isolation）** | worker 只看到它被分配的子任務；上層只看到被選出的結果。 | 傳回足夠的發現與來源追溯，讓上層能做決定。 |

這些模式可以組合使用（[PDF 第 61–71 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=61)）。它們服務兩個必須一起測試的目標：讓下一個決定保持聚焦，以及維持連續性。較小的提示詞可以節省 token，卻可能在無聲無息中丟掉一項核准要求或先前的發現。範圍更廣的[上下文工程（context engineering）](context-engineering.md)概念涵蓋選擇、排序與評估；本頁聚焦在*儲存的紀錄*與*下一個提示詞*之間的邊界。

觀察遮蔽與第 11 講監督式微調（fine-tuning）範例中的損失遮罩（loss mask）不同（[PDF 第 14 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=14)）。那個損失遮罩在訓練期間仍把工具結果留在模型的輸入中，只是把它們排除在損失之外。請參考[三種遮罩有何不同](agent-trajectories-and-loss-masking.md#three-masks-do-different-jobs)。

<a id="memory-tiers-keep-different-views-available"></a>

## 記憶分層讓不同的視圖保持可用

第 7 講的 [MemGPT 階層](../lectures/07-agent-memory-architectures.md#pattern-2-tiered-memory-hierarchy-pdf-pages-42-49)把可編輯的工作上下文、最近訊息佇列、可搜尋的回想儲存區與封存儲存區分開（[PDF 第 43–46 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=43)）。一則訊息可以離開作用中的佇列，同時仍保留在回想儲存區中。更新一項目前的事實，不需要改寫原始的對話。

MemoryOS 同樣從短期、中期與人物設定（persona）三個層級取回資料（[PDF 第 48–49 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=48)）。兩者都說明了紀錄與視圖的區別：外部儲存延伸了隨時間可存取的範圍，而不需要讓每次模型呼叫都看到所有東西。關於這些儲存安排為什麼與情節性、語意性與程序性的角色不同，請參考[記憶的類型與表示方式](agent-memory-types-and-representations.md)。

<a id="connection-to-practice"></a>

## 與實務的連結

[警報調查實務筆記](../field-notes/alert-investigation.md)描述了以程式選出一個相符的 skill，並載入它的整個 Markdown 檔案。選擇單一檔案會縮小提示詞，但被選中的檔案仍可能很長。把已知的參數與檢查放在程式碼中，可以減少對「模型會注意到每個細節」的依賴。這是實務延伸，不是宣稱該系統使用了事件日誌或壓縮。

[個人代理人作業系統實務筆記](../field-notes/personal-agent-os-memory.md)把一份帶有日期的封存當作紀錄，並把一個由 LLM 合併、長 120 行的檔案當作視圖。視圖的行數上限並不約束封存，而封存重複了合併時正確略過的條目；此外，執行框架（harness）也從未如設計所假設的那樣自動載入這個視圖：在可觀察的時間範圍內，逐字稿計數顯示它只有在某個規劃指示被觸發時才會被打開，而且從未在它當初為之建構的那個專案中被打開。這篇筆記是貢獻者在單一系統上的經驗。

[較近的儲存區勝出實務筆記](../field-notes/nearer-store-wins.md#lessons-and-trade-offs)描述了一則較舊的記憶筆記（列在執行框架於工作階段開始時載入的 `MEMORY.md` 索引中），與一個剛驗證過、但代理人必須自己去找的 wiki 頁面互相競爭。在未修改的設定中，50 次執行裡有 32 次讀了舊筆記，6 次讀了較新的頁面；把指向該頁面的指標附加在舊筆記中，只有在筆記被讀到時才有效，而把同樣的指標放在 `MEMORY.md` 中該筆記的條目底下，則在全部 50 次執行中都有效。光是保留，很少能把較新的頁面帶進視圖，作者得到的教訓是把指標放在「代理人一定會看到的地方」（"where the agent is certain to see it."）。這篇筆記報告的是一位貢獻者針對單一問題所做的實驗。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個代理人拿到一份 20,000 行的工具結果，同時必須記住使用者的一項核准要求。哪些資訊應該留在紀錄中？下一個提示詞中可以遮蔽什麼？哪項要求必須保持可見？
